"""
gerar_backgrounds.py
--------------------
Gera imagens de fundo para cada cena do Hipertimesia via ComfyUI local.
Salva em public/images/ no formato 576x1024 (TikTok 9:16).

Uso:
  python gerar_backgrounds.py          # todas as cenas
  python gerar_backgrounds.py quarto   # cena especifica
"""
import sys, json, time, random, urllib.request, shutil
from pathlib import Path

COMFY_URL = "http://127.0.0.1:8188"
PROJECT_DIR = Path(__file__).parent
PUBLIC_IMAGES = PROJECT_DIR / "public" / "images"
PUBLIC_IMAGES.mkdir(parents=True, exist_ok=True)
COMFY_ROOT = PROJECT_DIR.parent / "ComfyUI"

# ─── Prompts otimizados para FLUX schnell ────────────────────────────────────
CENAS = {
    "quarto_bg": {
        "prompt": (
            "cozy student bedroom, flat cartoon illustration, warm golden lamp light, "
            "wooden bookshelf full of colorful books on left wall, world map poster pinned on wall, "
            "wooden study desk with open laptop and notebooks stacked, cozy rug on floor, "
            "warm orange cream color palette, 2D flat design, no people, simple clean shapes, "
            "vertical 9:16, vivid warm tones, slightly dim atmospheric lighting"
        ),
        "steps": 6,
    },
    "sala_aula_bg": {
        "prompt": (
            "elementary school classroom background, flat cartoon illustration, "
            "large green chalkboard at front wall with chalk writing equations and diagrams, "
            "rows of small wooden student desks, afternoon golden sunlight through side windows, "
            "warm sepia golden color palette, dusty chalk atmosphere, teacher's desk at front, "
            "2D flat design, no people, clean simple shapes, vertical 9:16"
        ),
        "steps": 6,
    },
    "reuniao_bg": {
        "prompt": (
            "modern corporate conference room background, flat cartoon illustration, "
            "large panoramic floor-to-ceiling windows showing colorful daytime city skyline, "
            "blue sky outside with white clouds, tall colorful buildings visible, "
            "long dark wooden conference table centered, black office chairs around it, "
            "bright clean office lighting, white walls, blue and cream color palette, "
            "2D flat design, no people, clean shapes, vertical 9:16"
        ),
        "steps": 6,
    },
    "rua_bg": {
        "prompt": (
            "colorful cartoon city street background, flat illustration, "
            "vibrant daytime scene, bright blue sky with fluffy white clouds, "
            "tall colorful buildings lining both sides of wide road: green, yellow, orange, blue, purple buildings, "
            "green leafy trees on sidewalks, road with lane markings in center, "
            "streetlamp on corner, vivid saturated color palette, cheerful sunny atmosphere, "
            "2D flat design, no people no cars, clean shapes, vertical 9:16"
        ),
        "steps": 6,
    },
    "neuronio_bg": {
        "prompt": (
            "abstract neural network background, dark navy blue background, "
            "glowing bright blue and orange neurons as small circles connected by thin luminous lines, "
            "synaptic connections branching outward, brain neural pathway aesthetic, "
            "bioluminescent glow effect, deep space dark atmosphere, "
            "flat design minimalist, no people, vertical 9:16"
        ),
        "steps": 6,
    },
}

W, H = 576, 1024


def comfy_online():
    try:
        urllib.request.urlopen(f"{COMFY_URL}/system_stats", timeout=3)
        return True
    except Exception:
        return False


