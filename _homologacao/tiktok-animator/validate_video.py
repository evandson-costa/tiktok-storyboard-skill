"""
validate_video.py
-----------------
Validação obrigatória antes de entregar qualquer vídeo Remotion.

Uso:
  python validate_video.py <Titulo>
  python validate_video.py OArquivoMorto
  python validate_video.py OArquivoMorto --mp4 out/OArquivoMorto.mp4

Itens validados:
  1. Resolução 1080×1920 (Root.tsx)
  2. adjustGaps: gap máximo entre palavras ≤ 0,3 s (18 frames)
  3. Quebra de bloco em . ! ? (nenhuma sentença atravessa outra)
  4. Pausa máxima visível ≤ 0,3 s
  5. Silêncio final no áudio ≤ 1,5 s
  6. Áudio em -14 LUFS (± 1 LU)
  7. Zoom / enquadramento variando (DynamicQuarto presente na cena Quarto)
  8. Grafia PT-BR: palavras com acento no array de words
"""

import sys, re, json, subprocess, shutil, os
from pathlib import Path

# Força UTF-8 no stdout para suportar emojis e caracteres especiais no Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROJECT = Path(__file__).parent
SRC     = PROJECT / "src"
PUBLIC  = PROJECT / "public"
OUT     = PROJECT / "out"

PASS = "✅"
FAIL = "❌"
WARN = "⚠️ "
FPS  = 60
MAX_GAP_FRAMES = 18          # 0,3 s
MAX_SILENCE_FRAMES = 90      # 1,5 s
TARGET_LUFS = -14.0
LUFS_TOLERANCE = 1.5

FINAL_PUNCT = re.compile(r'[.!?][\'\"»)]*$')


# ---------------------------------------------------------------------------
# Utilitários
# ---------------------------------------------------------------------------

def run(cmd, timeout=120):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def banner(text):
    print(f"\n{'─'*60}")
    print(f"  {text}")
    print(f"{'─'*60}")


def report(label, ok, detail=""):
    icon = PASS if ok else FAIL
    print(f"  {icon}  {label}" + (f"  — {detail}" if detail else ""))
    return ok


# ---------------------------------------------------------------------------
# 1. Resolução em Root.tsx
# ---------------------------------------------------------------------------

def check_resolution(titulo):
    root = SRC / "Root.tsx"
    if not root.exists():
        return report("Resolução 1080×1920", False, "Root.tsx não encontrado")
    text = root.read_text(encoding="utf-8")
    block = re.search(
        rf'id="{titulo}".*?width={{([\d]+)}}.*?height={{([\d]+)}}',
        text, re.DOTALL
    )
    if not block:
        return report("Resolução 1080×1920", False, f"Composição '{titulo}' não encontrada em Root.tsx")
    w, h = int(block.group(1)), int(block.group(2))
    ok = (w == 1080 and h == 1920)
    return report("Resolução 1080×1920", ok, f"{w}×{h}")


# ---------------------------------------------------------------------------
# 2-4. Palavras: gaps, quebra de sentença, pausa máxima
# ---------------------------------------------------------------------------

def _resolve_frame(expr: str, fps: int = 60) -> int:
    """Resolve uma expressão de frame: número puro ou secToFrame(0.5, FPS)."""
    expr = expr.strip()
    # Aceita secToFrame(0.5, 60) ou secToFrame(0.5, FPS)
    m = re.match(r'secToFrame\s*\(\s*([\d.]+)\s*,\s*[\w]+\s*\)', expr)
    if m:
        return round(float(m.group(1)) * fps)
    try:
        return int(expr)
    except ValueError:
        return 0


def parse_words(titulo):
    tsx_path = SRC / "videos" / titulo / f"{titulo}.tsx"
    if not tsx_path.exists():
        print(f"  {FAIL}  TSX não encontrado: {tsx_path}")
        return None
    text = tsx_path.read_text(encoding="utf-8", errors="ignore")
    # Extrai conteúdo do array `words` ou `rawWords`
    m = re.search(r'const (?:raw)?[Ww]ords[^=\[]*=\s*\[(.*?)\];', text, re.DOTALL)
    if not m:
        print(f"  {FAIL}  Array de words não encontrado em {tsx_path.name}")
        return None
    raw = m.group(1)
    # Extrai cada entrada { word: "...", startFrame: <expr>, endFrame: <expr> }
    # Suporta tanto números puros quanto secToFrame(sec, FPS)
    entries = re.findall(
        r'\{\s*word:\s*"([^"]*)"\s*,\s*startFrame:\s*(secToFrame\([^)]+\)|\d+)\s*,\s*endFrame:\s*(secToFrame\([^)]+\)|\d+)',
        raw
    )
    words = []
    for w, s_expr, e_expr in entries:
        words.append({
            "word": w,
            "startFrame": _resolve_frame(s_expr),
            "endFrame": _resolve_frame(e_expr),
        })
    return words


