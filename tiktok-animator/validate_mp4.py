"""
validate_mp4.py
---------------
Valida o MP4 renderizado (não parâmetros de código).
Sai com código != 0 se qualquer check falhar.

Uso:
  python -X utf8 validate_mp4.py <Titulo>
  python -X utf8 validate_mp4.py OArquivoMorto

Checks:
  1. Resolução 1080×1920
  2. FPS 60
  3. Silêncios internos: nenhum > 0.35s (silencedetect n=-35dB:d=0.35 no MP4)
  4. Silêncio final (cauda): ≤ 1.5s
  5. LUFS: -14 ± 2 dB (loudnorm analysis)
  6. DynamicQuarto: zoom com corte abrupto no TSX (computeZoomCycle sem LERP longo)
  7. CineticCaption sem props fontSize/bottomOffset fixos
  8. Grafia PT-BR (sem "hiperthymesia" em inglês)
"""

import sys
import os
import re
import json
import subprocess
import shutil
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

BASE = Path(__file__).parent
VIDEOS_DIR = BASE.parent / "videos_prontos"
SRC_DIR = BASE / "src" / "videos"

SEP = "-" * 60

SILENCE_MAX_INTERNAL = 0.35   # s — maximo entre palavras
SILENCE_MAX_TAIL     = 1.5    # s — cauda final
LUFS_TARGET          = -14.0
LUFS_TOLERANCE       = 1.5

import sys as _sys
_sys.path.insert(0, str(BASE))
from utils.ffmpeg_helpers import probe_duration

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)

# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def find_mp4(titulo):
    """Localiza o MP4 renderizado pelo título (case-insensitive, aceita sufixos)."""
    candidates = list(VIDEOS_DIR.glob(f"{titulo}.mp4")) + \
                 list(VIDEOS_DIR.glob(f"{titulo.lower()}.mp4")) + \
                 list(VIDEOS_DIR.glob(f"*{titulo}*.mp4"))
    return candidates[0] if candidates else None


def probe_video(mp4):
    """Retorna (width, height, fps_str) via ffprobe."""
    r = run([
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate",
        "-of", "json", str(mp4)
    ])
    if r.returncode != 0:
        return None, None, None
    info = json.loads(r.stdout)
    s = info["streams"][0]
    w = s.get("width")
    h = s.get("height")
    fps_raw = s.get("r_frame_rate", "0/1")
    num, den = fps_raw.split("/")
    fps = round(int(num) / int(den))
    return w, h, fps


def detect_silences(mp4):
    """Roda silencedetect no áudio do MP4 e retorna lista de dicts {start, end, duration}."""
    r = run([
        "ffmpeg", "-y", "-i", str(mp4),
        "-vn",
        "-af", "silencedetect=n=-35dB:d=0.35",
        "-f", "null", "-"
    ])
    combined = r.stderr + r.stdout
    intervals = []
    start = None
    for line in combined.splitlines():
        m = re.search(r"silence_start:\s*([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)", line)
        if m and start is not None:
            end = float(m.group(1))
            dur = float(m.group(2))
            intervals.append({"start": start, "end": end, "duration": dur})
            start = None
    return intervals


def measure_lufs(mp4):
    """Retorna integrated LUFS via ffmpeg loudnorm analysis."""
    r = run([
        "ffmpeg", "-y", "-i", str(mp4),
        "-vn",
        "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
        "-f", "null", "-"
    ])
    combined = r.stderr + r.stdout
    m = re.search(r'\{[^}]+\}', combined, re.DOTALL)
    if not m:
        return None
    try:
        data = json.loads(m.group(0))
        return float(data.get("input_i", "nan"))
    except (json.JSONDecodeError, ValueError):
        return None


def find_tsx(titulo):
    """Localiza o TSX principal da composição."""
    candidates = list(SRC_DIR.glob(f"{titulo}/{titulo}.tsx")) + \
                 list(SRC_DIR.glob(f"*{titulo}*/*.tsx"))
    return candidates[0] if candidates else None

# ---------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------

def check_resolucao(mp4):
    w, h, fps = probe_video(mp4)
    ok = (w == 1080 and h == 1920)
    return ok, f"{w}x{h}", "1080x1920"


