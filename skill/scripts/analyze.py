#!/usr/bin/env python3
"""
TikTok AI-video storyboard extractor.

Given a TikTok URL (or a local video file), this script:
  1. downloads the video + metadata (yt-dlp)
  2. builds an overlay mask to suppress fixed logos/watermarks
  3. detects every cut -> each shot = one "anchor image" animated by image-to-video
  4. generates verification grids (frames/grade_NN.jpg) for manual inspection
  5. saves anchor + keyframes (every ~1.5s) + mid + last frame of every shot
  6. transcribes the audio word-by-word (faster-whisper) and maps speech to shots
  7. classifies camera movement per scene via optical flow
  8. classifies audio (speech / music / ambient)
  9. writes storyboard.jpg (contact sheet), analysis.json and transcript files

Usage:
  python3 analyze.py <url-or-file> [--out DIR] [--threshold 0.35] [--min-shot 0.4]
                     [--model small] [--lang pt] [--no-transcribe]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


# ----------------------------------------------------------------- download --
def slug(text, n=40):
    text = re.sub(r"[^\w\-]+", "_", text, flags=re.UNICODE).strip("_")
    return text[:n] or "video"


def download(url, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    existing = [p for p in out_dir.glob("video.*") if p.suffix not in (".json", ".part")]
    if existing:
        print(f"      vídeo já existe, pulando download: {existing[0].name}")
        vids = existing
    else:
        tmpl = str(out_dir / "video.%(ext)s")
        cmd = [
            "yt-dlp", url, "-o", tmpl,
            "-f", "bv*+ba/b", "--merge-output-format", "mp4",
            "--write-info-json", "--no-playlist", "--no-warnings",
            "--retries", "5", "--fragment-retries", "5",
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            sys.exit(f"[erro] yt-dlp falhou:\n{r.stderr[-2000:]}")
        vids = [p for p in out_dir.glob("video.*") if p.suffix not in (".json", ".part")]
        if not vids:
            sys.exit("[erro] vídeo não encontrado após download")
    info = {}
    ij = out_dir / "video.info.json"
    if ij.exists():
        raw = json.loads(ij.read_text(encoding="utf-8"))
        keep = ["id", "title", "description", "uploader", "uploader_id", "channel",
                "timestamp", "upload_date", "duration", "view_count", "like_count",
                "comment_count", "repost_count", "track", "artist", "webpage_url",
                "width", "height", "fps", "tags"]
        info = {k: raw.get(k) for k in keep if raw.get(k) is not None}
        info["hashtags"] = re.findall(r"#\w+", raw.get("description") or "")
    return vids[0], info


# -------------------------------------------------- overlay mask detection --
def build_overlay_mask(video: Path, n_samples: int = 20):
    """
    Sample ~n_samples frames across the video and find pixels that are
    temporally stable (low std) AND spatially salient (Canny edge in mean frame).
    These are likely fixed overlays / watermarks / logos.
    Returns a boolean mask of shape (284, 160) -- True = overlay pixel.
    """
    cap = cv2.VideoCapture(str(video))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    indices = np.linspace(0, total - 1, min(n_samples, total), dtype=int)
    frames = []
    for idx in indices:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(idx))
        ok, f = cap.read()
        if not ok:
            continue
        small = cv2.resize(f, (160, 284), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
        frames.append(gray)
    cap.release()
    if len(frames) < 3:
        return None
    stack = np.stack(frames, axis=0)   # (N, 284, 160)
    std_map = stack.std(axis=0)        # temporal std per pixel
    mean_frame = stack.mean(axis=0).astype(np.uint8)
    edges = cv2.Canny(mean_frame, 50, 120)
    kernel = np.ones((7, 7), np.uint8)
    edges_dilated = cv2.dilate(edges, kernel) > 0
    # Overlay: stable (std < 6) AND spatially salient (edge nearby)
    overlay_mask = (std_map < 6) & edges_dilated
    if overlay_mask.sum() > overlay_mask.size * 0.3:
        # Mask too broad; tighten threshold
        overlay_mask = (std_map < 3) & edges_dilated
    return overlay_mask if overlay_mask.any() else None


# ----------------------------------------------------------- shot detection --
def frame_signature(frame, mask=None):
    small = cv2.resize(frame, (160, 284), interpolation=cv2.INTER_AREA)
    if mask is not None:
        small = small.copy()
        small[mask] = 0
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256])
    cv2.normalize(hist, hist)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY).astype(np.float32)
    edges = cv2.Canny(small, 80, 160)
    return hist, gray, edges


def frame_distance(a, b):
    h1, g1, e1 = a
    h2, g2, e2 = b
    hist_d = 1.0 - max(0.0, cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL))
    pix_d = float(np.mean(np.abs(g1 - g2))) / 255.0
    e1b, e2b = e1 > 0, e2 > 0
    n1, n2 = e1b.sum() + 1, e2b.sum() + 1
    d1 = cv2.dilate(e1.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    d2 = cv2.dilate(e2.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    ecr = max((e2b & ~d1).sum() / n2, (e1b & ~d2).sum() / n1)
    return 0.45 * hist_d + 0.30 * min(1.0, pix_d * 4) + 0.25 * ecr


def detect_shots(video: Path, threshold: float, min_shot: float, overlay_mask=None):
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    scores = [0.0]
    prev = None
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        s = frame_signature(frame, overlay_mask)
        if prev is not None:
            scores.append(frame_distance(prev, s))
        prev = s
    cap.release()
    n = len(scores)
    if n == 0:
        sys.exit("[erro] não consegui ler frames do vídeo")
    sc = np.array(scores)
    win = max(3, int(fps // 2))
    min_gap = max(1, int(min_shot * fps))

    gmed = float(np.median(sc))
    active = sc > max(0.025, gmed * 8)
    runs, i = [], 1
    while i < n:
        if active[i]:
            j = i
            while j + 1 < n and (active[j + 1] or (j + 2 < n and active[j + 2])
                                 or (j + 3 < n and active[j + 3])):
                j += 1
            runs.append((i, j))
            i = j + 1
        else:
            i += 1
    cap = cv2.VideoCapture(str(video))
    max_tr = int(fps * 1.2)
    bounds = []
    for a, b in runs:
        if b - a + 1 < 2 or b - a + 1 > max_tr:
            continue
        fa, fb = grab(cap, max(0, a - 1)), grab(cap, min(n - 1, b + 1))
        if fa is None or fb is None:
            continue
        d = frame_distance(frame_signature(fa, overlay_mask), frame_signature(fb, overlay_mask))
        if d >= threshold:
            bounds.append(((a + b + 1) // 2, min(n - 1, b + 1), "transicao", round(d, 3)))
    cap.release()

    def inside_transition(i):
        return any(abs(i - bf) <= max_tr for bf, _, _, _ in bounds)

    for i in range(1, n):
        lo, hi = max(1, i - win), min(n, i + win + 1)
        local = np.delete(sc[lo:hi], i - lo)
        local_med = float(np.median(local)) if local.size else 0.0
        if sc[i] >= threshold and sc[i] >= local_med * 3 + 0.08 and not inside_transition(i):
            # Flash-frame check: compare content 0.5s before and after the peak.
            # If surrounding content is similar AND the peak is a bright/dark flash,
            # it's the same shot (white/black flash effect), not a real cut.
            is_flash = False
            before_idx = max(0, i - int(fps * 0.5))
            after_idx = min(n - 1, i + int(fps * 0.5))
            cap_tmp = cv2.VideoCapture(str(video))
            fb_before = grab(cap_tmp, before_idx)
            fb_after = grab(cap_tmp, after_idx)
            fb_peak = grab(cap_tmp, i)
            # Also check the frame just before the spike (flash-exit scenario)
            fb_prev = grab(cap_tmp, max(0, i - 1))
            cap_tmp.release()
            if fb_before is not None and fb_after is not None and fb_peak is not None:
                d_around = frame_distance(
                    frame_signature(fb_before, overlay_mask),
                    frame_signature(fb_after, overlay_mask)
                )
                g_peak = cv2.cvtColor(fb_peak, cv2.COLOR_BGR2GRAY)
                mean_peak = float(g_peak.mean())
                # Check if the previous frame was also a flash
                prev_is_flash = False
                if fb_prev is not None:
                    g_prev = cv2.cvtColor(fb_prev, cv2.COLOR_BGR2GRAY)
                    mean_prev = float(g_prev.mean())
                    prev_is_flash = (mean_prev > 230 or mean_prev < 25)
                # Same content around AND either peak or previous frame is extreme = flash, not cut
                if d_around < threshold * 0.6 and (mean_peak > 230 or mean_peak < 25 or prev_is_flash):
                    is_flash = True
            if not is_flash:
                bounds.append((i, i, "corte seco", round(float(sc[i]), 3)))

    bounds.sort()
    merged = [(0, 0, "inicio", 0.0)]
    for bd in bounds:
        if bd[0] - merged[-1][0] >= min_gap:
            merged.append(bd)
    shots = []
    for k, (bf, clean, kind, score) in enumerate(merged):
        e = (merged[k + 1][0] if k + 1 < len(merged) else n) - 1
        shots.append({"start_frame": bf, "clean_start_frame": min(clean, e), "end_frame": e,
                      "start": round(bf / fps, 3), "end": round((e + 1) / fps, 3),
                      "entrada": kind, "cut_score": score})
    return shots, fps, n, sc


def grab(cap, idx):
    cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
    ok, f = cap.read()
    return f if ok else None


def is_bad(frame):
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    return g.std() < 8 or g.mean() < 12 or g.mean() > 245


def extract_frames(video: Path, shots, fps, out: Path, sc=None):
    fdir = out / "frames"
    fdir.mkdir(exist_ok=True)
    cap = cv2.VideoCapture(str(video))
    for i, sh in enumerate(shots, 1):
        s, e = sh["clean_start_frame"], sh["end_frame"]
        cand = list(range(min(s + 2, e), min(s + int(fps * 0.6), e) + 1)) or [s]
        anchor_idx, anchor = cand[0], None
        for c in cand:
            f = grab(cap, c)
            if f is not None and not is_bad(f):
                anchor_idx, anchor = c, f
                break
        if anchor is None:
            anchor = grab(cap, s)
            anchor_idx = s
        mid_idx = (s + e) // 2
        last_idx = max(s, e - 1)
        names = {}
        for tag, idx, img in (("anchor", anchor_idx, anchor),
                              ("mid", mid_idx, grab(cap, mid_idx)),
                              ("end", last_idx, grab(cap, last_idx))):
            if img is None:
                continue
            p = fdir / f"cena_{i:02d}_{tag}.jpg"
            cv2.imwrite(str(p), img, [cv2.IMWRITE_JPEG_QUALITY, 92])
            names[tag] = str(p.relative_to(out))

        # Keyframes every ~1.5s within the shot
        keyframe_interval = max(1, int(fps * 1.5))
        keyframes = []
        kf_idx = s
        while kf_idx <= e:
            kf_img = grab(cap, kf_idx)
            if kf_img is not None:
                t_sec = round(kf_idx / fps, 1)
                t_str = f"{t_sec:.1f}".replace(".", "_")
                kf_path = fdir / f"cena_{i:02d}_t{t_str}.jpg"
                cv2.imwrite(str(kf_path), kf_img, [cv2.IMWRITE_JPEG_QUALITY, 85])
                keyframes.append({"time": t_sec, "file": str(kf_path.relative_to(out))})
            kf_idx = kf_idx + keyframe_interval

        sh.update({"index": i, "frames": names, "keyframes": keyframes,
                   "anchor_time": round(anchor_idx / fps, 3),
                   "duration": round(sh["end"] - sh["start"], 3)})
        a_f, b_f = grab(cap, s), grab(cap, last_idx)
        if a_f is not None and b_f is not None:
            sh["motion_score"] = round(frame_distance(frame_signature(a_f), frame_signature(b_f)), 3)

        # Motion curve and peaks using the sc array
        if sc is not None:
            mc = []
            start_f = sh["start_frame"]
            end_f = sh["end_frame"]
            step_f = max(1, int(fps))
            fi = start_f
            while fi <= end_f:
                if fi < len(sc):
                    mc.append({"t": round(fi / fps, 2), "motion": round(float(sc[fi]), 4)})
                fi += step_f
            sh["motion_curve"] = mc
            if mc:
                vals = np.array([p["motion"] for p in mc])
                mean_m = float(vals.mean())
                std_m = float(vals.std())
                threshold_m = mean_m + 0.7 * std_m
                sh["motion_peaks"] = [p for p in mc if p["motion"] > threshold_m]
            else:
                sh["motion_peaks"] = []

    cap.release()


# ------------------------------------------------- camera movement analysis --
def classify_flow(fx, fy, var_fx, var_fy):
    """Given mean optical flow vectors and variance, classify camera movement type."""
    mag = float(np.sqrt(fx**2 + fy**2))
    # Handheld: high variance relative to magnitude
    if (var_fx + var_fy) > 5.0 and mag < 1.0:
        return "handheld", mag
    if mag < 0.3:
        return "static", mag
    abs_fx, abs_fy = abs(fx), abs(fy)
    if abs_fx > abs_fy * 1.5:
        return ("pan_right" if fx > 0 else "pan_left"), mag
    elif abs_fy > abs_fx * 1.5:
        return ("tilt_down" if fy > 0 else "tilt_up"), mag
    else:
        # Zoom heuristic: large magnitude in both axes
        return ("zoom_in" if mag > 1.0 else "zoom_out"), mag


def analyze_camera_movement(video: Path, shots, fps):
    """
    Use cv2.calcOpticalFlowFarneback at ~1s intervals on frames scaled to 25%.
    Populates each shot with camera_movement list and camera_summary string.
    """
    cap = cv2.VideoCapture(str(video))
    step = max(1, int(fps))  # 1 sample per second

    # Pre-fetch all needed frames at 25% resolution
    needed_indices = set()
    for sh in shots:
        fi = sh["start_frame"]
        while fi <= sh["end_frame"]:
            needed_indices.add(fi)
            fi += step
        needed_indices.add(sh["end_frame"])

    cache = {}
    for idx in sorted(needed_indices):
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ok, f = cap.read()
        if not ok:
            continue
        h, w = f.shape[:2]
        small = cv2.resize(f, (max(1, w // 4), max(1, h // 4)))
        cache[idx] = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    cap.release()

    for sh in shots:
        movements = []
        fi = sh["start_frame"]
        while fi + step <= sh["end_frame"]:
            prev_g = cache.get(fi)
            next_g = cache.get(fi + step)
            if prev_g is None or next_g is None:
                fi += step
                continue
            # Ensure same size
            if prev_g.shape != next_g.shape:
                next_g = cv2.resize(next_g, (prev_g.shape[1], prev_g.shape[0]))
            try:
                flow = cv2.calcOpticalFlowFarneback(
                    prev_g, next_g, None,
                    pyr_scale=0.5, levels=3, winsize=15,
                    iterations=3, poly_n=5, poly_sigma=1.2, flags=0
                )
                mean_fx = float(flow[..., 0].mean())
                mean_fy = float(flow[..., 1].mean())
                var_fx = float(flow[..., 0].var())
                var_fy = float(flow[..., 1].var())
                move_type, move_mag = classify_flow(mean_fx, mean_fy, var_fx, var_fy)
                movements.append({
                    "t": round(fi / fps, 2),
                    "type": move_type,
                    "magnitude": round(move_mag, 3)
                })
            except cv2.error:
                pass
            fi += step
        sh["camera_movement"] = movements
        # Dominant movement type
        if movements:
            from collections import Counter
            type_counts = Counter(m["type"] for m in movements)
            dominant = type_counts.most_common(1)[0][0]
            sh["camera_summary"] = dominant
        else:
            sh["camera_summary"] = "static"


# -------------------------------------------------- verification grids --
def build_verification_grids(video: Path, out: Path, fps: float, duration: float):
    """
    Build grade_NN.jpg files: one frame every 0.25s (<=20s) or 0.5s (>20s),
    max 24 frames per grid, 6 columns, timestamps overlaid.
    """
    fdir = out / "frames"
    fdir.mkdir(exist_ok=True)
    interval = 0.25 if duration <= 20.0 else 0.5
    cap = cv2.VideoCapture(str(video))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1

    times = []
    t = 0.0
    while t < duration - interval * 0.5:
        times.append(round(t, 3))
        t = round(t + interval, 3)

    COLS = 6
    THUMB_W = 180
    chunks = [times[i:i + 24] for i in range(0, len(times), 24)]
    grade_paths = []

    for gi, chunk in enumerate(chunks, 1):
        frames_data = []
        thumb_h = None
        for t_val in chunk:
            fi = min(int(round(t_val * fps)), total_frames - 1)
            cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
            ok, frame = cap.read()
            if not ok:
                continue
            h_orig, w_orig = frame.shape[:2]
            scale = THUMB_W / w_orig
            th = int(h_orig * scale)
            small = cv2.resize(frame, (THUMB_W, th), interpolation=cv2.INTER_AREA)
            if thumb_h is None:
                thumb_h = th
            # Draw timestamp (shadow + white)
            label = f"{t_val:.2f}s"
            cv2.putText(small, label, (3, th - 7), cv2.FONT_HERSHEY_SIMPLEX,
                        0.42, (0, 0, 0), 2, cv2.LINE_AA)
            cv2.putText(small, label, (4, th - 6), cv2.FONT_HERSHEY_SIMPLEX,
                        0.42, (255, 255, 255), 1, cv2.LINE_AA)
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            frames_data.append(Image.fromarray(rgb))

        if not frames_data or thumb_h is None:
            continue
        rows = (len(frames_data) + COLS - 1) // COLS
        pad = 5
        W = COLS * THUMB_W + (COLS + 1) * pad
        H = rows * thumb_h + (rows + 1) * pad
        sheet = Image.new("RGB", (W, H), (18, 18, 18))
        for idx, img in enumerate(frames_data):
            r, c = divmod(idx, COLS)
            x = pad + c * (THUMB_W + pad)
            y = pad + r * (thumb_h + pad)
            sheet.paste(img, (x, y))
        grade_path = fdir / f"grade_{gi:02d}.jpg"
        sheet.save(str(grade_path), quality=88)
        grade_paths.append(str(grade_path.relative_to(out)))

    cap.release()
    return grade_paths


# -------------------------------------------------------------- transcribe --
def transcribe(video: Path, out: Path, model_name: str, lang):
    wav = out / "audio.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
                    "-ac", "1", "-ar", "16000", str(wav)], check=True)
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("[aviso] faster-whisper não instalado; pulando transcrição")
        return None
    try:
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
    except Exception as ex:
        print(f"[aviso] não consegui carregar o modelo Whisper '{model_name}': {ex}")
        return None
    segs, info = model.transcribe(str(wav), language=lang, word_timestamps=True,
                                  vad_filter=True, beam_size=5)
    segments = []
    for s in segs:
        segments.append({
            "start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip(),
            "words": [{"start": round(w.start, 2), "end": round(w.end, 2), "word": w.word}
                      for w in (s.words or [])],
        })
    return {"language": info.language, "language_probability": round(info.language_probability, 3),
            "segments": segments}


def ts(t, srt=False):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    if srt:
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}"
    return f"{int(m):02d}:{s:05.2f}"


def map_speech_to_shots(shots, tr):
    for sh in shots:
        sh["speech"] = ""
    if not tr:
        return
    for seg in tr["segments"]:
        words = seg["words"] or [{"start": seg["start"], "end": seg["end"], "word": " " + seg["text"]}]
        for w in words:
            mid = (w["start"] + w["end"]) / 2
            for sh in shots:
                if sh["start"] <= mid < sh["end"] or (sh is shots[-1] and mid >= sh["start"]):
                    sh["speech"] += w["word"]
                    break
    for sh in shots:
        sh["speech"] = sh["speech"].strip()


def write_transcripts(tr, out: Path):
    if not tr:
        return
    (out / "transcricao.txt").write_text(" ".join(s["text"] for s in tr["segments"]).strip() + "\n", encoding="utf-8")
    lines = [f"[{ts(s['start'])} -> {ts(s['end'])}] {s['text']}" for s in tr["segments"]]
    (out / "transcricao_timestamps.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    srt = []
    for i, s in enumerate(tr["segments"], 1):
        srt += [str(i), f"{ts(s['start'], True)} --> {ts(s['end'], True)}", s["text"], ""]
    (out / "transcricao.srt").write_text("\n".join(srt), encoding="utf-8")


# -------------------------------------------------- audio classification --
def classify_audio(video: Path, out: Path, tr):
    """
    Classify audio as speech / music / ambient using FFT band energy on the WAV.
    """
    wav = out / "audio.wav"
    if not wav.exists():
        try:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
                            "-ac", "1", "-ar", "16000", str(wav)], check=True)
        except Exception:
            return {"has_speech": bool(tr and tr.get("segments")),
                    "has_music": False, "has_ambient": False,
                    "speech_segments": [], "non_speech_intervals": []}

    try:
        import wave
        with wave.open(str(wav), "rb") as wf:
            n_frames = wf.getnframes()
            rate = wf.getframerate()
            raw = wf.readframes(n_frames)
            samples = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    except Exception:
        return {"has_speech": bool(tr and tr.get("segments")),
                "has_music": False, "has_ambient": False,
                "speech_segments": [], "non_speech_intervals": []}

    rms = float(np.sqrt(np.mean(samples**2))) if len(samples) > 0 else 0.0
    has_ambient = rms > 0.01

    # FFT for music detection: music has sustained bass energy
    has_music = False
    if len(samples) > rate and rate > 0:
        chunk = samples[:min(len(samples), rate * 10)]
        fft_mag = np.abs(np.fft.rfft(chunk))
        freqs = np.fft.rfftfreq(len(chunk), d=1.0 / rate)
        bass_mask = (freqs >= 60) & (freqs < 150)
        mids_mask = (freqs >= 150) & (freqs < 3000)
        bass = float(fft_mag[bass_mask].mean()) if bass_mask.any() else 0.0
        mids = float(fft_mag[mids_mask].mean()) if mids_mask.any() else 0.0
        if mids > 0 and bass / (mids + 1e-9) > 0.08 and rms > 0.02:
            has_music = True

    has_speech_flag = bool(tr and tr.get("segments"))
    speech_segs = []
    non_speech = []
    if tr and tr.get("segments"):
        speech_segs = [{"start": s["start"], "end": s["end"], "text": s["text"]}
                       for s in tr["segments"]]
        total_dur = len(samples) / rate if rate > 0 else 0.0
        last_end = 0.0
        for s in tr["segments"]:
            if s["start"] - last_end > 0.3:
                non_speech.append({"start": round(last_end, 2), "end": round(s["start"], 2)})
            last_end = s["end"]
        if total_dur - last_end > 0.3:
            non_speech.append({"start": round(last_end, 2), "end": round(total_dur, 2)})

    return {
        "has_speech": has_speech_flag,
        "has_music": has_music,
        "has_ambient": has_ambient,
        "rms": round(rms, 4),
        "speech_segments": speech_segs,
        "non_speech_intervals": non_speech,
    }


# ---------------------------------------------------------------- storyboard --
def font(size):
    for p in ("C:/Windows/Fonts/arialbd.ttf",
              "C:/Windows/Fonts/arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def contact_sheet(shots, out: Path, cols=None):
    valid_shots = [sh for sh in shots if sh.get("frames", {}).get("anchor")]
    if not valid_shots:
        return
    thumbs = [Image.open(out / sh["frames"]["anchor"]).convert("RGB") for sh in valid_shots]
    tw = 300
    th = int(tw * thumbs[0].height / thumbs[0].width)
    cols = cols or min(len(thumbs), 5)
    rows = (len(thumbs) + cols - 1) // cols
    pad, cap_h = 16, 54
    W = cols * tw + (cols + 1) * pad
    H = rows * (th + cap_h) + (rows + 1) * pad
    sheet = Image.new("RGB", (W, H), (18, 18, 20))
    d = ImageDraw.Draw(sheet)
    f1, f2 = font(22), font(16)
    for i, (sh, im) in enumerate(zip(valid_shots, thumbs)):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + cap_h + pad)
        sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x, y + th + 6), f"CENA {sh['index']:02d}", fill=(255, 255, 255), font=f1)
        d.text((x, y + th + 32), f"{ts(sh['start'])}--{ts(sh['end'])}  ({sh['duration']:.1f}s)",
               fill=(170, 170, 180), font=f2)
    sheet.save(out / "storyboard.jpg", quality=90)


# ---------------------------------------------------------------------- main --
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="URL do TikTok ou caminho de vídeo local")
    ap.add_argument("--out", default=None)
    ap.add_argument("--threshold", type=float, default=0.35)
    ap.add_argument("--min-shot", type=float, default=0.4)
    ap.add_argument("--model", default=os.environ.get("WHISPER_MODEL", "small"))
    ap.add_argument("--lang", default=None)
    ap.add_argument("--no-transcribe", action="store_true")
    a = ap.parse_args()

    is_url = re.match(r"https?://", a.source) is not None
    base = Path(a.out) if a.out else Path.cwd() / "tiktok_storyboards"
    if is_url:
        m = re.search(r"/video/(\d+)", a.source)
        out = base / (m.group(1) if m else slug(a.source.split("/")[-1] or "tiktok"))
        print(f"[1/7] baixando {a.source}")
        video, info = download(a.source, out)
    else:
        src = Path(a.source)
        out = base / slug(src.stem)
        out.mkdir(parents=True, exist_ok=True)
        video = out / ("video" + src.suffix)
        if src.resolve() != video.resolve():
            shutil.copy(src, video)
        info = {"title": src.stem}

    # Get video properties
    cap_tmp = cv2.VideoCapture(str(video))
    fps_tmp = cap_tmp.get(cv2.CAP_PROP_FPS) or 30.0
    total_tmp = int(cap_tmp.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    duration_tmp = total_tmp / fps_tmp
    cap_tmp.release()

    print("[2/7] construindo mascara de overlay")
    overlay_mask = build_overlay_mask(video)
    if overlay_mask is not None:
        pct = round(100 * overlay_mask.sum() / overlay_mask.size, 1)
        print(f"      mascara: {pct}% dos pixels marcados como overlay")
    else:
        print("      nenhum overlay detectado")

    print("[3/7] detectando cortes / imagens ancora")
    shots, fps, nframes, sc = detect_shots(video, a.threshold, a.min_shot, overlay_mask)
    print(f"      {len(shots)} cenas em {nframes} frames @ {fps:.2f} fps")

    print("[4/7] gerando grades de verificacao")
    grade_paths = build_verification_grids(video, out, fps, nframes / fps)
    print(f"      {len(grade_paths)} grade(s) gerada(s)")

    print("[5/7] extraindo frames e keyframes")
    extract_frames(video, shots, fps, out, sc=sc)

    tr = None
    if not a.no_transcribe:
        print("[6/7] transcrevendo audio")
        tr = transcribe(video, out, a.model, a.lang)
        write_transcripts(tr, out)
    map_speech_to_shots(shots, tr)

    print("[7/7] analise de movimento de camera e montando storyboard")
    analyze_camera_movement(video, shots, fps)
    contact_sheet(shots, out)

    # Audio classification
    audio_class = classify_audio(video, out, tr)

    # Determine video type
    duration_total = round(nframes / fps, 2)
    n_shots = len(shots)
    if n_shots >= 2:
        tipo_provavel = "multi_ancora"
    elif duration_total <= 20.0:
        tipo_provavel = "geracao_unica"
    else:
        tipo_provavel = "multi_shot_longo"

    for sh in shots:
        sh.pop("start_frame", None)
        sh.pop("end_frame", None)
        sh.pop("clean_start_frame", None)

    result = {
        "source": a.source,
        "output_dir": str(out),
        "video_file": str(video),
        "fps": round(fps, 3),
        "total_frames": nframes,
        "duration": duration_total,
        "anchor_count": n_shots,
        "tipo_provavel": tipo_provavel,
        "grade_files": grade_paths,
        "audio_classification": audio_class,
        "metadata": info,
        "transcription": tr,
        "shots": shots,
    }
    (out / "analysis.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== RESUMO ===")
    print(f"pasta: {out}")
    print(f"tipo provavel: {tipo_provavel}")
    print(f"imagens ancora: {n_shots}")
    for sh in shots:
        cam = sh.get("camera_summary", "?")
        print(f"  cena {sh['index']:02d}  {ts(sh['start'])}-{ts(sh['end'])}  "
              f"({sh['duration']:.1f}s)  camera: {cam}  fala: {sh['speech'][:60]!r}")
    if tr is None and not a.no_transcribe:
        print("transcricao: INDISPONIVEL (ver avisos acima)")
    print(f"\ngrades de verificacao: {len(grade_paths)} arquivo(s) em frames/")
    if audio_class:
        print(f"audio: speech={audio_class['has_speech']}  music={audio_class['has_music']}  "
              f"ambient={audio_class['has_ambient']}")


if __name__ == "__main__":
    main()