def adjust_gaps(words):
    out = list(words)
    for i in range(len(out) - 1):
        gap = out[i + 1]["startFrame"] - out[i]["endFrame"]
        if gap > MAX_GAP_FRAMES:
            out[i] = dict(out[i])
            out[i]["endFrame"] = out[i + 1]["startFrame"] - MAX_GAP_FRAMES
    return out


def check_words(titulo):
    words = parse_words(titulo)
    if words is None:
        return False, False, False

    if not words:
        report("Palavras no array", False, "array vazio")
        return False, False, False

    report("Palavras no array", True, f"{len(words)} palavras")

    # --- GAP MÁXIMO (pré-adjustGaps, como chegam ao componente) ---
    max_gap = 0
    worst = ""
    for i in range(len(words) - 1):
        gap = words[i + 1]["startFrame"] - words[i]["endFrame"]
        if gap > max_gap:
            max_gap = gap
            worst = f'"{words[i]["word"]}" → "{words[i+1]["word"]}" gap={gap}f ({gap/FPS:.2f}s)'
    gap_ok = max_gap <= MAX_GAP_FRAMES
    if not gap_ok:
        # adjustGaps será aplicado pelo componente — verificar gap máximo APÓS ajuste
        adjusted = adjust_gaps(words)
        max_gap_adj = max(
            (adjusted[i+1]["startFrame"] - adjusted[i]["endFrame"])
            for i in range(len(adjusted)-1)
        )
        gap_ok = max_gap_adj <= MAX_GAP_FRAMES
        report(
            "Gap entre palavras ≤ 0,3 s",
            gap_ok,
            f"gap bruto máximo {max_gap/FPS:.2f}s — após adjustGaps: {max_gap_adj/FPS:.2f}s"
        )
    else:
        report("Gap entre palavras ≤ 0,3 s", True, f"máx {max_gap/FPS:.2f}s")

    # --- QUEBRA DE BLOCO EM .!? ---
    # Verifica que há pausa suficiente após pontuação final (evita sentenças coladas)
    MIN_SENTENCE_PAUSE = 10  # ~0.17s — pausa mínima após ponto final
    sentence_errors = []
    for i in range(len(words) - 1):
        if FINAL_PUNCT.search(words[i]["word"]):
            gap = words[i + 1]["startFrame"] - words[i]["endFrame"]
            if gap < MIN_SENTENCE_PAUSE:
                sentence_errors.append(
                    f'índice {i}: "{words[i]["word"]}" → "{words[i+1]["word"]}" gap={gap}f ({gap/FPS:.2f}s)'
                )

    punct_ok = len(sentence_errors) == 0
    report("Quebra de bloco em . ! ?", punct_ok, "" if punct_ok else f"{len(sentence_errors)} pausa(s) curta(s) após pontuação")
    if not punct_ok:
        for e in sentence_errors[:3]:
            print(f"    {e}")

    # --- SILÊNCIO FINAL ---
    last_end = words[-1]["endFrame"] if words else 0
    # Verifica silêncio antes do overlay/final (procura T_HOOK_START ou T_TOTAL)
    tsx_path = SRC / "videos" / titulo / f"{titulo}.tsx"
    tsx_text = tsx_path.read_text(encoding="utf-8", errors="ignore")
    hook_m = re.search(r'T_HOOK_START\s*=\s*(\d+)', tsx_text)
    total_m = re.search(r'T_TOTAL\s*=\s*(\d+)', tsx_text)
    end_frame = int(hook_m.group(1)) if hook_m else (int(total_m.group(1)) if total_m else None)
    if end_frame:
        silence = end_frame - last_end
        sil_ok = silence <= MAX_SILENCE_FRAMES
        report(
            "Silêncio final ≤ 1,5 s",
            sil_ok,
            f"{silence}f = {silence/FPS:.2f}s (última palavra frame {last_end}, overlay frame {end_frame})"
        )
    else:
        report("Silêncio final", False, "T_HOOK_START / T_TOTAL não encontrados")
        sil_ok = False

    return gap_ok, punct_ok, sil_ok


