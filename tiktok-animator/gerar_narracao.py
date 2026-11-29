"""
gerar_narracao.py
-----------------
1. Chama a API ElevenLabs /with-timestamps → gera MP3 + alinhamento de caracteres
2. Converte alinhamento de caracteres → timestamps por palavra
3. Salva:
   - public/<nome>.mp3           → áudio para o Remotion
   - public/<nome>_timestamps.json → timestamps prontos para CineticCaption
   - public/<nome>_remotion.tsx  → trecho TSX para colar na composição

Uso:
  python gerar_narracao.py --text "E se tu nunca esquecesse nada?" --out teste
  python gerar_narracao.py --file script.txt --out hipertimesia --voice Mateus
"""

import os
import sys
import json
import re
import base64
import argparse
import subprocess
import shutil
import requests
from pathlib import Path

# Carrega .env se existir
_env = Path(__file__).parent / ".env"
if _env.exists():
    for line in _env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

# --- Configuração ---
ELEVENLABS_API_KEY = os.environ.get("ELEVENLABS_API_KEY", "")
MODEL_ID = "eleven_multilingual_v2"

# Vozes brasileiras disponíveis no plano free
VOZES_BR = {
    "mateus":    "XrExE9yKIg1WjnnlVkGX",   # masculino, jovem, natural
    "giovanni":  "zcAOhNBS3c14rBihAFp1",   # masculino, grave, formal
    "default":   "pNInz6obpgDQGcFmaJgB",   # Adam – inglês mas funciona no multilingual
}

PUBLIC_DIR = os.path.join(os.path.dirname(__file__), "public")
os.makedirs(PUBLIC_DIR, exist_ok=True)


def listar_vozes():
    """Lista vozes disponíveis na conta."""
    headers = {"xi-api-key": ELEVENLABS_API_KEY}
    r = requests.get("https://api.elevenlabs.io/v1/voices", headers=headers)
    if r.status_code != 200:
        print(f"Erro ao listar vozes: {r.status_code} {r.text[:200]}")
        return
    vozes = r.json().get("voices", [])
    print(f"\n{'Nome':<30} {'ID':<30} {'Labels'}")
    print("-" * 80)
    for v in vozes:
        labels = ", ".join(f"{k}:{val}" for k, val in (v.get("labels") or {}).items())
        print(f"{v['name']:<30} {v['voice_id']:<30} {labels}")


def chars_para_palavras(text: str, char_starts: list, char_ends: list) -> list:
    """Converte timestamps de caracteres para timestamps de palavras."""
    words = []
    i = 0
    for token in text.split(" "):
        word = token.strip()
        if not word:
            i += len(token) + 1
            continue

        word_start = char_starts[i] if i < len(char_starts) else char_starts[-1]
        end_i = min(i + len(word) - 1, len(char_ends) - 1)
        word_end = char_ends[end_i]

        words.append({
            "word": word,
            "start": round(word_start, 3),
            "end": round(word_end, 3),
        })
        i += len(token) + 1  # +1 pelo espaço

    return words


def normalizar_audio(mp3_path: str):
    """Normaliza para -14 LUFS (dois passos EBU R128), remove silêncio final > 1,5 s."""
    if not shutil.which("ffmpeg"):
        print("AVISO: ffmpeg não encontrado — pulando normalização de áudio.")
        return

    tmp1 = mp3_path.replace(".mp3", "_tmp1.mp3")
    tmp2 = mp3_path.replace(".mp3", "_tmp2.mp3")

    # Passo 0: trim de silêncio final
    r0 = subprocess.run(
        ["ffmpeg", "-y", "-i", mp3_path,
         "-af", "silenceremove=stop_periods=-1:stop_duration=1.5:stop_threshold=-40dB",
         tmp1],
        capture_output=True, text=True
    )
    src = tmp1 if r0.returncode == 0 else mp3_path

    # Passo 1: medir loudness do arquivo (modo análise)
    r1 = subprocess.run(
        ["ffmpeg", "-y", "-i", src,
         "-af", "loudnorm=I=-14:TP=-1:LRA=11:print_format=json",
         "-f", "null", "-"],
        capture_output=True, text=True
    )
    # Extrai JSON do loudnorm (últimas linhas do stderr)
    combined = r1.stderr + r1.stdout
    m = re.search(r'\{[^}]+\}', combined, re.DOTALL)
    measured = {}
    if m:
        try:
            measured = json.loads(m.group(0))
        except json.JSONDecodeError:
            pass

    # Passo 2: aplicar normalização linear com os valores medidos
    if measured.get("input_i"):
        loudnorm_af = (
            f"loudnorm=I=-14:TP=-1:LRA=11:linear=true"
            f":measured_I={measured['input_i']}"
            f":measured_LRA={measured.get('input_lra', '0.0')}"
            f":measured_TP={measured.get('input_tp', '0.0')}"
            f":measured_thresh={measured.get('input_thresh', '-70.0')}"
            f":offset={measured.get('target_offset', '0.0')}"
        )
    else:
        loudnorm_af = "loudnorm=I=-14:TP=-1:LRA=11"

    r2 = subprocess.run(
        ["ffmpeg", "-y", "-i", src,
         "-af", loudnorm_af,
         "-ar", "44100",
         tmp2],
        capture_output=True, text=True
    )

    if r2.returncode == 0:
        os.replace(tmp2, mp3_path)
        print(f"  Áudio normalizado: -14 LUFS, silêncio final ≤ 1,5 s")
    else:
        print(f"  AVISO: normalização falhou — {r2.stderr[-300:]}")

    for f in [tmp1, tmp2]:
        if os.path.exists(f):
            os.remove(f)


