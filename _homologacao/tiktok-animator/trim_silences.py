"""
trim_silences.py
----------------
Corta silêncios > 0.35s do MP3, recalcula timestamps e gera novo array TSX.

Uso:
  python -X utf8 trim_silences.py OArquivoMorto
"""

import sys
import argparse
import json
import shutil
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE       = Path(__file__).parent
PUBLIC     = BASE / "public"
SRC        = BASE / "src" / "videos"
_DEFAULT_FPS = 30
MAX_SIL    = 0.28   # s — maximo de silêncio a manter (abaixo do limiar 0.35s do validator)
MAX_TAIL   = 1.5    # s — cauda final maxima
THRESHOLD  = "-35dB"
MIN_DUR    = 0.28   # detecta silêncios ≥ 0.28s para trimá-los

sys.path.insert(0, str(BASE))
from utils.ffmpeg_helpers import probe_duration, detect_silences as _detect_silences


def detect_silences(path):
    return _detect_silences(path, threshold=THRESHOLD, min_duration=MIN_DUR)


def build_keep_segments(silences, total_dur, last_word_end):
    """
    Builds list of (orig_start, orig_end) segments to keep.
    For each silence > MAX_SIL, keeps only first MAX_SIL seconds.
    Silences ending within TAIL_GUARD of total_dur are excluded (they're the
    acoustic fade-out of the last word, not inter-word pauses).
    Final segment always extends to last_word_end + 0.3s.
    """
    TAIL_GUARD = 1.2  # s — ignore silences in this window before EOF

    segments = []
    cursor = 0.0

    for sil in sorted(silences, key=lambda s: s["start"]):
        s, e, d = sil["start"], sil["end"], sil["duration"]
        if d <= MAX_SIL:
            continue
        # Skip silences ending near EOF (they're the last-word fade-out)
        if e >= total_dur - TAIL_GUARD:
            break
        keep_to = s + MAX_SIL
        if keep_to > cursor:
            segments.append((cursor, keep_to))
        cursor = e

    # Final segment: extend to last_word_end + 0.3s to cover last word fade-out
    cap = min(last_word_end + 0.3, total_dur)
    if cursor < cap:
        segments.append((cursor, cap))

    return segments


def remap_time(t, segments):
    """Map original time t to new time based on keep segments."""
    new_t = 0.0
    for seg_s, seg_e in segments:
        if t < seg_s:
            return new_t  # t is in a cut portion — snap to current position
        if t <= seg_e:
            return new_t + (t - seg_s)
        new_t += seg_e - seg_s
    return new_t  # t is after all segments


def remap_words(words, segments):
    new_words = []
    for w in words:
        ns = round(remap_time(w["start"], segments), 3)
        ne = round(remap_time(w["end"],   segments), 3)
        entry = {"word": w["word"], "start": ns, "end": ne}
        if w.get("highlight"):
            entry["highlight"] = True
        new_words.append(entry)
    return new_words


def trim_mp3(src, segments, dst):
    """Builds ffmpeg filter_complex to concat keep segments."""
    n = len(segments)
    if n == 0:
        return False
    parts = []
    for i, (s, e) in enumerate(segments):
        parts.append(f"[0:a]atrim={s:.6f}:{e:.6f},asetpts=PTS-STARTPTS[a{i}]")
    concat_in = "".join(f"[a{i}]" for i in range(n))
    parts.append(f"{concat_in}concat=n={n}:v=0:a=1[out]")
    cmd = [
        "ffmpeg", "-y", "-i", str(src),
        "-filter_complex", ";".join(parts),
        "-map", "[out]",
        "-ar", "44100",
        str(dst),
    ]
    r = run(cmd)
    if r.returncode != 0:
        print("ffmpeg erro:", r.stderr[-800:])
    return r.returncode == 0


def sec_to_frame(sec):
    return round(sec * FPS)


# Limites de cena padrão para OArquivoMorto (índice da palavra → label)
DEFAULT_BOUNDARY_MAP = [
    (26,  "T_CENA_02"),
    (44,  "T_CENA_03"),
    (65,  "T_CENA_04"),
    (90,  "T_CENA_05"),
    (110, "T_CENA_06"),
    (128, "T_HOOK_START"),
]


def parse_boundaries(s):
    """Converte 'T_CENA_02=26,T_CENA_03=44,...' em lista [(índice, label)]."""
    result = []
    for part in s.split(","):
        label, idx_str = part.strip().split("=")
        result.append((int(idx_str.strip()), label.strip()))
    return result


def find_scene_frames(new_words, boundary_map=None):
    """Retorna frames de limite de cena a partir das palavras remapeadas."""
    if boundary_map is None:
        boundary_map = DEFAULT_BOUNDARY_MAP
    boundaries = {}
    for idx, label in boundary_map:
        if idx < len(new_words):
            boundaries[label] = sec_to_frame(new_words[idx]["start"])
    return boundaries