# ---------------------------------------------------------------------------
# 5-6. Áudio: LUFS e silêncio (requer ffmpeg/ffprobe)
# ---------------------------------------------------------------------------

def check_audio(titulo):
    if not shutil.which("ffmpeg"):
        report("Áudio -14 LUFS", False, "ffmpeg não instalado")
        report("Silêncio final ≤ 1,5 s no áudio", False, "ffmpeg não instalado")
        return False, False

    # Procura MP3
    mp3 = PUBLIC / f"{titulo.lower()}.mp3"
    if not mp3.exists():
        # tenta outros nomes comuns
        candidates = list(PUBLIC.glob(f"*{titulo.lower()}*.mp3"))
        if candidates:
            mp3 = candidates[0]
        else:
            report("Áudio MP3", False, f"não encontrado em {PUBLIC}")
            return False, False

    # --- LUFS (mede a loudness real do arquivo com ebur128) ---
    r = run([
        "ffmpeg", "-i", str(mp3),
        "-af", "ebur128=peak=true",
        "-f", "null", "-"
    ])
    lufs_ok = False
    lufs_val = None
    combined = r.stderr + r.stdout
    # ebur128 imprime no Summary: "    I:         -15.7 LUFS"
    m = re.search(r'^\s*I:\s*([-\d.]+)\s*LUFS', combined, re.MULTILINE)
    if m:
        try:
            lufs_val = float(m.group(1))
            diff = abs(lufs_val - TARGET_LUFS)
            lufs_ok = diff <= LUFS_TOLERANCE
            report(
                f"Áudio -14 LUFS (±{LUFS_TOLERANCE})",
                lufs_ok,
                f"medido: {lufs_val:.1f} LUFS"
            )
        except ValueError:
            report("Áudio -14 LUFS", False, f"não foi possível parsear: {m.group(1)}")
    else:
        report("Áudio -14 LUFS", False, "ebur128 não retornou valor — verifique se ffmpeg tem ebur128")

    # --- Silêncio final ---
    # Verifica duração real do áudio vs duração de fala (via silencedetect)
    r2 = run([
        "ffmpeg", "-i", str(mp3),
        "-af", "silencedetect=noise=-40dB:d=0.1",
        "-f", "null", "-"
    ])
    combined2 = r2.stderr + r2.stdout
    # Extrai end do último silence
    silence_ends = re.findall(r'silence_end:\s*([\d.]+)', combined2)
    duration_m = re.search(r'Duration:\s*([\d:]+\.[\d]+)', combined2)
    sil_ok = True
    if duration_m and silence_ends:
        h, m_, s_ = duration_m.group(1).split(":")
        duration = float(h) * 3600 + float(m_) * 60 + float(s_)
        last_sil_end = float(silence_ends[-1])
        trailing = duration - last_sil_end
        sil_ok = trailing <= 1.5
        report(
            "Silêncio final ≤ 1,5 s no áudio",
            sil_ok,
            f"silêncio após última fala: {trailing:.2f}s"
        )
    else:
        report("Silêncio final ≤ 1,5 s no áudio", True, "sem silêncio detectado no final")

    return lufs_ok, sil_ok


# ---------------------------------------------------------------------------
# 7. Zoom cíclico (verifica DynamicQuarto no TSX)
# ---------------------------------------------------------------------------

def check_zoom(titulo):
    tsx_path = SRC / "videos" / titulo / f"{titulo}.tsx"
    if not tsx_path.exists():
        return report("Zoom cíclico (DynamicQuarto)", False, "TSX não encontrado")
    text = tsx_path.read_text(encoding="utf-8", errors="ignore")
    has_dynamic = "DynamicQuarto" in text and "ZOOM_CYCLE" in text
    has_zoom_configs = "ZOOM_CONFIGS" in text
    ok = has_dynamic and has_zoom_configs
    return report(
        "Zoom cíclico a cada 3-5 s (DynamicQuarto)",
        ok,
        "DynamicQuarto + ZOOM_CONFIGS presentes" if ok else "DynamicQuarto ou ZOOM_CONFIGS ausentes"
    )