def workflow_flux(prompt, steps, seed, nome):
    return {
        "1": {"class_type": "UnetLoaderGGUF",
              "inputs": {"unet_name": "flux1-schnell-Q4_K_S.gguf"}},
        "2": {"class_type": "DualCLIPLoader",
              "inputs": {"clip_name1": "t5xxl_fp8_e4m3fn.safetensors",
                         "clip_name2": "clip_l.safetensors", "type": "flux"}},
        "3": {"class_type": "VAELoader",
              "inputs": {"vae_name": "ae.safetensors"}},
        "4": {"class_type": "CLIPTextEncode",
              "inputs": {"clip": ["2", 0], "text": prompt}},
        "5": {"class_type": "EmptySD3LatentImage",
              "inputs": {"width": W, "height": H, "batch_size": 1}},
        "6": {"class_type": "FluxGuidance",
              "inputs": {"conditioning": ["4", 0], "guidance": 3.5}},
        "7": {"class_type": "KSampler",
              "inputs": {"model": ["1", 0], "positive": ["6", 0],
                         "negative": ["4", 0], "latent_image": ["5", 0],
                         "sampler_name": "euler", "scheduler": "simple",
                         "steps": steps, "cfg": 1.0, "denoise": 1.0, "seed": seed}},
        "8": {"class_type": "VAEDecode",
              "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage",
              "inputs": {"images": ["8", 0], "filename_prefix": nome}},
    }


def enviar_e_aguardar(wf, timeout=180):
    payload = json.dumps({"prompt": wf}).encode()
    req = urllib.request.Request(
        f"{COMFY_URL}/prompt", data=payload,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        resp = json.loads(r.read())
    pid = resp.get("prompt_id")
    print(f"  prompt_id: {pid}")

    for i in range(timeout):
        time.sleep(1)
        try:
            with urllib.request.urlopen(f"{COMFY_URL}/history/{pid}", timeout=5) as r:
                hist = json.loads(r.read())
            if pid in hist:
                for node_out in hist[pid].get("outputs", {}).values():
                    imgs = node_out.get("images", [])
                    if imgs:
                        return imgs[0]["filename"]
        except Exception:
            pass
        if i % 10 == 9:
            print(f"  aguardando... {i+1}s")
    return None


def copiar(filename, nome):
    output_dir = COMFY_ROOT / "output"
    matches = sorted(
        list(output_dir.glob(f"{filename}*")) + list(output_dir.glob(f"*{filename}*")),
        key=lambda p: p.stat().st_mtime, reverse=True
    )
    if not matches:
        direct = output_dir / filename
        if direct.exists():
            matches = [direct]
    if not matches:
        return None
    dst = PUBLIC_IMAGES / f"{nome}.png"
    shutil.copy2(matches[0], dst)
    return dst


def gerar(nome, cfg):
    seed = random.randint(0, 2**32 - 1)
    print(f"\n[{nome}] gerando com seed {seed}...")
    wf = workflow_flux(cfg["prompt"], cfg.get("steps", 6), seed, nome)
    filename = enviar_e_aguardar(wf)
    if not filename:
        print(f"  TIMEOUT — {nome} falhou")
        return False
    dst = copiar(filename, nome)
    if dst:
        print(f"  Salvo: {dst}  ({dst.stat().st_size // 1024} KB)")
        return True
    print(f"  Gerado no ComfyUI como '{filename}', mas nao copiado.")
    return False


if __name__ == "__main__":
    if not comfy_online():
        print("ComfyUI OFFLINE. Execute tools\\start_comfyui.bat primeiro.")
        sys.exit(1)

    alvo = sys.argv[1].lower() if len(sys.argv) > 1 else None
    cenas = {k: v for k, v in CENAS.items() if alvo is None or k.startswith(alvo)}

    if not cenas:
        print(f"Cena '{alvo}' nao encontrada. Opcoes: {', '.join(CENAS)}")
        sys.exit(1)

    print(f"Gerando {len(cenas)} imagem(ns) — 576x1024 cada")
    ok, fail = 0, 0
    for nome, cfg in cenas.items():
        if gerar(nome, cfg):
            ok += 1
        else:
            fail += 1

    print(f"\nConcluido: {ok} OK, {fail} falha(s)")
    print(f"Imagens em: {PUBLIC_IMAGES}")
