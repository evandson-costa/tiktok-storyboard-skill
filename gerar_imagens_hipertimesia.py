import requests
import urllib.parse
import os
import time
import sys

sys.stdout.reconfigure(encoding="utf-8")

OUTPUT_DIR = "tiktok_storyboards/hipertimesia_draft/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)

SEED_BETO = 7777   # mesmo seed para todas as cenas com o Beto → mais consistência
SEED_SCI  = 2024   # cenas científicas/abstratas

BETO = (
    "3D flat shading render, cel-shaded cartoon character, round orange head, "
    "simple black dot eyes, straight short black eyebrows, dark navy cap, "
    "red short sleeve t-shirt, young adult male, smooth clean surfaces, "
    "no texture detail, vibrant flat colors, blender EEVEE style"
)

SCI = (
    "3D scientific visualization, flat shading, dark deep blue background, "
    "vibrant accent colors, clean educational infographic style, blender render"
)

SUFFIX = "9:16 vertical aspect ratio, high quality, clean composition, sharp"

scenes = [
    # --- GANCHO ---
    {
        "id": 1,
        "seed": SEED_BETO,
        "nome": "beto_dormindo_memorias",
        "prompt": (
            f"{BETO}, sleeping in bed top-down perspective view, eyes closed, "
            "white pillow, blue bed cover, cozy warm bedroom, photos hanging on string "
            "from ceiling, golden warm lighting, transparent holographic memory "
            "bubbles floating around him glowing softly, dreamlike atmosphere, {SUFFIX}"
        ).format(SUFFIX=SUFFIX),
    },

    # --- DEMO 1: Prova ---
    {
        "id": 2,
        "seed": SEED_BETO,
        "nome": "beto_videogame",
        "prompt": (
            f"{BETO}, sitting relaxed on bedroom couch or bed playing video game "
            "with controller, casual happy expression, cozy colorful bedroom background, "
            "warm indoor lighting, {SUFFIX}"
        ).format(SUFFIX=SUFFIX),
    },
    {
        "id": 3,
        "seed": SEED_BETO,
        "nome": "beto_sala_prova",
        "prompt": (
            f"{BETO}, sitting at a school desk holding blank white test paper with "
            "both hands, neutral calm expression, bright classroom background with other "
            "empty desks visible, natural window lighting, medium shot, {SUFFIX}"
        ).format(SUFFIX=SUFFIX),
    },
    {
        "id": 4,
        "seed": SEED_BETO,
        "nome": "beto_olhos_fechando",
        "prompt": (
            f"{BETO}, extreme closeup portrait of face only, eyes slowly closing, "
            "calm serene concentration expression, classroom background softly blurred, "
            "warm soft lighting, {SUFFIX}"
        ).format(SUFFIX=SUFFIX),
    },
    {
        "id": 5,
        "seed": SEED_SCI,
        "nome": "flashback_professor",
        "prompt": (
            "3D flat shading render, cel-shaded cartoon flashback memory scene, "
            "classroom from student perspective, stylized teacher cartoon character "
            "writing on blackboard at the front, blue-tinted cool color grade, "
            "year 2017 timestamp label overlay in corner, educational atmosphere, "
            f"{SUFFIX}"
        ),
    },
    {
        "id": 6,
        "seed": SEED_BETO,
        "nome": "maos_escrevendo",
        "prompt": (
            "3D flat shading render, cel-shaded cartoon closeup of orange cartoon hands "
            "writing rapidly on white paper at desk, motion blur on hand movement, "
            "pencil or pen visible, paper close up, classroom desk surface, "
            f"focused tight composition, {SUFFIX}"
        ),
    },
    {
        "id": 7,
        "seed": SEED_SCI,
        "nome": "nota_dez",
        "prompt": (
            "3D flat shading render, extreme closeup of white test paper with large "
            "bold red number 10 written at top, clean minimal composition, "
            "bright clean lighting, paper texture minimal flat, "
            f"centered composition zoom in, {SUFFIX}"
        ),
    },

    # --- CIÊNCIA: Hiperthymesia ---
    {
        "id": 8,
        "seed": SEED_SCI,
        "nome": "infografico_100_pessoas",
        "prompt": (
            f"{SCI}, infographic showing grid of 100 small human figure silhouette icons "
            "arranged neatly, only 1 of them glowing bright orange while 99 are gray, "
            "text HIPERTHYMESIA in bold white at top, clean minimal design, "
            f"{SUFFIX}"
        ),
    },
    {
        "id": 9,
        "seed": SEED_BETO,
        "nome": "beto_foto_memorias",
        "prompt": (
            f"{BETO}, standing in bedroom holding an old photograph with both hands, "
            "transparent holographic memory scenes floating and emerging from the photo "
            "with glowing timestamp date labels, warm cozy room, wonder expression "
            f"looking at photo, {SUFFIX}"
        ),
    },
    {
        "id": 10,
        "seed": SEED_SCI,
        "nome": "hipocampo_animacao",
        "prompt": (
            f"{SCI}, cross-section 3D render of human brain, hippocampus glowing bright "
            "orange highlighted inside, amygdala glowing red on the side, blue electric "
            "neural pulse traveling along pathways, anatomically stylized but simplified, "
            f"educational cutaway view, {SUFFIX}"
        ),
    },
    {
        "id": 11,
        "seed": SEED_SCI,
        "nome": "arquivos_deletados",
        "prompt": (
            "3D flat shading render, abstract visualization of translucent memory file "
            "icons floating in clean white space, some files being dragged and dropped "
            "into a trash bin icon, blue and gray color palette, clean minimal interface "
            f"design metaphor, {SUFFIX}"
        ),
    },
    {
        "id": 12,
        "seed": SEED_SCI,
        "nome": "pasta_beto_cheia",
        "prompt": (
            "3D flat shading render, same abstract memory folder visualization "
            "completely overflowing, golden orange glowing file icons spilling out in "
            "all directions from an overloaded folder icon, overwhelmingly full, "
            f"wide angle showing scale, vibrant warm glow, {SUFFIX}"
        ),
    },

    # --- DEMO 2: Negociação ---
    {
        "id": 13,
        "seed": SEED_BETO,
        "nome": "beto_reuniao",
        "prompt": (
            f"{BETO}, sitting at a business meeting table, confident neutral expression, "
            "modern office meeting room background, other side of table implied, "
            f"medium frontal shot, professional lighting, {SUFFIX}"
        ),
    },
    {
        "id": 14,
        "seed": 3333,
        "nome": "adversario_reuniao",
        "prompt": (
            "3D flat shading render cel-shaded cartoon character, different adult male "
            "character, arms crossed, dismissive skeptical expression, business meeting "
            "room background, medium shot facing camera, flat shading blender style, "
            f"{SUFFIX}"
        ),
    },
    {
        "id": 15,
        "seed": SEED_BETO,
        "nome": "beto_olhos_reuniao",
        "prompt": (
            f"{BETO}, extreme closeup portrait face only, eyes closing in brief "
            "concentration, meeting room blurred background, brief calm focused "
            f"expression, {SUFFIX}"
        ),
    },
    {
        "id": 16,
        "seed": SEED_SCI,
        "nome": "flashback_reuniao",
        "prompt": (
            "3D flat shading render cel-shaded cartoon flashback scene, same meeting "
            "room with slightly cooler blue color grade memory effect, date timestamp "
            "3 DE SETEMBRO 19H42 overlaid in white text in corner, same adversary "
            "character speaking mid-sentence, frozen moment memory visual, "
            f"{SUFFIX}"
        ),
    },
    {
        "id": 17,
        "seed": 3333,
        "nome": "adversario_calado",
        "prompt": (
            "3D flat shading render cel-shaded cartoon character, same adult male "
            "character from meeting, now silent with mouth closed, slightly wide "
            "uncomfortable eyes, meeting table background, medium close shot, "
            f"uncomfortable silence expression, {SUFFIX}"
        ),
    },

    # --- DEMO 3: Cidade ---
    {
        "id": 18,
        "seed": SEED_BETO,
        "nome": "beto_cidade",
        "prompt": (
            f"{BETO}, standing on unfamiliar city street looking around taking in "
            "surroundings, curious observant expression, Brazilian suburban street "
            "architecture background, afternoon golden light, slightly wide shot "
            f"showing environment, {SUFFIX}"
        ),
    },
    {
        "id": 19,
        "seed": SEED_SCI,
        "nome": "flashback_foto_rua",
        "prompt": (
            "3D flat shading render, closeup of a smartphone screen showing a street "
            "photograph, bright white flash memory effect around screen edges, same "
            "street visible in photo, hand holding phone partially visible, "
            f"quick flash visual effect, {SUFFIX}"
        ),
    },
    {
        "id": 20,
        "seed": SEED_BETO,
        "nome": "beto_chegando_destino",
        "prompt": (
            f"{BETO}, arriving confidently at a door or building entrance, calm "
            "satisfied expression looking at address, suburban street background, "
            f"tilt down angle revealing the door, {SUFFIX}"
        ),
    },

    # --- FALHA CÔMICA ---
    {
        "id": 21,
        "seed": SEED_BETO,
        "nome": "beto_cama_memorias_noite",
        "prompt": (
            f"{BETO}, lying in bed at night unable to sleep, eyes open wide, "
            "disturbed anxious expression, holographic memory scenes starting to "
            "appear floating above in dark bedroom, blue night ambient light, "
            f"unsettling atmosphere, {SUFFIX}"
        ),
    },
    {
        "id": 22,
        "seed": SEED_SCI,
        "nome": "flashback_vergonha",
        "prompt": (
            "3D flat shading render cel-shaded cartoon flashback, embarrassing scene "
            "in slow motion effect, cartoon character tripping and falling on floor, "
            "crowd of simplified stylized cartoon characters watching in background, "
            "blue-tinted memory color grade, slow motion visual overlay effect, "
            f"replay badge visible, {SUFFIX}"
        ),
    },
    {
        "id": 23,
        "seed": SEED_SCI,
        "nome": "flashback_briga",
        "prompt": (
            "3D flat shading render cel-shaded cartoon flashback memory, two cartoon "
            "characters arguing face to face, angry red text words and speech bubble "
            "fragments floating around them, red color-tinted memory visual, "
            f"emotional confrontation scene, {SUFFIX}"
        ),
    },
    {
        "id": 24,
        "seed": SEED_BETO,
        "nome": "beto_sofrendo_memorias",
        "prompt": (
            f"{BETO}, sitting on bed with both hands covering face head down, "
            "overwhelmed distressed expression, dozens of holographic memory bubbles "
            "orbiting around him uncontrollably in dark bedroom, zoom out showing "
            f"scale of memory chaos, {SUFFIX}"
        ),
    },
    {
        "id": 25,
        "seed": SEED_BETO,
        "nome": "beto_tentando_fechar",
        "prompt": (
            f"{BETO}, standing with both arms raised trying to wave away floating "
            "memory bubbles around him, frustrated comic expression, none of the "
            "bubbles disappearing, more appearing instead, dark room, "
            f"comic exasperation pose, {SUFFIX}"
        ),
    },

    # --- CTA ---
    {
        "id": 26,
        "seed": SEED_BETO,
        "nome": "beto_janela_cta",
        "prompt": (
            "3D flat shading render cel-shaded cartoon character, same round orange "
            "head, now wearing orange hoodie, standing at window in warm dark room "
            "at night, soft amber warm light coming through window, contemplative "
            "side profile view looking outward, peaceful pensive atmosphere, "
            f"cozy intimate mood, {SUFFIX}"
        ),
    },
    {
        "id": 27,
        "seed": SEED_BETO,
        "nome": "beto_olhando_camera",
        "prompt": (
            f"{BETO}, medium close portrait shot looking directly at camera, "
            "slight knowing smile, warm cozy room background, clean centered "
            f"composition, friendly approachable expression, {SUFFIX}"
        ),
    },
]

