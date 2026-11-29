"""
setup_comfyui.py
----------------
Instala e configura ComfyUI + FLUX.1-schnell GGUF para RTX 4050 6GB.
Execute UMA VEZ no terminal:
  python tools/setup_comfyui.py

O que faz:
  1. Clona ComfyUI em TikTok-Storyboards/ComfyUI/
  2. Instala PyTorch CUDA 12.1
  3. Instala dependências do ComfyUI
  4. Instala ComfyUI-GGUF (nó para modelos quantizados)
  5. Baixa modelos FLUX schnell GGUF (Q4, ~6 GB total)
  6. Baixa VAE e CLIP necessários
  7. Instala pacote mcp para o servidor MCP
  8. Registra o servidor MCP no Claude Code
"""
import os, sys, subprocess, json, shutil
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent  # TikTok-Storyboards/
COMFY_DIR = ROOT / "ComfyUI"
TOOL_DIR = Path(__file__).parent
HF_BASE = "https://huggingface.co"

def run(cmd, cwd=None, check=True):
    print(f"\n>>> {cmd}")
    r = subprocess.run(cmd, shell=True, cwd=cwd or Path.cwd())
    if check and r.returncode != 0:
        print(f"ERRO (código {r.returncode}). Verifique e tente novamente.")
        sys.exit(r.returncode)
    return r.returncode

def baixar_modelo(url: str, destino: Path):
    if destino.exists():
        print(f"  ja existe: {destino.name}")
        return
    destino.parent.mkdir(parents=True, exist_ok=True)
    print(f"  baixando {destino.name} ...")
    # usa wget se disponível, senão curl, senão python
    if shutil.which("wget"):
        run(f'wget -q --show-progress -O "{destino}" "{url}"', check=False)
    elif shutil.which("curl"):
        run(f'curl -L --progress-bar -o "{destino}" "{url}"', check=False)
    else:
        import urllib.request
        urllib.request.urlretrieve(url, destino)
    if destino.exists() and destino.stat().st_size > 1_000_000:
        print(f"  OK: {destino.name} ({destino.stat().st_size // 1_048_576} MB)")
    else:
        print(f"  FALHOU: {destino.name}")

# ─── PASSO 1: Clonar ComfyUI ──────────────────────────────────────────────────
print("\n=== 1/7  Clonando ComfyUI ===")
if not (COMFY_DIR / ".git").exists():
    run(f'git clone https://github.com/comfyanonymous/ComfyUI "{COMFY_DIR}"')
else:
    print("  ComfyUI ja existe, atualizando...")
    run("git pull", cwd=COMFY_DIR, check=False)

# ─── PASSO 2: PyTorch CUDA 12.1 ───────────────────────────────────────────────
print("\n=== 2/7  Instalando PyTorch CUDA ===")
run("pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")

# ─── PASSO 3: Dependências ComfyUI ────────────────────────────────────────────
print("\n=== 3/7  Instalando dependencias do ComfyUI ===")
run(f'pip install -r "{COMFY_DIR / "requirements.txt"}"')

# ─── PASSO 4: ComfyUI-GGUF ────────────────────────────────────────────────────
print("\n=== 4/7  Instalando ComfyUI-GGUF ===")
gguf_dir = COMFY_DIR / "custom_nodes" / "ComfyUI-GGUF"
if not gguf_dir.exists():
    run(f'git clone https://github.com/city96/ComfyUI-GGUF "{gguf_dir}"')
    run(f'pip install -r "{gguf_dir / "requirements.txt"}"', check=False)
else:
    print("  ComfyUI-GGUF ja instalado")

# ─── PASSO 5: Modelos FLUX schnell GGUF ───────────────────────────────────────
print("\n=== 5/7  Baixando modelos FLUX ===")

# FLUX.1-schnell GGUF Q4_K_S (~3.9 GB) — cabe em 6 GB VRAM com --lowvram
unet_dir = COMFY_DIR / "models" / "unet"
baixar_modelo(
    f"{HF_BASE}/city96/FLUX.1-schnell-gguf/resolve/main/flux1-schnell-Q4_K_S.gguf",
    unet_dir / "flux1-schnell-Q4_K_S.gguf"
)

# VAE (~330 MB)
vae_dir = COMFY_DIR / "models" / "vae"
baixar_modelo(
    f"{HF_BASE}/black-forest-labs/FLUX.1-schnell/resolve/main/ae.safetensors",
    vae_dir / "ae.safetensors"
)

# CLIP L (~250 MB)
clip_dir = COMFY_DIR / "models" / "clip"
baixar_modelo(
    f"{HF_BASE}/comfyanonymous/flux_text_encoders/resolve/main/clip_l.safetensors",
    clip_dir / "clip_l.safetensors"
)

# T5XXL FP8 (~4.6 GB) — versão fp8 para caber na RAM
baixar_modelo(
    f"{HF_BASE}/comfyanonymous/flux_text_encoders/resolve/main/t5xxl_fp8_e4m3fn.safetensors",
    clip_dir / "t5xxl_fp8_e4m3fn.safetensors"
)

# ─── PASSO 6: Pacote mcp ──────────────────────────────────────────────────────
print("\n=== 6/7  Instalando pacote mcp ===")
run("pip install mcp requests Pillow")

# ─── PASSO 7: Registrar MCP no Claude Code ────────────────────────────────────
print("\n=== 7/7  Registrando servidor MCP no Claude Code ===")
mcp_server_path = (TOOL_DIR / "comfyui_mcp_server.py").resolve()
claude_config = Path.home() / ".claude" / "claude_desktop_config.json"
claude_config.parent.mkdir(parents=True, exist_ok=True)

cfg = {}
if claude_config.exists():
    try:
        cfg = json.loads(claude_config.read_text(encoding="utf-8"))
    except Exception:
        pass

cfg.setdefault("mcpServers", {})["comfyui"] = {
    "command": sys.executable,
    "args": [str(mcp_server_path)],
    "env": {}
}

claude_config.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"  MCP registrado em: {claude_config}")

# ─── Criar .bat para iniciar ComfyUI ──────────────────────────────────────────
bat = TOOL_DIR / "start_comfyui.bat"
bat.write_text(
    f'@echo off\n'
    f'echo Iniciando ComfyUI...\n'
    f'cd /d "{COMFY_DIR}"\n'
    f'python main.py --lowvram --preview-method auto\n'
    f'pause\n',
    encoding="utf-8"
)
print(f"\n  Atalho criado: {bat}")

print("""
╔══════════════════════════════════════════════════════╗
║  SETUP CONCLUIDO!                                    ║
║                                                      ║
║  Proximos passos:                                    ║
║  1. Execute:  tools\\start_comfyui.bat               ║
║     (mantena o terminal aberto)                      ║
║  2. Reinicie o Claude Code                           ║
║  3. Me diga: "o ComfyUI esta rodando"               ║
║                                                      ║
║  Interface web: http://localhost:8188                ║
╚══════════════════════════════════════════════════════╝
""")