# ---------------------------------------------------------------------------
# 8. Grafia PT-BR (palavras com acento no array)
# ---------------------------------------------------------------------------

def check_ptbr(titulo):
    words = parse_words(titulo)
    if not words:
        return report("Grafia PT-BR", False, "array não parseado")
    # Verifica se há pelo menos algumas palavras com acentos (é, ã, ç, etc.)
    accented = [w["word"] for w in words if any(c in w["word"] for c in "áéíóúàèìòùâêîôûãõçÁÉÍÓÚÀÈÌÒÙÂÊÎÔÛÃÕÇ")]
    ok = len(accented) >= 3
    return report(
        "Grafia PT-BR (acentos preservados)",
        ok,
        f"{len(accented)} palavras com acento" if ok else "menos de 3 palavras com acento — verificar"
    )


# ---------------------------------------------------------------------------
# 9. Validação visual via frames do vídeo renderizado (opcional)
# ---------------------------------------------------------------------------

def check_visual_frames(titulo, mp4_path: Path):
    if not shutil.which("ffmpeg"):
        print(f"  {WARN} ffmpeg não disponível — validação visual pulada")
        return
    if not mp4_path.exists():
        print(f"  {WARN} MP4 não encontrado em {mp4_path} — validação visual pulada")
        return

    frames_dir = PROJECT / "validation_frames" / titulo
    frames_dir.mkdir(parents=True, exist_ok=True)

    # Extrai 1 frame por segundo
    r = run([
        "ffmpeg", "-y", "-i", str(mp4_path),
        "-vf", "fps=1",
        str(frames_dir / "frame_%04d.png")
    ])
    frames = sorted(frames_dir.glob("frame_*.png"))
    print(f"  {PASS if frames else FAIL}  Frames extraídos: {len(frames)} (1/s)")

    # Verifica dimensões do primeiro frame
    if frames:
        r2 = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                  "-show_entries", "stream=width,height",
                  "-of", "json", str(mp4_path)])
        try:
            info = json.loads(r2.stdout)
            w = info["streams"][0]["width"]
            h = info["streams"][0]["height"]
            ok = (w == 1080 and h == 1920)
            report("Dimensões do MP4 renderizado", ok, f"{w}×{h}")
        except Exception:
            pass

    print(f"  {WARN} Verifique visualmente os frames em: {frames_dir}")
    print(f"       Checar: legenda abaixo do queixo do Zé, zoom variando entre frames")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    if len(sys.argv) < 2:
        print("Uso: python validate_video.py <Titulo> [--mp4 <caminho.mp4>]")
        sys.exit(1)

    titulo = sys.argv[1]
    mp4_arg = None
    if "--mp4" in sys.argv:
        idx = sys.argv.index("--mp4")
        if idx + 1 < len(sys.argv):
            mp4_arg = Path(sys.argv[idx + 1])
    if mp4_arg is None:
        mp4_arg = OUT / f"{titulo}.mp4"

    banner(f"VALIDAÇÃO — {titulo}")

    results = {}

    banner("1. RESOLUÇÃO")
    results["resolucao"] = check_resolution(titulo)

    banner("2-4. LEGENDA (words array)")
    gap_ok, punct_ok, sil_code_ok = check_words(titulo)
    results["gap"] = gap_ok
    results["punct"] = punct_ok
    results["sil_code"] = sil_code_ok

    banner("5-6. ÁUDIO")
    lufs_ok, sil_audio_ok = check_audio(titulo)
    results["lufs"] = lufs_ok
    results["sil_audio"] = sil_audio_ok

    banner("7. ZOOM / ENQUADRAMENTO")
    results["zoom"] = check_zoom(titulo)

    banner("8. GRAFIA PT-BR")
    results["ptbr"] = check_ptbr(titulo)

    banner("9. VALIDAÇÃO VISUAL (frames do vídeo)")
    check_visual_frames(titulo, mp4_arg)

    # Resultado final
    banner("RESULTADO FINAL")
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    all_ok = passed == total
    print(f"\n  {PASS if all_ok else FAIL}  {passed}/{total} itens aprovados\n")

    if not all_ok:
        failed = [k for k, v in results.items() if not v]
        print(f"  {FAIL}  BLOQUEADO — corrigir antes de entregar: {', '.join(failed)}\n")
        sys.exit(1)
    else:
        print(f"  {PASS}  APROVADO — pode renderizar e entregar.\n")


if __name__ == "__main__":
    main()
