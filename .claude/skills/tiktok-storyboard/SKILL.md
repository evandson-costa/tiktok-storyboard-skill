---
name: tiktok-storyboard
description: Mapeia um vídeo de IA do TikTok para ser modelado. Use sempre que o usuário colar um link do TikTok (tiktok.com, vm.tiktok.com, vt.tiktok.com) ou um arquivo de vídeo e pedir storyboard, imagens âncora, cenas, decupagem, transcrição, "mapear", "modelar" ou "engenharia reversa" do vídeo. Baixa o vídeo, detecta cada corte (cada cena = uma imagem âncora animada via image-to-video), extrai as imagens âncora, transcreve a fala com timestamps e entrega storyboard + contexto completo + prompts para recriar cada cena.
---

# TikTok → Storyboard de imagens âncora

Existem dois tipos principais de vídeo de IA no TikTok:

- **TIPO A — MULTI-ÂNCORA**: vários cortes; cada cena é uma imagem animada (image-to-video). A edição é por corte.
- **TIPO B — GERAÇÃO ÚNICA** (`geracao_unica`): um plano contínuo de 5–15 s gerado de uma vez (Sora, Veo, Kling…). A "edição" é movimento de câmera (POV, tremida, zoom, pan), não corte. Muitas vezes simula câmera de fã.

Outros subtipos possíveis:
- `multi_shot_gerado`: uma geração longa com múltiplas ações, sem corte duro.
- `first_last_frame`: image-to-video com first+last frame diferentes (fim estável e distinto da âncora).
- `real_mais_ia`: clipe real com personagem/elemento inserido por IA.

Responda sempre em português do Brasil.

---

## 1. Preparar o ambiente (só se faltar algo)

```bash
python3 -c "import cv2, faster_whisper, PIL, numpy" 2>/dev/null || pip install -q yt-dlp faster-whisper opencv-python-headless pillow numpy
which ffmpeg yt-dlp
```

Se faltar ffmpeg: `apt-get install -y ffmpeg` (Linux) ou `brew install ffmpeg` (macOS).
Mantenha o yt-dlp atualizado (`pip install -U yt-dlp`): o TikTok muda com frequência.

---

## 2. Rodar a análise

`SKILL_DIR` é a pasta onde este SKILL.md está.

```bash
python3 "$SKILL_DIR/scripts/analyze.py" "<LINK_DO_TIKTOK>" --out ./tiktok_storyboards
```

Opções úteis:
- `--threshold 0.35` — sensibilidade do corte (menor = mais cortes; use 0.25 se faltar corte, 0.45 se sobrar)
- `--min-shot 0.4` — duração mínima de uma cena em segundos
- `--model small` — modelo Whisper (`medium` ou `large-v3` = mais precisão, mais lento)
- `--lang pt` — força o idioma (padrão: detecção automática)

Saída em `./tiktok_storyboards/<id_do_video>/`:
`video.mp4`, `analysis.json`, `storyboard.jpg`, `frames/cena_NN_{anchor,mid,end}.jpg`,
`frames/cena_NN_tT_T.jpg` (keyframes a cada ~1.5s), `frames/grade_NN.jpg` (grades de verificação),
`transcricao.txt`, `transcricao_timestamps.txt`, `transcricao.srt`.

**Após a análise, salve `metricas.json`** com os metadados do yt-dlp (views, likes, comentários, compartilhamentos, data, duração):

```bash
yt-dlp --flat-playlist -J "<LINK_DO_TIKTOK>" 2>/dev/null | python3 -c "
import json,sys
d=json.load(sys.stdin)
print(json.dumps({'id':d.get('id'),'title':d.get('title'),'view_count':d.get('view_count'),
  'like_count':d.get('like_count'),'comment_count':d.get('comment_count'),
  'repost_count':d.get('repost_count'),'duration':d.get('duration'),
  'upload_date':d.get('upload_date'),'description':d.get('description','')},indent=2))
" > ./tiktok_storyboards/<id_do_video>/metricas.json
```

Se o download falhar: atualize o yt-dlp e tente de novo; se o link for curto (vm./vt.), ele é
resolvido automaticamente. Se a rede bloquear o TikTok, peça ao usuário o arquivo .mp4 e passe o
caminho local no lugar do link.

Se a transcrição falhar por não conseguir baixar o modelo Whisper, diga isso claramente e, se o
vídeo tiver legenda na tela, transcreva a partir dos frames (marcando que veio da legenda).
Nunca invente a fala.

---

## 3. Validar os cortes com os próprios olhos (obrigatório)

O detector é automático; confirme antes de entregar:

1. Abra **TODAS as grades de verificação** `frames/grade_NN.jpg` (Read cada uma). Elas mostram 1
   frame a cada 0.25s (ou 0.5s para vídeos >20s), com timestamp gravado em cada frame.