def gerar(text: str, nome: str, voice_id: str):
    if not ELEVENLABS_API_KEY:
        print("ERRO: defina a variável de ambiente ELEVENLABS_API_KEY")
        print("  Windows:  set ELEVENLABS_API_KEY=sua_chave")
        print("  Linux/Mac: export ELEVENLABS_API_KEY=sua_chave")
        sys.exit(1)

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps"
    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "Content-Type": "application/json",
    }
    payload = {
        "text": text,
        "model_id": MODEL_ID,
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.80,
            "style": 0.20,
            "use_speaker_boost": True,
        },
    }

    print(f"Chamando ElevenLabs ({voice_id}) com {len(text)} chars...")
    r = requests.post(url, json=payload, headers=headers, timeout=60)

    if r.status_code != 200:
        print(f"Erro {r.status_code}: {r.text[:400]}")
        sys.exit(1)

    data = r.json()

    # --- Salvar MP3 ---
    audio_b64 = data.get("audio_base64", "")
    mp3_path = os.path.join(PUBLIC_DIR, f"{nome}.mp3")
    with open(mp3_path, "wb") as f:
        f.write(base64.b64decode(audio_b64))
    print(f"Audio salvo: {mp3_path}")
    normalizar_audio(mp3_path)

    # --- Converter timestamps ---
    alignment = data.get("alignment") or data.get("normalized_alignment", {})
    char_starts = alignment.get("character_start_times_seconds", [])
    char_ends   = alignment.get("character_end_times_seconds", [])
    chars       = alignment.get("characters", [])

    # Reconstrói o texto a partir dos chars alinhados (pode diferir levemente do input)
    aligned_text = "".join(chars) if chars else text

    words = chars_para_palavras(aligned_text, char_starts, char_ends)

    # --- Salvar JSON de timestamps ---
    ts_path = os.path.join(PUBLIC_DIR, f"{nome}_timestamps.json")
    with open(ts_path, "w", encoding="utf-8") as f:
        json.dump({"words": words, "text": text}, f, ensure_ascii=False, indent=2)
    print(f"Timestamps salvos: {ts_path}  ({len(words)} palavras)")

    # --- Gerar snippet TSX pronto para colar no Remotion ---
    tsx_lines = [
        f"// Cola este bloco em TesteCena.tsx (ou na composição do vídeo)",
        f"// Áudio: staticFile('{nome}.mp3')",
        f"",
        f"import {{ Audio, staticFile }} from 'remotion';",
        f"import {{ CineticCaption, secToFrame }} from '../../components/Caption/CineticCaption';",
        f"",
        f"// No componente:",
        f"const FPS = 60; // ajuste se usar fps diferente",
        f"",
        f"const words = [",
    ]
    for w in words:
        highlight = any(k in w["word"].lower() for k in ["nunca", "amanhã", "hipertimesia", "jamais"])
        h_str = ", highlight: true" if highlight else ""
        tsx_lines.append(
            f'  {{ word: "{w["word"]}", startFrame: secToFrame({w["start"]}, FPS), endFrame: secToFrame({w["end"]}, FPS){h_str} }},'
        )
    tsx_lines += [
        f"];",
        f"",
        f"// Dentro do return:",
        f"// <Audio src={{staticFile('{nome}.mp3')}} />",
        f"// <CineticCaption words={{words}} />",
    ]

    tsx_path = os.path.join(PUBLIC_DIR, f"{nome}_remotion.tsx")
    with open(tsx_path, "w", encoding="utf-8") as f:
        f.write("\n".join(tsx_lines))
    print(f"Snippet Remotion salvo: {tsx_path}")

    # Resumo
    duracao = words[-1]["end"] if words else 0
    print(f"\nResumo:")
    print(f"  Palavras: {len(words)}")
    print(f"  Duração:  {duracao:.1f}s")
    print(f"  Frames (60fps): {int(duracao * 60)}")
    print(f"\nPróximo passo:")
    print(f"  1. Copie {nome}_remotion.tsx para a sua composição")
    print(f"  2. Ajuste 'highlight: true' nas palavras que quer em amarelo")
    print(f"  3. npm run build para gerar o MP4 final com narração")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gera narração + timestamps para Remotion via ElevenLabs")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Texto direto para narrar")
    group.add_argument("--file", help="Arquivo .txt com o texto")
    group.add_argument("--listar-vozes", action="store_true", help="Lista vozes disponíveis na conta")
    parser.add_argument("--out", default="narracao", help="Nome base dos arquivos de saída (sem extensão)")
    parser.add_argument("--voice", default="mateus", help="Nome da voz (mateus, giovanni) ou voice_id direto")

    args = parser.parse_args()

    if args.listar_vozes:
        listar_vozes()
        sys.exit(0)

    text = args.text
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            text = f.read().strip()

    voice_id = VOZES_BR.get(args.voice.lower(), args.voice)

    gerar(text=text, nome=args.out, voice_id=voice_id)
