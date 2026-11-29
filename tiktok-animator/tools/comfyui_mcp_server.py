"""
comfyui_mcp_server.py
---------------------
Servidor MCP que conecta Claude Code ao ComfyUI local.
Iniciado automaticamente pelo Claude Code após o setup.

Ferramentas expostas:
  - gerar_imagem(prompt, nome, largura, altura, steps, seed)
  - listar_imagens()
  - abrir_comfyui()
"""
import sys, os, json, time, random, base64, urllib.request, urllib.error
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Localização do projeto
PROJECT_DIR = Path(__file__).parent.parent
PUBLIC_IMAGES = PROJECT_DIR / "public" / "images"
PUBLIC_IMAGES.mkdir(parents=True, exist_ok=True)

COMFY_URL = "http://127.0.0.1:8188"

mcp = FastMCP("ComfyUI Image Generator")


def _comfy_disponivel() -> bool:
    try:
        urllib.request.urlopen(f"{COMFY_URL}/system_stats", timeout=2)
        return True
    except Exception:
        return False


def _workflow_flux(
    prompt: str,
    largura: int,
    altura: int,
    steps: int,
    seed: int,
    nome_arquivo: str,
) -> dict:
    """Workflow FLUX.1-schnell GGUF para ComfyUI."""
    return {
        "1": {
            "class_type": "UnetLoaderGGUF",
            "inputs": {"unet_name": "flux1-schnell-Q4_K_S.gguf"},
        },
        "2": {
            "class_type": "DualCLIPLoader",
            "inputs": {
                "clip_name1": "t5xxl_fp8_e4m3fn.safetensors",
                "clip_name2": "clip_l.safetensors",
                "type": "flux",
            },
        },
        "3": {
            "class_type": "VAELoader",
            "inputs": {"vae_name": "ae.safetensors"},
        },
        "4": {
            "class_type": "CLIPTextEncode",
            "inputs": {"clip": ["2", 0], "text": prompt},
        },
        "5": {
            "class_type": "EmptySD3LatentImage",
            "inputs": {"width": largura, "height": altura, "batch_size": 1},
        },
        "6": {
            "class_type": "FluxGuidance",
            "inputs": {"conditioning": ["4", 0], "guidance": 3.5},
        },
        "7": {
            "class_type": "KSampler",
            "inputs": {
                "model": ["1", 0],
                "positive": ["6", 0],
                "negative": ["4", 0],
                "latent_image": ["5", 0],
                "sampler_name": "euler",
                "scheduler": "simple",
                "steps": steps,
                "cfg": 1.0,
                "denoise": 1.0,
                "seed": seed,
            },
        },
        "8": {
            "class_type": "VAEDecode",
            "inputs": {"samples": ["7", 0], "vae": ["3", 0]},
        },
        "9": {
            "class_type": "SaveImage",
            "inputs": {
                "images": ["8", 0],
                "filename_prefix": nome_arquivo,
            },
        },
    }


def _enviar_workflow(workflow: dict) -> str | None:
    """Envia workflow ao ComfyUI e aguarda conclusão. Retorna caminho da imagem."""
    payload = json.dumps({"prompt": workflow}).encode()
    req = urllib.request.Request(
        f"{COMFY_URL}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            resp = json.loads(r.read())
        prompt_id = resp.get("prompt_id")
    except Exception as e:
        return None

    # Aguarda conclusão (poll a cada 1s, até 120s)
    for _ in range(120):
        time.sleep(1)
        try:
            with urllib.request.urlopen(f"{COMFY_URL}/history/{prompt_id}", timeout=5) as r:
                hist = json.loads(r.read())
            if prompt_id in hist:
                outputs = hist[prompt_id].get("outputs", {})
                for node_out in outputs.values():
                    imgs = node_out.get("images", [])
                    if imgs:
                        return imgs[0].get("filename")
        except Exception:
            continue
    return None


def _copiar_para_public(filename: str, nome: str) -> Path | None:
    """Busca imagem gerada no output do ComfyUI e copia para public/images/."""
    comfy_root = Path(__file__).parent.parent.parent / "ComfyUI"
    output_dir = comfy_root / "output"
    # Busca o arquivo mais recente com o prefixo
    matches = sorted(output_dir.glob(f"{filename}*"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not matches:
        # Tenta pelo nome direto
        direct = output_dir / filename
        if direct.exists():
            matches = [direct]
    if not matches:
        return None
    src = matches[0]
    dst = PUBLIC_IMAGES / f"{nome}.png"
    import shutil
    shutil.copy2(src, dst)
    return dst


@mcp.tool()
def gerar_imagem(
    prompt: str,
    nome: str = "cena",
    largura: int = 576,
    altura: int = 1024,
    steps: int = 4,
    seed: int = -1,
) -> str:
    """
    Gera uma imagem com FLUX.1-schnell via ComfyUI local.

    Args:
        prompt: Descrição da imagem em inglês (melhor resultado)
        nome: Nome do arquivo de saída (sem extensão), salvo em public/images/
        largura: Largura em pixels (padrão 576 — TikTok 9:16)
        altura: Altura em pixels (padrão 1024 — TikTok 9:16)
        steps: Número de passos (4 = rápido para schnell)
        seed: Semente (-1 = aleatório)
    """
    if not _comfy_disponivel():
        return (
            "ComfyUI nao esta rodando. Execute tools/start_comfyui.bat "
            "em um terminal separado e tente novamente."
        )

    if seed < 0:
        seed = random.randint(0, 2**32 - 1)

    workflow = _workflow_flux(prompt, largura, altura, steps, seed, nome)
    filename = _enviar_workflow(workflow)

    if not filename:
        return "Timeout ou erro na geracao. Verifique o terminal do ComfyUI."

    dst = _copiar_para_public(filename, nome)
    if dst:
        return f"Imagem salva em: {dst}\nUse no Remotion: staticFile('images/{nome}.png')"
    return f"Gerado no ComfyUI como '{filename}', mas nao foi possivel copiar para public/images/."


@mcp.tool()
def listar_imagens() -> str:
    """Lista todas as imagens geradas em public/images/."""
    imgs = sorted(PUBLIC_IMAGES.glob("*.png"))
    if not imgs:
        return "Nenhuma imagem gerada ainda em public/images/."
    return "\n".join(f"  images/{p.name}  ({p.stat().st_size // 1024} KB)" for p in imgs)


@mcp.tool()
def status_comfyui() -> str:
    """Verifica se o ComfyUI está rodando e retorna informações do sistema."""
    if not _comfy_disponivel():
        return "ComfyUI OFFLINE. Execute: tools\\start_comfyui.bat"
    try:
        with urllib.request.urlopen(f"{COMFY_URL}/system_stats", timeout=3) as r:
            stats = json.loads(r.read())
        vram = stats.get("system", {}).get("vram_free", 0) // 1_048_576
        return f"ComfyUI ONLINE em {COMFY_URL}\nVRAM livre: {vram} MB"
    except Exception as e:
        return f"ComfyUI respondeu mas erro ao ler stats: {e}"


if __name__ == "__main__":
    mcp.run(transport="stdio")