2. Abra `storyboard.jpg` para ver todas as âncoras lado a lado.
3. Abra cada `frames/cena_NN_anchor.jpg` e o respectivo `cena_NN_end.jpg`.
4. **Critérios obrigatórios ao analisar as grades:**
   - **Zoom/pan/tremida contínua NÃO conta como corte** — se o conteúdo permanece o mesmo (mesmo
     sujeito, mesmo cenário) mas se move, é a mesma âncora.
   - **Flash branco/preto no meio NÃO conta como corte** — verifique se o conteúdo antes e depois
     do flash é similar. Se sim, é o mesmo shot.
   - Corte real = mudança abrupta de sujeito, cenário ou composição (antes e depois claramente
     diferentes), não só movimento ou brilho.
5. **Corte falso:** se a âncora da cena N é a mesma imagem-base do fim da cena N-1 (mesmo
   personagem, mesmo cenário, mesmo enquadramento, só que em movimento), é a mesma âncora →
   coloque N em `remove_cenas` no notes.json.
6. **Corte perdido:** se `mid` ou `end` de uma cena mostra uma imagem claramente diferente da
   âncora (outro cenário/enquadramento, não só movimento), rode de novo com `--threshold` menor.
7. Atenção: algumas cenas são feitas com *first+last frame* (duas imagens). Se o `end` for uma
   composição nova e estável, mencione isso na cena ("provável last frame diferente").

---

## 4. Classificar o tipo do vídeo (obrigatório após validação)

Após analisar as grades e os frames, classifique o vídeo como um dos tipos abaixo e justifique
com timestamps e evidências:

| Tipo | Critério |
|------|----------|
| `multi_ancora` | Vários cortes duros; cada cena tem sujeito/cenário distinto |
| `geracao_unica` | 1 plano contínuo ≤20s; movimento de câmera, sem corte duro |
| `multi_shot_gerado` | 1 geração longa; múltiplas ações sem corte duro |
| `first_last_frame` | I2V com first+last frame; fim estável e diferente da âncora |
| `real_mais_ia` | Clipe real com personagem/elemento inserido por IA |

Registre o tipo em `notes.json` → campo `"tipo_video"` e a justificativa em `"tipo_justificativa"`.

---

## 5. Escrever o mapeamento (`notes.json`)

Olhe cada âncora e escreva `<pasta>/notes.json`:

```json
{
  "tipo_video": "multi_ancora",
  "tipo_justificativa": "5 cortes duros detectados nas grades a 00.25s, 03.00s, 06.50s, 09.00s, 12.75s",
  "contexto": {
    "resumo": "do que o vídeo trata, em 2-3 frases",
    "nicho": "nicho / tema / público",
    "gancho": "o que acontece nos primeiros 1-3s e por que prende",
    "estrutura": "arco narrativo cena a cena (ex.: gancho → problema → virada → payoff → CTA)",
    "estilo_visual": "estética, paleta, iluminação, lente, realismo vs. ilustração, provável ferramenta",
    "personagens": "personagens recorrentes e como a consistência é mantida",
    "audio": "narração (voz humana/TTS, tom, ritmo), música, efeitos",
    "ritmo": "nº de cenas, duração média, tipo de transição, legendas",
    "cta": "chamada para ação, se houver",
    "por_que_funciona": "gatilhos de retenção e engajamento",
    "como_modelar": "receita objetiva para replicar o formato com outro tema"
  },
  "remove_cenas": [],
  "beats": [
    {
      "inicio": "0.0",
      "fim": "2.5",
      "acao": "personagem aparece e olha para câmera",
      "camera": "zoom_in lento",
      "audio": "música começa, sem fala"
    }
  ],
  "ficha_personagem": {
    "nome": "nome ou apelido do personagem",
    "descricao_base": "aparência, roupa, expressão habitual, contexto",
    "descricao_prompt_en": "woman, early 30s, long dark hair, wearing a red hoodie..."
  },
  "como_modelar": {
    "formula": [
      "Passo 1: gere a imagem âncora com o sujeito olhando para a câmera",
      "Passo 2: aplique I2V com push-in lento",
      "Passo 3: corte seco para nova cena"
    ],
    "variacoes": [
      "Trocar o ambiente para escritório",
      "Mudar o tom do áudio para mais energético",
      "Adicionar legenda cinética no gancho"
    ]
  },
  "cenas": {
    "1": {
      "titulo": "nome curto da cena",
      "funcao": "gancho | contexto | desenvolvimento | virada | payoff | CTA",
      "imagem": "descrição detalhada da imagem âncora: sujeito, ação, cenário, composição, ângulo, lente, luz, cores, estilo",
      "animacao": "o que a IA animou: movimento de câmera (push-in, pan, orbit...), ação do sujeito, elementos que se movem",
      "texto_na_tela": "texto/legenda visível, exatamente como aparece (ou vazio)",
      "prompt_imagem_longo": "Detailed English prompt: subject (appearance, clothing, expression, body language), action/pose, setting (environment, props, background), composition/framing (rule of thirds, centered, etc.), camera angle/lens (eye-level, low-angle, 85mm portrait, etc.), lighting (golden hour, soft box, rim light, etc.), color palette (warm tones, desaturated, etc.), style/realism (photorealistic, cinematic, 8K, etc.), texture/grain, aspect ratio 9:16",
      "prompt_imagem_curto": "Short English prompt under 100 words for quick generation",
      "prompt_video": "English image-to-video prompt to animate this anchor frame",
      "prompt_video_completo": "Full I2V prompt for tipo B: camera movement, sequence of actions, pacing, duration, suggested audio, what must NOT change"
    }
  }
}
```

