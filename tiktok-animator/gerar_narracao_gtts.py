
"""
gerar_narracao_gtts.py — fallback gratuito (gTTS + Whisper)
Gera MP3 com Google TTS e extrai timestamps palavra-por-palavra via Whisper.
Mesmo output que gerar_narracao.py → compatível com CineticCaption.
"""
import os, sys, json, argparse, tempfile
from pathlib import Path
from gtts import gTTS
from faster_whisper import WhisperModel

# Carrega .env se existir
_env = Path(__file__).parent / ".env"
if _env.exists():
    for line in _env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

PUBLIC_DIR = os.path.join(os.path.dirname(__file__), "public")
os.makedirs(PUBLIC_DIR, exist_ok=True)


def gerar(text: str, nome: str, lang: str = "pt"):
    mp3_path = os.path.join(PUBLIC_DIR, f"{nome}.mp3")

    print(f"Gerando audio gTTS ({lang})...")
    tts = gTTS(text=text, lang=lang, tld="com.br", slow=False)
    tts.save(mp3_path)
    print(f"Audio salvo: {mp3_path}")

    print("Transcrevendo com Whisper (word timestamps)...")
    model = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(
        mp3_path,
        language="pt",
        word_timestamps=True,
        beam_size=5,
    )

    words = []
    for seg in segments:
        for w in (seg.words or []):
            words.append({
                "word": w.word.strip(),
                "start": round(w.start, 3),
                "end": round(w.end, 3),
            })

    # Salva JSON
    ts_path = os.path.join(PUBLIC_DIR, f"{nome}_timestamps.json")
    with open(ts_path, "w", encoding="utf-8") as f:
        json.dump({"words": words, "text": text}, f, ensure_ascii=False, indent=2)
    print(f"Timestamps: {ts_path}  ({len(words)} palavras)")

    # Palavras-chave que ficam em amarelo (ajuste conforme o roteiro)
    HIGHLIGHTS = {
        "hiperthymesia", "nunca", "jamais", "amanhã", "ctrl+z",
        "dez", "cem", "hipocampo", "amígdala", "deletar",
    }

    # Gera snippet TSX
    tsx_lines = [
        f"// Narração gerada via gTTS + Whisper — substitua pelo ElevenLabs depois",
        f"// Arquivo: public/{nome}.mp3",
        f"",
        f"import {{ Audio, staticFile }} from 'remotion';",
        f"import {{ CineticCaption, secToFrame }} from '../../components/Caption/CineticCaption';",
        f"",
        f"const FPS = 60;",
        f"",
        f"const words = [",
    ]
    for w in words:
        clean = w["word"].lower().strip(".,!?;:")
        h = ", highlight: true" if clean in HIGHLIGHTS else ""
        tsx_lines.append(
            f'  {{ word: "{w["word"].strip()}", startFrame: secToFrame({w["start"]}, FPS),'
            f' endFrame: secToFrame({w["end"]}, FPS){h} }},'
        )
    tsx_lines += [
        f"];",
        f"",
        f"// No return da composição:",
        f"// <Audio src={{staticFile('{nome}.mp3')}} />",
        f"// <CineticCaption words={{words}} />",
    ]

    tsx_path = os.path.join(PUBLIC_DIR, f"{nome}_remotion.tsx")
    with open(tsx_path, "w", encoding="utf-8") as f:
        f.write("\n".join(tsx_lines))
    print(f"Snippet Remotion: {tsx_path}")

    duracao = words[-1]["end"] if words else 0
    print(f"\nDuracao: {duracao:.1f}s  |  Frames 60fps: {int(duracao * 60)}")
    print(f"Pronto! Copie o bloco de {nome}_remotion.tsx para a composicao.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--text")
    g.add_argument("--file")
    p.add_argument("--out", default="narracao")
    p.add_argument("--lang", default="pt")
    args = p.parse_args()

    text = args.text or open(args.file, encoding="utf-8").read().strip()
    gerar(text=text, nome=args.out, lang=args.lang)
