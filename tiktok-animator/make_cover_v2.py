"""
Monta a capa final 1080x1920:
  - cena em full-width como fundo (personagem + arquivo)
  - gradiente escuro no topo para legibilidade
  - três fichas desenhadas pelo Pillow em posições exatas
  - texto "O ARQUIVO / MORTO / PARTE 2" com topo em y=300
"""
from PIL import Image, ImageDraw, ImageFont
import math
from pathlib import Path

BASE   = Path(__file__).parent / "public" / "images"
SRC    = BASE / "oarquivomorto_cena_v5.png"
DST    = BASE / "oarquivomorto_capa_v2_final.png"

FONT_BLACK = "C:/Windows/Fonts/impact.ttf"
FONT_BOLD  = "C:/Windows/Fonts/arialbd.ttf"

W, H = 1080, 1920

# ── escala cena para full-width ─────────────────────────────────
scene_raw = Image.open(SRC).convert("RGB")
sw, sh = scene_raw.size            # 576 × 1024
scale  = W / sw                   # 1.875
new_h  = int(sh * scale)          # 1920
scene  = scene_raw.resize((W, new_h), Image.LANCZOS)
canvas = scene.copy().convert("RGBA")

# ── gradiente escuro no topo (y=0 → y=790) ─────────────────────
overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ovd     = ImageDraw.Draw(overlay)
grad_h  = 790
for y in range(grad_h):
    # forte no topo, suave no fim
    t     = y / grad_h
    alpha = int(230 * (1 - t ** 0.5))
    ovd.line([(0, y), (W, y)], fill=(10, 15, 46, alpha))
canvas = Image.alpha_composite(canvas, overlay)


# ── helper: ficha de papel rotacionada ─────────────────────────
def draw_card(base_img, text, cx, cy, font, angle_deg=0,
              card_w=240, card_h=130):
    """Desenha uma ficha branca com o ano, rotacionada, e cola em base_img."""
    card = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    cd   = ImageDraw.Draw(card)
    # fundo branco com borda
    cd.rounded_rectangle([0, 0, card_w - 1, card_h - 1],
                          radius=10, fill=(252, 248, 230),
                          outline=(40, 40, 40), width=5)
    # texto centrado
    cd.text((card_w // 2, card_h // 2), text, font=font,
            fill=(20, 20, 20), anchor="mm")
    # rotaciona
    card_rot = card.rotate(angle_deg, expand=True, resample=Image.BICUBIC)
    rw, rh   = card_rot.size
    # cola centrado em (cx, cy)
    px = cx - rw // 2
    py = cy - rh // 2
    base_img.paste(card_rot, (px, py), card_rot)


f_card = ImageFont.truetype(FONT_BLACK, 110)

# Fichas posicionadas na região de voo dos cards em branco (~nível do peito/braços)
draw_card(canvas, "2015", cx=165,  cy=1000, font=f_card, angle_deg=-14,
          card_w=285, card_h=150)
draw_card(canvas, "2017", cx=530,  cy=1040, font=f_card, angle_deg=6,
          card_w=285, card_h=150)
draw_card(canvas, "2023", cx=910,  cy=995,  font=f_card, angle_deg=15,
          card_w=285, card_h=150)


# ── texto do título ─────────────────────────────────────────────
draw = ImageDraw.Draw(canvas)

def stroke_text(d, text, x, y, font, fill, stroke_color, stroke_w, anchor="mm"):
    for dx in range(-stroke_w, stroke_w + 1):
        for dy in range(-stroke_w, stroke_w + 1):
            if dx != 0 or dy != 0:
                d.text((x + dx, y + dy), text, font=font,
                       fill=stroke_color, anchor=anchor)
    d.text((x, y), text, font=font, fill=fill, anchor=anchor)

size_arquivo = 148
size_morto   = 190
size_parte   = 72
stroke_lg    = 12
stroke_sm    = 7

f_arquivo = ImageFont.truetype(FONT_BLACK, size_arquivo)
f_morto   = ImageFont.truetype(FONT_BLACK, size_morto)
f_parte   = ImageFont.truetype(FONT_BOLD,  size_parte)

cx_text  = W // 2
y_arquivo = 300 + size_arquivo // 2 + 10         # ≈ 384
y_morto   = y_arquivo + size_arquivo // 2 + size_morto // 2 + 10  # ≈ 573
y_parte   = y_morto   + size_morto   // 2 + size_parte  // 2 + 12 # ≈ 712

stroke_text(draw, "O ARQUIVO", cx_text, y_arquivo, f_arquivo,
            fill=(255, 255, 255), stroke_color=(0, 0, 0), stroke_w=stroke_lg)

stroke_text(draw, "MORTO", cx_text, y_morto, f_morto,
            fill=(255, 215, 0), stroke_color=(0, 0, 0), stroke_w=stroke_lg)

stroke_text(draw, "PARTE 2", cx_text, y_parte, f_parte,
            fill=(255, 255, 255), stroke_color=(0, 0, 0), stroke_w=stroke_sm)

canvas = canvas.convert("RGB")
canvas.save(DST, quality=96)
print(f"Salvo: {DST}  ({W}x{H})")
print(f"Texto: 'O ARQUIVO' y={y_arquivo}, 'MORTO' y={y_morto}, 'PARTE 2' y={y_parte}")
print("Fichas: 2015 x=180 y=890 | 2017 x=540 y=810 | 2023 x=890 y=890")