def main():
    parser = argparse.ArgumentParser(
        description="Corta silêncios do MP3 e recalcula timestamps para o TSX."
    )
    parser.add_argument("titulo", help="Nome do vídeo (ex.: OArquivoMorto)")
    parser.add_argument(
        "--fps", type=int, default=_DEFAULT_FPS,
        help=f"FPS da composição (padrão: {_DEFAULT_FPS}). Use 60 para vídeos legados.",
    )
    parser.add_argument(
        "--boundaries",
        default=None,
        metavar="LABEL=IDX,...",
        help=(
            "Limites de cena como pares LABEL=índice_de_palavra separados por vírgula. "
            "Ex.: T_CENA_02=26,T_CENA_03=44,T_HOOK_START=128  "
            "(padrão: valores de OArquivoMorto)"
        ),
    )
    args = parser.parse_args()

    titulo = args.titulo.lower()
    FPS = args.fps
    boundary_map = parse_boundaries(args.boundaries) if args.boundaries else None
    mp3_src = PUBLIC / f"{titulo}.mp3"
    ts_src  = PUBLIC / f"{titulo}_timestamps.json"
    mp3_dst = PUBLIC / f"{titulo}_trimmed.mp3"
    ts_dst  = PUBLIC / f"{titulo}_trimmed_timestamps.json"

    if not mp3_src.exists():
        print(f"Erro: {mp3_src} nao encontrado")
        sys.exit(1)
    if not ts_src.exists():
        print(f"Erro: {ts_src} nao encontrado")
        sys.exit(1)

    print(f"=== trim_silences: {titulo} ===")

    total_dur = probe_duration(mp3_src)
    print(f"Duracao original: {total_dur:.2f}s")

    print("Detectando silêncios no MP3...")
    silences = detect_silences(mp3_src)
    print(f"  {len(silences)} silêncio(s) encontrado(s)")
    for s in silences:
        mark = " <<< CUT" if s["duration"] > MAX_SIL else ""
        print(f"  {s['start']:.2f}-{s['end']:.2f}s  dur={s['duration']:.2f}s{mark}")

    # Timestamps JSON
    ts_data = json.loads(ts_src.read_text(encoding="utf-8"))
    words = ts_data["words"]
    last_word_end = words[-1]["end"] if words else total_dur - MAX_TAIL
    print(f"\nUltima palavra termina em: {last_word_end:.3f}s")

    # Build keep segments
    segs = build_keep_segments(silences, total_dur, last_word_end)
    new_dur = sum(e - s for s, e in segs)
    print(f"\nSegmentos a manter: {len(segs)}")
    print(f"Duração após trim: {new_dur:.2f}s  (removeu {total_dur - new_dur:.2f}s)")

    # Trim
    print(f"\nGerando {mp3_dst.name}...")
    ok = trim_mp3(mp3_src, segs, mp3_dst)
    if not ok:
        print("ERRO ao gerar trimmed MP3")
        sys.exit(1)
    print("  OK")

    # Remap timestamps
    new_words = remap_words(words, segs)
    ts_dst.write_text(
        json.dumps({"words": new_words, "text": ts_data.get("text", "")},
                   ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"Timestamps salvos: {ts_dst.name}  ({len(new_words)} palavras)")

    # Scene boundaries
    boundaries = find_scene_frames(new_words, boundary_map)
    total_frames = sec_to_frame(new_dur) + 60  # +1s buffer
    boundaries["T_TOTAL"] = total_frames

    print("\n=== NOVOS T_* para o TSX ===")
    print(f"const T_CENA_01 = 0;")
    for label in ["T_CENA_02", "T_CENA_03", "T_CENA_04", "T_CENA_05", "T_CENA_06",
                  "T_HOOK_START", "T_TOTAL"]:
        v = boundaries.get(label, "???")
        print(f"const {label} = {v};")

    # Generate TSX words array
    print("\n=== NOVO words array para o TSX (cola entre as chaves) ===")
    lines = []
    for w in new_words:
        h = ", highlight: true" if w.get("highlight") else ""
        lines.append(
            f'  {{ word: "{w["word"]}", '
            f'startFrame: secToFrame({w["start"]}, FPS), '
            f'endFrame: secToFrame({w["end"]}, FPS){h} }},'
        )
    print("\n".join(lines))

    # Write to file for easy copy
    tsx_arr_path = PUBLIC / f"{titulo}_new_words.txt"
    tsx_arr_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n(Também salvo em {tsx_arr_path})")

    print("\n=== PRÓXIMO PASSO ===")
    print(f"1. Verifique o áudio: ffplay {mp3_dst}")
    print(f"2. Se OK, substitua o original:")
    print(f"     copy /Y {mp3_dst} {mp3_src}")
    print(f"3. Atualize OArquivoMorto.tsx com os novos T_* e words array acima")
    print(f"4. Atualize Root.tsx: durationInFrames={total_frames}")
    print(f"5. Renderize e valide: python -X utf8 validate_mp4.py OArquivoMorto")


if __name__ == "__main__":
    if not shutil.which("ffmpeg"):
        print("ERRO: ffmpeg não encontrado")
        sys.exit(2)
    main()
