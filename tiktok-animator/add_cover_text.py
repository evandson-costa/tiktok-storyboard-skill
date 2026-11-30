"""
Adiciona texto de capa sobre a cena gerada pelo FLUX.
Uso: python add_cover_text.py
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

BASE   = Path(__file__).parent / "public" / "images"
SRC    = BASE / "oarquivomorto_cena.png"
DST    = BASE / "oarquivomorto_capa_final.png"

FONT_BOLD  = "C:/Windows/Fonts/arialbd.ttf"
FONT_BLACK = "C:/Windows/Fonts/impact.ttf"  # mais pesado que arialbd

img = Image.open(SRC).convert("RGBA")
W, H = img.size  # 576 x 1024

draw = ImageDraw.Draw(img)


def stroke_text(draw, text, x, y, font, fill, stroke_color, stroke_width, anchor="mm"):
    for dx in range(-stroke_width, stroke_width + 1):
        for dy in range(-stroke_width, stroke_width + 1):
            if dx != 0 or dy != 0:
                draw.text((x + dx, y + dy), text, font=font, fill=stroke_color, anchor=anchor)
    draw.text((x, y), text, font=font, fill=fill, anchor=anchor)


# ── dimensões base ──────────────────────────────────────────────
cx = W // 2          # centro horizontal
top_band = H * 0.30  # terço superior (até y≈307 em 1024px)

# ── fontes ──────────────────────────────────────────────────────
size_title  = int(W * 0.145)   # ~84px em 576
size_morto  = int(W * 0.175)   # ~101px — "MORTO" maior
size_parte  = int(W * 0.062)   # ~36px — "PARTE 2" menor
stroke_lg   = int(W * 0.018)   # ~10px stroke nos títulos
stroke_sm   = int(W * 0.010)   # ~6px stroke no PARTE 2

f_title = ImageFont.truetype(FONT_BLACK, size_title)
f_morto = ImageFont.truetype(FONT_BLACK, size_morto)
f_parte = ImageFont.truetype(FONT_BOLD,  size_parte)

# ── posições Y ──────────────────────────────────────────────────
y_arquivo = int(H * 0.082)    # "O ARQUIVO"  — linha 1
y_morto   = int(H * 0.168)    # "MORTO"      — linha 2
y_parte   = int(H * 0.238)    # "PARTE 2"    — abaixo

# ── renderiza ───────────────────────────────────────────────────
# Linha 1: "O ARQUIVO" — branco com contorno preto
stroke_text(draw, "O ARQUIVO", cx, y_arquivo, f_title,
            fill=(255, 255, 255, 255),
            stroke_color=(0, 0, 0, 255),
            stroke_width=stroke_lg)

# Linha 2: "MORTO" — amarelo com contorno preto
stroke_text(draw, "MORTO", cx, y_morto, f_morto,
            fill=(255, 215, 0, 255),
            stroke_color=(0, 0, 0, 255),
            stroke_width=stroke_lg)

# Linha 3: "PARTE 2" — branco menor com contorno preto
stroke_text(draw, "PARTE 2", cx, y_parte, f_parte,
            fill=(255, 255, 255, 255),
            stroke_color=(0, 0, 0, 255),
            stroke_width=stroke_sm)

img = img.convert("RGB")
img.save(DST, quality=95)
print(f"Salvo: {DST}")
print(f"Tamanho: {W}x{H}")
