"""
gerar_imagens_gemini.py
-----------------------
Gera imagens de cena via Google Gemini (Imagen 3) e salva em public/images/.
Uso:
  python gerar_imagens_gemini.py --prompt "quarto de estudante, flat design" --out quarto_bg
  python gerar_imagens_gemini.py --cena reuniao
  python gerar_imagens_gemini.py --todas
"""
import os, sys, json, argparse, base64, requests
from pathlib import Path

# Carrega .env
_env = Path(__file__).parent / ".env"
if _env.exists():
    for line in _env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
OUTPUT_DIR = Path(__file__).parent / "public" / "images"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Prompts pré-definidos para cada cena do vídeo Hipertimesia
CENAS = {
    "quarto_bg": (
        "student bedroom background, flat design illustration, warm colors, "
        "bookshelf with colorful books, map on wall, cozy desk, TikTok vertical 9:16, "
        "cartoon style, no people, clean simple shapes"
    ),
    "sala_aula_bg": (
        "elementary school classroom background, flat design illustration, "
        "green chalkboard at front, wooden desks in rows, warm golden light, "
        "TikTok vertical 9:16, cartoon style, no people, slightly sepia warm tone"
    ),
    "reuniao_bg": (
        "modern corporate meeting room background, daytime, large windows with city view, "
        "long wooden conference table, office chairs, bright clean lighting, "
        "flat design illustration, TikTok vertical 9:16, cartoon style, no people"
    ),
    "rua_bg": (
        "colorful cartoon city street background, daytime, blue sky with white clouds, "
        "colorful buildings on both sides, trees on sidewalks, flat design illustration, "
        "TikTok vertical 9:16, bright cheerful colors, no people, cars on road"
    ),
    "neuronio_bg": (
        "abstract neural network background, dark navy blue, glowing blue and orange neurons "
        "connected by thin lines, synapses, brain scan aesthetic, flat design, "
        "TikTok vertical 9:16, minimalist, no people"
    ),
}


MODEL = "gemini-2.5-flash-image"


def gerar_imagem(prompt: str, nome: str):
    if not GEMINI_API_KEY:
        print("ERRO: GEMINI_API_KEY nao encontrada no .env")
        sys.exit(1)

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{MODEL}:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }

    print(f"Gerando '{nome}' com {MODEL}...")
    r = requests.post(url, json=payload, timeout=90)

    if r.status_code != 200:
        print(f"Erro {r.status_code}: {r.text[:400]}")
        return None

    data = r.json()
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    img_part = next((p for p in parts if "inlineData" in p), None)
    if not img_part:
        print(f"Sem imagem retornada. Resposta: {json.dumps(data)[:300]}")
        return None

    img_b64 = img_part["inlineData"]["data"]
    out_path = OUTPUT_DIR / f"{nome}.png"
    with open(out_path, "wb") as f:
        f.write(base64.b64decode(img_b64))
    print(f"Salvo: {out_path}")
    return out_path


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--prompt", help="Prompt livre para gerar imagem")
    g.add_argument("--cena", choices=list(CENAS.keys()), help="Cena pré-definida")
    g.add_argument("--todas", action="store_true", help="Gera todas as cenas pré-definidas")
    p.add_argument("--out", default="imagem", help="Nome do arquivo de saída (sem extensão)")
    args = p.parse_args()

    if args.todas:
        for nome, prompt in CENAS.items():
            gerar_imagem(prompt, nome)
    elif args.cena:
        gerar_imagem(CENAS[args.cena], args.cena)
    else:
        gerar_imagem(args.prompt, args.out)