def gerar_imagem(scene, tentativa=1):
    fname = f"{OUTPUT_DIR}/cena_{scene['id']:02d}_{scene['nome']}.jpg"
    # pula se ja existe
    if os.path.exists(fname) and os.path.getsize(fname) > 5000:
        print(f"  SKIP Cena {scene['id']:02d} -> ja existe")
        return True

    prompt = scene["prompt"]
    prompt_enc = urllib.parse.quote(prompt)
    url = (
        f"https://image.pollinations.ai/prompt/{prompt_enc}"
        f"?width=576&height=1024&seed={scene['seed']}&model=flux"
        "&enhance=false&nologo=true&nofeed=true"
    )
    try:
        r = requests.get(url, timeout=90)
        if r.status_code == 200 and len(r.content) > 5000:
            with open(fname, "wb") as f:
                f.write(r.content)
            print(f"  OK Cena {scene['id']:02d} -> {fname}")
            return True
        elif r.status_code == 402 and tentativa < 3:
            # rate limit — espera mais e tenta de novo
            print(f"  WAIT Cena {scene['id']:02d} - rate limit, aguardando 50s...")
            time.sleep(50)
            return gerar_imagem(scene, tentativa + 1)
        else:
            print(f"  ERRO Cena {scene['id']:02d} - status {r.status_code}")
            return False
    except Exception as e:
        print(f"  ERRO Cena {scene['id']:02d} - {e}")
        return False

print(f"Gerando {len(scenes)} imagens ancora em {OUTPUT_DIR}/\n")
erros = []
for scene in scenes:
    ok = gerar_imagem(scene)
    if not ok:
        erros.append(scene["id"])
    time.sleep(46)   # rate-limit free: 1 imagem/45s por IP

print(f"\n{'='*50}")
print(f"Concluído: {len(scenes)-len(erros)}/{len(scenes)} imagens geradas")
if erros:
    print(f"Falhas nas cenas: {erros}")