def check_fps(mp4):
    _, _, fps = probe_video(mp4)
    ok = (fps == 60)
    return ok, f"{fps}fps", "60fps"


def check_silences_internos(mp4, total_dur):
    """Verifica silêncios internos (excluindo cauda final)."""
    intervals = detect_silences(mp4)
    # Exclui cauda: silêncio que começa nos últimos SILENCE_MAX_TAIL + margem
    internal = [s for s in intervals if s["end"] < total_dur - 0.1]
    violations = [s for s in internal if s["duration"] > SILENCE_MAX_INTERNAL]
    return violations, internal, intervals


def check_cauda(mp4, total_dur, all_silences):
    """Verifica cauda de silêncio final."""
    tail = [s for s in all_silences if s["end"] >= total_dur - 0.1]
    if not tail:
        # Nenhum silêncio no final detectado — calcular a partir do último silence_end
        if all_silences:
            last_end = all_silences[-1]["end"]
            tail_dur = total_dur - last_end
        else:
            tail_dur = 0.0
    else:
        # O silêncio final detectado
        tail_dur = tail[-1]["duration"]
        # Mas a cauda real vai até o fim do arquivo
        tail_dur = total_dur - tail[-1]["start"]
    ok = tail_dur <= SILENCE_MAX_TAIL
    return ok, tail_dur


def check_lufs(mp4):
    lufs = measure_lufs(mp4)
    if lufs is None:
        return False, None
    ok = abs(lufs - LUFS_TARGET) <= LUFS_TOLERANCE
    return ok, lufs


def check_zoom_abrupto(tsx_path):
    """Verifica se computeZoomCycle usa corte abrupto (não LERP longo)."""
    if not tsx_path or not tsx_path.exists():
        return None, "TSX não encontrado"
    code = tsx_path.read_text(encoding="utf-8")
    has_dynamic_quarto = "DynamicQuarto" in code
    if not has_dynamic_quarto:
        return False, "DynamicQuarto não encontrado no TSX"
    # Corte abrupto: ZOOM_TRANS ausente ou ≤ 5 frames
    lerp_window = re.search(r'ZOOM_TRANS\s*=\s*(\d+)', code)
    if lerp_window:
        val = int(lerp_window.group(1))
        if val > 5:
            return False, f"ZOOM_TRANS={val} frames — deveria ser ≤5 para corte abrupto"
    # Verifica que computeZoomCycle existe
    has_cycle_fn = bool(re.search(r'computeZoomCycle', code))
    if not has_cycle_fn:
        return False, "computeZoomCycle não encontrado"
    return True, "zoom abrupto (sem LERP longo, DynamicQuarto + computeZoomCycle presentes)"


def check_caption_props(tsx_path):
    """Verifica que CineticCaption não recebe fontSize/bottomOffset fixos."""
    if not tsx_path or not tsx_path.exists():
        return None, "TSX não encontrado"
    code = tsx_path.read_text(encoding="utf-8")
    has_fixed_fontsize = bool(re.search(r'<CineticCaption[^>]+fontSize\s*=\s*\{?\d+', code))
    has_fixed_bottom   = bool(re.search(r'<CineticCaption[^>]+bottomOffset\s*=\s*\{?\d+', code))
    if has_fixed_fontsize or has_fixed_bottom:
        details = []
        if has_fixed_fontsize: details.append("fontSize fixo")
        if has_fixed_bottom:   details.append("bottomOffset fixo")
        return False, "props fixas: " + ", ".join(details)
    return True, "CineticCaption sem props fixas (escala automática)"


def check_grafia_ptbr(tsx_path):
    """Verifica que não há 'hiperthymesia' (EN) no código — deve ser 'hipertimesia' (PT)."""
    if not tsx_path or not tsx_path.exists():
        return None, "TSX não encontrado"
    code = tsx_path.read_text(encoding="utf-8")
    has_en = bool(re.search(r'hiperthymesia', code, re.IGNORECASE))
    if has_en:
        return False, "encontrado 'hiperthymesia' (EN) — use 'hipertimesia' (PT-BR)"
    return True, "grafia PT-BR correta"

# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print("Uso: python -X utf8 validate_mp4.py <Titulo>")
        sys.exit(2)

    titulo = sys.argv[1]
    mp4 = find_mp4(titulo)

    print(SEP)
    print(f"  VALIDADOR MP4 — {titulo}")
    print(SEP)

    if not mp4:
        print(f"[ERRO] MP4 nao encontrado em {VIDEOS_DIR} para titulo '{titulo}'")
        sys.exit(2)

    print(f"  Arquivo : {mp4}")
    total_dur = probe_duration(mp4)
    print(f"  Duracao : {total_dur:.2f}s")
    print()

    # Pre-calcular silêncios (caro — faz uma vez)
    print("  Rodando silencedetect no MP4... (aguarde)")
    silences_internos_violations, all_internal, all_silences = check_silences_internos(mp4, total_dur)
    print()

    tsx_path = find_tsx(titulo)

    results = []  # (label, ok, detail)

    # 1. Resolucao
    ok, got, want = check_resolucao(mp4)
    results.append(("Resolucao 1080x1920", ok, f"{got} (esperado {want})"))

    # 2. FPS
    ok2, got2, want2 = check_fps(mp4)
    results.append(("FPS 60", ok2, f"{got2} (esperado {want2})"))

    # 3. Silêncios internos
    n_viol = len(silences_internos_violations)
    n_total = len(all_internal)
    ok3 = (n_viol == 0)
    if ok3:
        detail3 = f"{n_total} silencio(s) interno(s), todos <=0.35s"
    else:
        worst = max(silences_internos_violations, key=lambda x: x["duration"])
        detail3 = (f"{n_viol}/{n_total} silencio(s) >0.35s — "
                   f"pior: {worst['start']:.2f}-{worst['end']:.2f}s ({worst['duration']:.2f}s)")
    results.append(("Silencio interno <=0.35s", ok3, detail3))

    # 4. Cauda
    ok4, tail_dur = check_cauda(mp4, total_dur, all_silences)
    results.append(("Silencio final <=1.5s", ok4,
                    f"cauda={tail_dur:.2f}s (limite 1.5s)"))

    # 5. LUFS
    print("  Medindo LUFS... (aguarde)")
    ok5, lufs = check_lufs(mp4)
    if lufs is None:
        results.append(("Audio -14 LUFS", False, "ffmpeg loudnorm falhou"))
    else:
        results.append(("Audio -14 LUFS", ok5,
                        f"{lufs:.1f} LUFS (alvo -14, tolerancia +/-2)"))
    print()

    # 6. Zoom abrupto
    ok6, detail6 = check_zoom_abrupto(tsx_path)
    if ok6 is None:
        results.append(("Zoom abrupto (DynamicQuarto)", False, detail6))
    else:
        results.append(("Zoom abrupto (DynamicQuarto)", ok6, detail6))

    # 7. Caption sem props fixas
    ok7, detail7 = check_caption_props(tsx_path)
    if ok7 is None:
        results.append(("CineticCaption sem props fixas", False, detail7))
    else:
        results.append(("CineticCaption sem props fixas", ok7, detail7))

    # 8. Grafia PT-BR
    ok8, detail8 = check_grafia_ptbr(tsx_path)
    if ok8 is None:
        results.append(("Grafia PT-BR", False, detail8))
    else:
        results.append(("Grafia PT-BR", ok8, detail8))

    # --- Relatório ---
    print(SEP)
    passed = 0
    failed_items = []
    for label, ok, detail in results:
        mark = "PASS" if ok else "FAIL"
        print(f"  [{mark}] {label}")
        print(f"         {detail}")
        if ok:
            passed += 1
        else:
            failed_items.append(label)
    print(SEP)
    print(f"  Resultado: {passed}/{len(results)} checks passaram")

    if silences_internos_violations:
        print()
        print("  === Silêncios internos violados ===")
        for s in silences_internos_violations:
            print(f"    {s['start']:.2f}s -> {s['end']:.2f}s  dur={s['duration']:.2f}s")

    print(SEP)

    if failed_items:
        print("  VIDEO REPROVADO — corrigir antes de entregar:")
        for it in failed_items:
            print(f"    - {it}")
        print(SEP)
        sys.exit(1)
    else:
        print("  VIDEO APROVADO")
        print(SEP)
        sys.exit(0)


if __name__ == "__main__":
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ERRO: ffmpeg/ffprobe nao encontrados no PATH")
        sys.exit(2)
    main()
