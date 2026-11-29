"""Gera 3 opções de imagem de perfil para o canal @detudo.ai no TikTok (1080x1080)."""
import requests
import urllib.parse
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")

OUTPUT_DIR = "assets_canal"
os.makedirs(OUTPUT_DIR, exist_ok=True)

ZE_BASE = (
    "3D flat shading render, cel-shaded chibi cartoon character, "
    "compact round head, big bright eyes with round tinted brown glasses, "
    "rosy pink blush marks on cheeks, dark navy blue hoodie, "
    "young adult male, smooth flat surfaces, vibrant clean colors, blender EEVEE style"
)

opcoes = [
    {
        "id": 1,
        "seed": 42,
        "nome": "ze_cerebro_glow",
        "descricao": "Zé de frente, sorriso leve, fundo escuro com cérebro holográfico brilhando atrás",
        "prompt": (
            f"{ZE_BASE}, "
            "medium close-up portrait centered, slight confident smile, looking directly at camera, "
            "dark deep navy background, large glowing translucent human brain floating behind him "
            "with orange and blue neural pulse lights, neural network lines radiating outward, "
            "dramatic cinematic lighting from below and sides, sharp crisp render, "
            "1:1 square aspect ratio, centered composition, high quality"
        ),
    },
    {
        "id": 2,
        "seed": 1337,
        "nome": "ze_pose_dedo_cabeca",
        "descricao": "Zé de lado, dedo apontando para a cabeça, fundo gradiente escuro",
        "prompt": (
            f"{ZE_BASE}, "
            "medium shot slightly angled, one finger pointing to side of head in 'thinking' gesture, "
            "knowing confident expression, slight eyebrow raise, "
            "dark gradient background from deep purple to dark navy, "
            "subtle geometric hexagon pattern in background, clean bright rim light on character, "
            "dynamic modern composition, 1:1 square aspect ratio, high quality, sharp"
        ),
    },
    {
        "id": 3,
        "seed": 2048,
        "nome": "ze_cabeca_aberta_ideia",
        "descricao": "Zé com topo da cabeça aberto, engrenagens e IA saindo — conceito de 'mente aberta'",
        "prompt": (
            f"{ZE_BASE}, "
            "medium portrait shot, top of head open like a lid, glowing golden orange gears and "
            "circuit board patterns emerging upward, tiny holographic brain icons and question marks "
            "floating out, amazed wide eyes expression, mouth open slightly in wonder, "
            "dark charcoal background, warm orange and cyan accent lights, "
            "concept art style, 1:1 square aspect ratio, centered composition, high quality"
        ),
    },
]

def gerar_imagem(opcao, tentativa=1):
    fname = f"{OUTPUT_DIR}/perfil_{opcao['id']:02d}_{opcao['nome']}.jpg"
    if os.path.exists(fname) and os.path.getsize(fname) > 5000:
        print(f"  SKIP opcao {opcao['id']} -> ja existe: {fname}")
        return True

    prompt_enc = urllib.parse.quote(opcao["prompt"])
    url = (
        f"https://image.pollinations.ai/prompt/{prompt_enc}"
        f"?width=1080&height=1080&seed={opcao['seed']}&model=flux"
        "&enhance=false&nologo=true&nofeed=true"
    )
    print(f"  Gerando opcao {opcao['id']}: {opcao['descricao']}")
    try:
        r = requests.get(url, timeout=120)
        if r.status_code == 200 and len(r.content) > 5000:
            with open(fname, "wb") as f:
                f.write(r.content)
            print(f"  OK -> {fname}")
            return True
        elif r.status_code == 429 and tentativa < 3:
            print(f"  WAIT opcao {opcao['id']} - rate limit, aguardando 60s...")
            time.sleep(60)
            return gerar_imagem(opcao, tentativa + 1)
        else:
            print(f"  ERRO opcao {opcao['id']} - status {r.status_code}")
            return False
    except Exception as e:
        print(f"  ERRO opcao {opcao['id']} - {e}")
        return False

print("Gerando 3 opcoes de imagem de perfil para @detudo.ai\n")
erros = []
for op in opcoes:
    ok = gerar_imagem(op)
    if not ok:
        erros.append(op["id"])
    if op != opcoes[-1]:
        print("  aguardando 48s (rate limit)...")
        time.sleep(48)

print(f"\nConcluido: {len(opcoes)-len(erros)}/{len(opcoes)} imagens geradas em ./{OUTPUT_DIR}/")
if erros:
    print(f"Falhas: {erros}")