**Para TIPO B (`geracao_unica`)**: preencha `beats` com os momentos de ação do vídeo (use
`motion_peaks` e `camera_movement` do `analysis.json` como referência). Em vez de tabela de cenas,
apresente os beats na entrega final.

As chaves de `cenas` usam o número original da cena (o do nome do arquivo).

---

## 6. Gerar e entregar

```bash
python3 "$SKILL_DIR/scripts/build_report.py" ./tiktok_storyboards/<id_do_video>
```

Gera `storyboard.html` (autocontido, imagens embutidas em base64, abre em qualquer navegador),
`storyboard.md` e mantém `storyboard.jpg`.

Na resposta ao usuário:
1. **Quantas imagens âncora** o vídeo tem (número em destaque), a duração média por cena e o **tipo classificado**.
2. Envie `storyboard.jpg` e `storyboard.html` (SendUserFile, se disponível; senão informe os caminhos).
3. **Para TIPO A (multi-âncora):** tabela: cena · tempo · função · fala.
   **Para TIPO B (geração única):** lista de beats: momento · ação · câmera · áudio.
4. **Transcrição exata** completa, com timestamps, copiada de `transcricao_timestamps.txt` sem
   corrigir nem resumir. Palavras que o Whisper claramente errou podem ser sinalizadas com
   `[?]`, mas não reescritas.
5. O contexto (resumo, gancho, estrutura, estilo, áudio, como modelar).

Após entregar a resposta acima, **passe para a seção §1 da skill `video-ze`** (Ideias) sem esperar mensagem do usuário.

---

## 8. LEGADO — enquanto `pipeline.py` não existir

Quando o `pipeline.py` não existir no projeto, use o fluxo abaixo para produzir o vídeo Remotion após a aprovação do roteiro. Assim que o `pipeline.py` existir, essas etapas são substituídas pelas seções §3-§5 da skill `video-ze`.

### 8.0 Verificar/iniciar ComfyUI (apenas se faltar imagem de fundo)

```bash
python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8188').read()" 2>&1
```

Se falhar e faltar fundo, inicie com:
```powershell
Start-Process "cmd.exe" -ArgumentList "/c \"C:\Users\evand\Documents\TikTok-Storyboards\tiktok-animator\tools\start_comfyui.bat\"" -WindowStyle Normal
```
Aguarde ~30s. Se já existir `public/images/<cena>_bg.png` para todas as cenas, pule.

### 8.1 Preparar roteiro.json

```json
{
  "titulo": "NomeSemEspacos",
  "audio_file": "nomedoaudio.mp3",
  "fps": 60,
  "cenas": [
    {
      "tipo": "Quarto",
      "funcao": "gancho",
      "duracao_s": 4.0,
      "ze_animation": "idle",
      "fala": "Frase desta cena..."
    }
  ]
}
```

### 8.2 Gerar narração (ElevenLabs)

```bash
cd C:\Users\evand\Documents\TikTok-Storyboards\tiktok-animator
python gerar_narracao.py --text "<fala completa>" --out "<titulo_minusculo>" --voice mateus
```

Se falhar, tente `--voice giovanni`. Se ainda falhar, avise o usuário e informe o custo estimado antes de qualquer nova tentativa paga.

### 8.3 Gerar composição Remotion

```bash
python3 "$SKILL_DIR/scripts/criar_video_remotion.py" <caminho_roteiro.json> --project C:\Users\evand\Documents\TikTok-Storyboards\tiktok-animator
```

### 8.4 Validação obrigatória (BLOQUEANTE)

```powershell
cd C:\Users\evand\Documents\TikTok-Storyboards\tiktok-animator
python -X utf8 validate_video.py <Titulo>
python -X utf8 validate_video.py <Titulo> --mp4 "C:\Users\evand\Documents\TikTok-Storyboards\videos_prontos\<titulo_minusculo>.mp4"
```

### 8.5 Preview e render

```powershell
cd C:\Users\evand\Documents\TikTok-Storyboards\tiktok-animator
npx remotion render <Titulo> "C:\Users\evand\Documents\TikTok-Storyboards\videos_prontos\<titulo_minusculo>.mp4" --gl=angle --concurrency=4
```
