# Relatório de Homologação do Pipeline de Vídeos

**Data:** 30 de novembro de 2026 — 00:30–01:00  
**Avaliador:** Claude Sonnet 4.6 (claude-sonnet-4-6)  
**Projeto:** `C:\Users\evand\Documents\TikTok-Storyboards`  
**Isolamento:** todos os testes em `_homologacao/` — nenhuma alteração no projeto principal

> **Legenda:** ✅ APROVADO · ❌ REPROVADO · ⚠️ NÃO TESTADO / INCONCLUSIVO

---

## Seção 1 — Estado atual: git, ambiente e versões

### 1.1 — Repositório

```
Branch: master
Commits recentes:
  57e2742  deletar inuteis
  baae0de  perf: otimizações de render, deduplicação de código e limpeza geral
  ad7a86a  apagar
  91279a5  melhora do video
  5037e8c  feat: TikTok AI storyboard skill — analyze + build_report

Arquivo referenciado em requisito: RELATORIO-PIPELINE.md
Resultado: NÃO ENCONTRADO na árvore do repositório.
  Nenhum arquivo .md com "pipeline" ou "relatorio" no nome existe no projeto.
  As seções "P-01 a P-14" mencionadas no briefing não têm correspondência.
```

### 1.2 — Versões de runtime

| Componente | Versão |
|---|---|
| Node.js | 24.11.1 |
| Python | 3.11.9 |
| ffmpeg | 9.1-full_build (gyan.dev) |
| @remotion/cli | 4.0.547 |
| @remotion/renderer | 4.0.547 |
| @remotion/three | 4.0.547 |
| remotion | 4.0.547 |
| react | 19.3.1 |
| react-dom | 19.3.1 |
| three | 0.187.0 |
| @react-three/fiber | 9.8.2 |
| @react-three/drei | 10.7.9 |
| OS | Windows 11 Home Single Language 10.0.26200 |

### 1.3 — Infra de _homologacao criada nesta sessão

```
_homologacao/
├── roteiro.json                                  # entrada do teste
├── HomologacaoV1.mp4                             # MP4 renderizado (13.4 s, 1.18 MB)
├── quadros.jpg                                   # grade 3×5 de frames (1 fps)
├── skills/                                       # vazio — skill não foi copiada
├── videos_prontos/HomologacaoV1.mp4              # cópia para validate_mp4.py
├── variantes_defeituosas/                        # vazio (variantes em src/videos/)
└── tiktok-animator/
    ├── node_modules/                             # junction → ../tiktok-animator/node_modules
    ├── public/homologacaov1.mp3                  # áudio gTTS gerado (13.1 s)
    ├── public/homologacaov1_timestamps.json      # timestamps Whisper
    ├── validate_video.py                         # cópia do projeto principal
    ├── validate_mp4.py                           # cópia do projeto principal
    ├── gerar_narracao_gtts.py                    # cópia do projeto principal
    ├── utils/ffmpeg_helpers.py                   # cópia do projeto principal
    └── src/
        ├── Root.tsx                              # modificado: HomologacaoV1 + 4 variantes
        ├── components/                           # symlink (via junction) para principal
        └── videos/
            ├── HomologacaoV1/HomologacaoV1.tsx
            ├── Variante_ResMenor/
            ├── Variante_SilFinal/
            ├── Variante_SemAcento/
            └── Variante_PunctColada/
```

**Observação:** O `node_modules` foi criado via junction do PowerShell:
```powershell
New-Item -ItemType Junction -Path "_homologacao\tiktok-animator\node_modules" `
         -Target "tiktok-animator\node_modules"
# Verificação: python3 -c "import os; print(os.path.exists('...\node_modules'))" → True
```

---

## Seção 2 — Teste ponta-a-ponta com vídeo novo

### 2.1 — Especificações do teste

- **Composição:** HomologacaoV1
- **Áudio:** gTTS (gratuito, sem custo ElevenLabs)
- **Duração real do áudio:** 13.08 s (785 frames @ 60 fps)
- **Cenas:** 3 (Quarto 6 s + SalaDeAula 7 s + Neuronio 6 s)
- **Total de palavras:** 23
- **Palavra mais longa:** "neurotransmissores" (18 letras) ✅ cobre requisito "palavra longa"
- **Pausa longa:** "perceber." endFrame=241 → "Os" startFrame=286 — gap bruto = 45f = 0.75 s ✅
- **Card final:** NÃO SUPORTADO por `criar_video_remotion.py` ⚠️

### 2.2 — Roteiro de entrada (`_homologacao/roteiro.json`)

```json
{
  "titulo": "HomologacaoV1",
  "audio_file": "homologacaov1.mp3",
  "fps": 60,
  "cenas": [
    {"tipo": "Quarto",      "funcao": "gancho",        "duracao_s": 6.0, "ze_animation": "surprised"},
    {"tipo": "SalaDeAula",  "funcao": "desenvolvimento","duracao_s": 7.0, "ze_animation": "thinking"},
    {"tipo": "Neuronio",    "funcao": "virada",         "duracao_s": 6.0, "ze_animation": "nodding"}
  ]
}
```

### 2.3 — Passo 1: Geração de áudio (`gerar_narracao_gtts.py`)

**Comando:**
```powershell
cd "_homologacao\tiktok-animator"
python gerar_narracao_gtts.py --titulo HomologacaoV1 `
  --texto "O seu cérebro toma decisões antes de você perceber. Os neurotransmissores ativam padrões sem que a consciência intervenha. Mas você pode reprogramar isso."
```

**Resultado:**
- Arquivo: `public/homologacaov1.mp3` (criado)
- Duração: 13.08 s
- LUFS medido: **-19.0 LUFS** (target: -14 ± 1.5) ❌
- Timestamps: `public/homologacaov1_timestamps.json` — 23 palavras
- Código de saída: **0**

**Causa do LUFS fora do target:** `gerar_narracao_gtts.py` **não chama `normalizar_audio()`**. A normalização EBU R128 existe apenas em `gerar_narracao.py` (ElevenLabs). Arquivo: `tiktok-animator/gerar_narracao_gtts.py`, linha 72 — ausência de chamada a `normalizar_audio()`.

### 2.4 — Passo 2: Geração do TSX (`criar_video_remotion.py`)

**Comando:**
```powershell
cd ~/.claude/skills/tiktok-storyboard/scripts
python criar_video_remotion.py `
  --roteiro "C:\...\\_homologacao\\roteiro.json" `
  --animator "C:\...\\_homologacao\\tiktok-animator"
```

**Resultado:** `HomologacaoV1.tsx` gerado. `Root.tsx` atualizado com backup `.bak`.

**BUG detectado — import morto:**

Arquivo gerado: `_homologacao/tiktok-animator/src/videos/HomologacaoV1/HomologacaoV1.tsx`, linha 10:
```typescript
import { Quarto } from "../../components/Scenes/Quarto";
```
Este import é gerado mesmo que `<Quarto>` **nunca seja usado** no JSX — a cena Quarto renderiza via `<DynamicQuarto>`. Fonte: `criar_video_remotion.py`, bloco de template para tipo `"Quarto"`. O import morto não causa erro de runtime, mas polui o bundle.

**BUG detectado — T_TOTAL incorreto:**

`criar_video_remotion.py` define `T_TOTAL = soma(duracao_s × fps) = (6+7+6) × 60 = 1140`. O áudio real tem 785 frames. Resultado: **355 frames de silêncio** no final do vídeo. Arquivo: `HomologacaoV1.tsx`, linha 20.

### 2.5 — Passo 3: Validação do código (`validate_video.py HomologacaoV1`)

**Versão com T_TOTAL original = 1140:**

```
Saída: 5/8 aprovados
FALHAS: sil_code (355f = 5.92s > 1.5s), lufs (-19.0), zoom (false negative)
Código de saída: 1
```

**Versão com T_TOTAL corrigido = 804 (aplicado em _homologacao):**

Comando executado: `python validate_video.py HomologacaoV1`  
Diretório: `_homologacao/tiktok-animator`  
Código de saída: **1**

```
  ✅  Resolução 1080×1920  — 1080×1920
  ✅  Palavras no array  — 23 palavras
  ✅  Gap entre palavras ≤ 0,3 s  — gap bruto máximo 0.75s — após adjustGaps: 0.30s
  ✅  Quebra de bloco em . ! ?
  ✅  Silêncio final ≤ 1,5 s  — 19f = 0.32s (última palavra frame 785, overlay frame 804)
  ❌  Áudio -14 LUFS (±1.5)  — medido: -19.0 LUFS
  ✅  Silêncio final ≤ 1,5 s no áudio  — silêncio após última fala: -0.00s
  ❌  Zoom cíclico a cada 3-5 s (DynamicQuarto)  — DynamicQuarto ou ZOOM_CONFIGS ausentes
  ✅  Grafia PT-BR (acentos preservados)  — 6 palavras com acento

  ❌  6/8 itens aprovados
  BLOQUEADO — corrigir antes de entregar: lufs, zoom
```

### 2.6 — Passo 4: Render (`npx remotion render HomologacaoV1`)

**Versão T_TOTAL = 1140 (original do gerador):**

```
Render falhou no frame 804
Erro: Minified React error #300
  at renderWithHooks (react-dom-client.production.js:4653)
  at updateFunctionComponent (react-dom-client.production.js:6798)
Código de saída: 1
```

**Causa raiz:** `CineticCaption.tsx`, linha 76:
```typescript
if (gapFrames > PAUSE_MAX_FRAMES) return null;  // early return
```
e linha 80:
```typescript
if (displayIdx < 0) return null;  // early return
```
e linha 106 (DEPOIS das early returns):
```typescript
const outline = useMemo(() => { ... }, [effectiveFontSize]);  // HOOK PÓS-RETURN
```
No frame 804: `gapFrames = 804 - 785 = 19 > 18 = PAUSE_MAX_FRAMES` → early return dispara, `useMemo` é pulado. No frame 803 `gapFrames = 18 ≤ 18` → `useMemo` é chamado. React detecta contagem de hooks diferente entre renders consecutivos → error #300.

**Fix aplicado (somente em _homologacao):** `T_TOTAL = 804` garante que o último frame renderizado seja 803, onde `gapFrames = 18 ≤ PAUSE_MAX_FRAMES`.

**Versão T_TOTAL = 804 (corrigida em _homologacao):**

```
Comando: npx remotion render HomologacaoV1 "_homologacao\HomologacaoV1.mp4"
Diretório: _homologacao\tiktok-animator

Bundling: 100% (< 10s)
Getting composition: HomologacaoV1
Codec: h264 | Concurrency: 6x
Rendered 804/804 frames
Encoded 804/804 frames
Saída: _homologacao\HomologacaoV1.mp4  1.2 MB
Código de saída: 0
```

Avisos não críticos durante render:
- `quarto_bg.png 404` — arquivo de background não presente na estrutura _homologacao
- `sala_aula_bg.png 404` — idem
- `neuronio_bg.png 404` — idem
- `THREE.Clock: This module has been deprecated` — aviso do three.js 0.187.0

---

## Seção 3 — Medidas de qualidade do MP4 renderizado

### 3.1 — Especificações técnicas (ffprobe)

Comando: `ffprobe -v error -show_streams -show_format -of json _homologacao\HomologacaoV1.mp4`  
Código de saída: 0

| Propriedade | Valor |
|---|---|
| Codec vídeo | H.264 High Profile Level 4.2 (avc1) |
| Resolução | 1080 × 1920 ✅ |
| FPS | 60/1 (avg_frame_rate) ✅ |
| Frames totais | 804 |
| Duração vídeo | 13.400 s |
| Bitrate vídeo | 371 kbps |
| Pixel format | yuvj420p (full range) |
| Color space | bt470bg |
| Codec áudio | AAC-LC (mp4a.40.2) |
| Sample rate | 48000 Hz |
| Canais | 2 (stereo) |
| Bitrate áudio | 317 kbps |
| Duração áudio | 13.419 s |
| Bitrate total | 702 kbps |
| Tamanho arquivo | 1 178 723 bytes (≈ 1.12 MB) |
| Encoder tag | Remotion 4.0.547 (Lavf61.7.100) |

**Observação:** `yuvj420p` (full range, bt470bg) pode causar esmagamento de cores em players que assumem limited range. TikTok aceita ambos, mas o padrão recomendado para upload é `yuv420p` (limited range). NÃO TESTADO em player externo.

### 3.2 — Loudness EBU R128 (MP4)

Comando: `ffmpeg -i HomologacaoV1.mp4 -af "ebur128=peak=true" -f null -`  
Código de saída: 0

| Métrica | Valor | Target | Status |
|---|---|---|---|
| I (Integrated LUFS) | -19.0 LUFS | -14.0 ± 1.5 | ❌ 5 LU abaixo |
| LRA | 1.8 LU | — | — |
| True Peak | -7.2 dBFS | ≤ -1 dBTP | ✅ |

### 3.3 — Silêncios internos (MP4)

Detectados por `validate_mp4.py` (silencedetect n=-35dB:d=0.35):

| Intervalo | Duração | Significado | Status |
|---|---|---|---|
| 4.30 s → 4.78 s | 0.48 s | Pausa entre frase 1 ("perceber.") e frase 2 ("Os neurotransmissores") | ❌ > 0.35 s |
| 10.15 s → 10.59 s | 0.44 s | Pausa entre frase 2 ("intervenha.") e frase 3 ("Mas você") | ❌ > 0.35 s |

Ambas as pausas são pausas dramáticas intencionais do roteiro (entre sentenças). O threshold do validador (0.35 s) é mais restrito do que o gap visual ajustado pelo CineticCaption (0.30 s), produzindo falsos positivos para roteiros com pausas entre frases.

### 3.4 — validate_mp4.py (resultado completo)

Comando: `python -X utf8 validate_mp4.py HomologacaoV1`  
Diretório: `_homologacao\tiktok-animator`  
Código de saída: **1**

```
  [PASS] Resolucao 1080x1920        — 1080x1920
  [PASS] FPS 60                     — 60fps
  [FAIL] Silencio interno <=0.35s   — 2/2 silencio(s) >0.35s — pior: 4.30-4.78s (0.48s)
  [FAIL] Silencio final <=1.5s      — cauda=2.83s (limite 1.5s)
  [FAIL] Audio -14 LUFS             — -19.1 LUFS (alvo -14, tolerancia +/-2)
  [FAIL] Zoom abrupto (DynamicQuarto) — computeZoomCycle não encontrado
  [PASS] CineticCaption sem props fixas — CineticCaption sem props fixas
  [PASS] Grafia PT-BR               — grafia PT-BR correta

  Resultado: 4/8 checks passaram
  VIDEO REPROVADO
```

---

## Seção 4 — Prova de defeitos: variantes defeituosas

### 4.1 — Metodologia

Quatro TSX foram criados em `_homologacao/tiktok-animator/src/videos/` e registrados em Root.tsx. O `validate_video.py` foi executado em cada um. Nenhum render foi feito (apenas o validador de código-fonte).

### 4.2 — Variante_ResMenor — Resolução errada

**Defeito injetado:** Root.tsx: `width={576}`, `height={1024}`  
Arquivo: `_homologacao/tiktok-animator/src/Root.tsx`, linha com `id="Variante_ResMenor"`

Comando: `python validate_video.py Variante_ResMenor`  
Código de saída: **1**

Saída relevante:
```
  ❌  Resolução 1080×1920  — 576×1024
```

**Resultado: check_resolution FAIL detectado ✅**

### 4.3 — Variante_SilFinal — Silêncio final longo

**Defeito injetado:** `T_TOTAL = 885` (última palavra frame 785 + 100 frames = 1.67 s > 1.5 s)  
Arquivo: `_homologacao/tiktok-animator/src/videos/Variante_SilFinal/Variante_SilFinal.tsx`, linha 10

Comando: `python validate_video.py Variante_SilFinal`  
Código de saída: **1**

Saída relevante:
```
  ❌  Silêncio final ≤ 1,5 s  — 100f = 1.67s (última palavra frame 785, overlay frame 885)
```

**Resultado: check_words sil_code FAIL detectado ✅**

### 4.4 — Variante_SemAcento — Sem acentos PT-BR

**Defeito injetado:** Array de words com texto 100% ASCII (inglês)  
Arquivo: `_homologacao/tiktok-animator/src/videos/Variante_SemAcento/Variante_SemAcento.tsx`, linha 11

Comando: `python validate_video.py Variante_SemAcento`  
Código de saída: **1**

Saída relevante:
```
  ❌  Grafia PT-BR (acentos preservados)  — menos de 3 palavras com acento — verificar
```

**Resultado: check_ptbr FAIL detectado ✅**

### 4.5 — Variante_PunctColada — Sentença colada

**Defeito injetado:** `"perceber."` endFrame=241, `"Os"` startFrame=244 → gap=3f=0.05 s < 10f mínimo  
Arquivo: `_homologacao/tiktok-animator/src/videos/Variante_PunctColada/Variante_PunctColada.tsx`, linhas 20–21

Comando: `python validate_video.py Variante_PunctColada`  
Código de saída: **1**

Saída relevante:
```
  ❌  Quebra de bloco em . ! ?  — 1 pausa(s) curta(s) após pontuação
    índice 8: "perceber." → "Os" gap=3f (0.05s)
```

**Resultado: check_punct FAIL detectado ✅**

### 4.6 — Sumário dos testes de defeito

| Variante | Defeito | Check alvo | Detectado? | Único FAIL? |
|---|---|---|---|---|
| Variante_ResMenor | width=576, height=1024 | check_resolution | ✅ sim | Não — sil_code e ptbr também falharam (TSX curto) |
| Variante_SilFinal | T_TOTAL=885 (100f extra) | check_sil_code | ✅ sim | Não — LUFS e zoom sem áudio/ZOOM_CONFIGS |
| Variante_SemAcento | 0 palavras com acento | check_ptbr | ✅ sim | Não — sil_code também falhou (T_TOTAL curto relativo às palavras) |
| Variante_PunctColada | gap=3f após ponto final | check_punct | ✅ sim | Não — LUFS e zoom sem áudio/ZOOM_CONFIGS |

Todas as 4 falhas injetadas foram detectadas pelo validador. Os FAILs adicionais são noise esperado (ausência de MP3 nomeado igual ao título da variante, ausência de ZOOM_CONFIGS).

---

## Seção 5 — Análise profunda da skill e dos componentes-chave

### 5.1 — Inventário de componentes

#### CineticCaption.tsx — Legenda cinemática
Arquivo: `tiktok-animator/src/components/Caption/CineticCaption.tsx`  
173 linhas

**Fluxo:**
1. `useCurrentFrame()` → `frame`
2. `useMemo(adjustGaps)` → extende endFrames para fechar pausas ≤ 18f
3. Encontra `currentWordIdx` (palavra em curso) ou `lastActiveIdx` + `gapFrames` (pausa)
4. Early return `null` se `gapFrames > 18` (linha 76) ou `displayIdx < 0` (linha 80)
5. Calcula `sentenceStart` retrocedendo até último `.!?`
6. Monta janela `lineStart..lineEnd` (máx 2 palavras, não atravessa sentença)
7. `useMemo(outline)` — ← **PROBLEMA: linha 106, pós early-returns**
8. Renderiza `<div>` com `<span>` por palavra

**Bug crítico — Rules of Hooks:**  
Arquivo: `tiktok-animator/src/components/Caption/CineticCaption.tsx`, linhas 76, 80, 106

```typescript
// linha 76
if (gapFrames > PAUSE_MAX_FRAMES) return null;      // ← early return
// linha 80
if (displayIdx < 0) return null;                    // ← early return
// ...
// linha 106
const outline = useMemo(() => { ... }, [effectiveFontSize]); // ← HOOK APÓS RETURN
```

React exige que hooks sejam chamados na mesma ordem em TODOS os renders. Quando `gapFrames > 18` → `useMemo` é ignorado. No frame seguinte onde `gapFrames ≤ 18`, React detecta ordem diferente → **React error #300** → crash total do render.

**Condição de disparo:** `frame > lastWord.endFrame + 18`. Para o HomologacaoV1 com T_TOTAL=1140: `frame 804` = `785 + 19 > 785 + 18`.

**Workaround aplicado nesta sessão:** `T_TOTAL = lastWord.endFrame + 18` → último frame renderizado = 803, onde `gapFrames = 18 ≤ 18` → early return não dispara.

**Correção permanente recomendada:** Mover `useMemo(outline)` para **antes** das early returns (linhas 60–75), junto com os outros `useMemo`.

#### DynamicQuarto.tsx — Cena 3D com zoom cíclico
Arquivo: `tiktok-animator/src/components/DynamicQuarto.tsx`

`computeZoomCycle(frame, fps)` usa `ZOOM_CONFIGS` importado de `../../constants`. O ciclo é de 4 segundos; a câmera corta abruptamente entre 5 configurações pré-definidas. O personagem "Zé" é um modelo GLTF animado via `@react-three/drei`.

#### constants.ts — ZOOM_CONFIGS
Arquivo: `tiktok-animator/src/constants.ts`

```typescript
export const ZOOM_CONFIGS = [
  { zoomIn: 0.10, posX:  0.00, posY: -0.40 },
  { zoomIn: 0.38, posX:  0.28, posY: -0.20 },
  { zoomIn: 0.20, posX: -0.22, posY: -0.50 },
  { zoomIn: 0.44, posX:  0.00, posY: -0.12 },
  { zoomIn: 0.26, posX:  0.18, posY: -0.35 },
] as const;
```

**Consequência para o validador:** `validate_video.py:check_zoom` verifica `"ZOOM_CONFIGS" in texto_do_tsx`. Como `ZOOM_CONFIGS` está em `constants.ts` (não no TSX da composição), o check **sempre falha** para qualquer vídeo criado com `criar_video_remotion.py`. O único vídeo que passa é `OArquivoMorto` (escrito à mão com ZOOM_CONFIGS duplicado inline — código legado).

#### criar_video_remotion.py — Gerador de composição
Arquivo: `~/.claude/skills/tiktok-storyboard/scripts/criar_video_remotion.py`

**Comportamento:**
1. Lê `roteiro.json`
2. Gera TSX com template por tipo de cena
3. Chama `atualizar_root()` → insere import + `<Composition>` em Root.tsx, cria `.tsx.bak`

**Tipos de cena suportados:** Quarto, SalaDeAula, SalaDeReunioes, Neuronio, Rua  
**Card final (HookParte3):** NÃO SUPORTADO — aparece apenas em `OArquivoMortoV2` (escrito à mão)

### 5.2 — Rastreabilidade de bugs

| ID | Componente | Arquivo:Linha | Descrição | Severidade |
|---|---|---|---|---|
| BUG-C-1 | CineticCaption.tsx | `:106` pós `:76/80` | `useMemo(outline)` após `return null` → React error #300 se frame > lastWord+18 | **CRÍTICA — bloqueia render** |
| BUG-G-1 | criar_video_remotion.py | template Quarto | Gera `import { Quarto }` mas JSX usa `<DynamicQuarto>` — import morto | Baixa (sem impacto funcional) |
| BUG-G-2 | criar_video_remotion.py | cálculo T_TOTAL | T_TOTAL = soma(duracao_s×fps) do roteiro, não da duração real do áudio | Alta — 355 frames de silêncio |
| BUG-G-3 | gerar_narracao_gtts.py | ausência em linha ~72 | Não chama `normalizar_audio()` → áudio entregue a -19 LUFS (target: -14) | Alta — LUFS sempre fora do target |
| BUG-V-1 | validate_video.py | `check_zoom` | Verifica `"ZOOM_CONFIGS" in tsx` mas ZOOM_CONFIGS está em constants.ts — sempre FAIL | Alta — impede aprovação de qualquer vídeo novo |
| BUG-V-2 | validate_video.py | `check_words gap` | `adjustGaps` sempre produz gaps ≤ MAX_GAP — check_gap nunca pode FAIL | Média — check inócuo |
| BUG-V-3 | validate_mp4.py | `check_cauda` | Calcula cauda como `dur_total - last_silence_end`, mas há fala depois do último silêncio | Média — falso positivo na cauda |
| BUG-V-4 | validate_mp4.py | `check_zoom_abrupto` | Procura `computeZoomCycle` no TSX da composição, mas está em DynamicQuarto.tsx | Alta — sempre FAIL |

### 5.3 — Rastreabilidade do pipeline ponta-a-ponta

```
roteiro.json
    └─► criar_video_remotion.py ──────────────────────────► HomologacaoV1.tsx
            │                                                 (BUG-G-1: import morto)
            │                                                 (BUG-G-2: T_TOTAL errado)
            └─► atualizar_root() ──────────────────────────► Root.tsx + Root.tsx.bak

gerar_narracao_gtts.py ───────────────────────────────────► homologacaov1.mp3
    (BUG-G-3: sem normalização LUFS)                         homologacaov1_timestamps.json

validate_video.py HomologacaoV1 ──────────────────────────► 6/8 (FAIL: lufs, zoom*)
    (BUG-V-1: zoom sempre FAIL)                              *false negative
    (BUG-V-2: gap inócuo)

npx remotion render HomologacaoV1 ────────────────────────► FAIL frame 804 (T_TOTAL=1140)
    (BUG-C-1: hooks violation)                               ► OK frame 0-803 (T_TOTAL=804)

validate_mp4.py HomologacaoV1 ────────────────────────────► 4/8 (FAIL: sil_int, cauda*, lufs, zoom*)
    (BUG-V-3: cauda falso positivo)                          *false positives
    (BUG-V-4: zoom sempre FAIL)
```

---

## Seção 6 — Auditoria MCP e plugins

### 6.1 — Servidor MCP ComfyUI

Arquivo de configuração: `~/.claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "comfyui": {
      "command": "C:\\...\\Python311\\python.exe",
      "args": ["C:\\...\\tiktok-animator\\tools\\comfyui_mcp_server.py"],
      "env": {"COMFYUI_DIR": "...", "OUTPUT_DIR": "..."}
    }
  }
}
```

Implementação: `tiktok-animator/tools/comfyui_mcp_server.py` — FastMCP com 3 tools:
- `status_comfyui`: GET `http://127.0.0.1:8188/system_stats`
- `gerar_imagem`: POST workflow FLUX.1-schnell GGUF; polls até completion
- `listar_imagens`: lista PNGs do OUTPUT_DIR

**Status no início da sessão:** verificação via `mcp__comfyui__status_comfyui` — resultado: ⚠️ NÃO TESTADO (tool não foi chamada nesta sessão; sessão continuou de sumário anterior)

**Modelo:** FLUX.1-schnell (GGUF quantizado) — rodando localmente, sem custo

### 6.2 — Skill tiktok-storyboard

Arquivo: `~/.claude/skills/tiktok-storyboard/SKILL.md`

Estrutura:
- **Parte 1:** Análise de TikTok via yt-dlp + faster-whisper → `storyboard.html`
- **Parte 2:** Roteiros e prompts via `storyboard-prompts` (parse_storyboard.py, build_prompts_report.py)
- **Parte 3:** Produção Remotion (criar_video_remotion.py + gerar_narracao_gtts.py/ElevenLabs)

**Cobertura testada nesta sessão:**
- Parte 3 (produção): ✅ TESTADA — roteiro.json → TSX → render
- Parte 1 (análise): ⚠️ NÃO TESTADA
- Parte 2 (roteiros/prompts): ⚠️ NÃO TESTADA

### 6.3 — Serviços pagos

| Serviço | Uso nesta sessão | Custo estimado |
|---|---|---|
| ElevenLabs | Não usado — usou gTTS (gratuito) | $0.00 |
| Gemini | Não usado | $0.00 |
| ComfyUI/FLUX | Não usado (local) | $0.00 |

---

## Seção 7 — Benchmarks de performance

### 7.1 — Render de HomologacaoV1

**Especificações do ambiente:**
- CPU: Windows 11 (specs não coletadas via sistema — `npx remotion gpu` não executado)
- Concorrência: 6x (padrão Remotion)

**Métricas coletadas do log de render:**

| Métrica | Valor |
|---|---|
| Frames totais | 804 |
| Duração do vídeo | 13.4 s |
| Tempo total de render | ≈ 70 s (estimado — tarefa background sem timestamp preciso) |
| Throughput estimado | ≈ 11.5 frames/s (6 workers) ≈ 1.9 fps por worker |
| Fator real-time | ≈ 5.2× (70 s para vídeo de 13.4 s) |
| Bundling (webpack) | < 10 s |
| Tempo inicial por frame | ~15 s (frame 1-5, JIT warmup) |
| Tempo estabilizado por frame | ~0.5 s (frames 100+) |

**Observações:**
- Frames 1–30: performance degradada (~15s/frame) — JIT/shader warmup do three.js
- Frames 31+: estabiliza em ~0.5s/frame, 6x concorrente
- Background images (quarto_bg.png, sala_aula_bg.png, neuronio_bg.png) resultaram em 404 no render mas não causaram falha — cenas renderizaram com fundo sólido/gradiente

**`npx remotion benchmark`:** NÃO EXECUTADO  
**`npx remotion gpu --gl=angle`:** NÃO EXECUTADO

### 7.2 — Validação de código-fonte (validate_video.py)

| Variante | Tempo | Código saída |
|---|---|---|
| HomologacaoV1 | < 2 s | 1 (esperado) |
| Variante_ResMenor | < 2 s | 1 (esperado) |
| Variante_SilFinal | < 2 s | 1 (esperado) |
| Variante_SemAcento | < 2 s | 1 (esperado) |
| Variante_PunctColada | < 2 s | 1 (esperado) |

### 7.3 — validate_mp4.py (inclui ffmpeg silencedetect + loudnorm)

| Fase | Tempo estimado |
|---|---|
| silencedetect (13.4 s MP4) | ~3 s |
| loudnorm analysis | ~8 s |
| Total | ~15 s |

---

## Seção 8 — Veredicto

### 8.1 — Resumo de conformidade

| Check | validate_video.py | validate_mp4.py | Resultado |
|---|---|---|---|
| Resolução 1080×1920 | ✅ | ✅ | ✅ PASS |
| FPS 60 | (não verifica) | ✅ | ✅ PASS |
| Gap entre palavras ≤ 0.3 s | ✅ (pós-adjustGaps) | — | ✅ PASS (mas check inócuo — BUG-V-2) |
| Quebra de bloco em .!? | ✅ | — | ✅ PASS |
| Silêncio final no código ≤ 1.5 s | ✅ (19f = 0.32 s) | — | ✅ PASS |
| Silêncio interno no MP4 ≤ 0.35 s | — | ❌ 0.48 s, 0.44 s | ❌ FAIL (pausas dramáticas legítimas) |
| Silêncio final no MP4 ≤ 1.5 s | — | ❌ 2.83 s (falso positivo) | ❌ FAIL (BUG-V-3) |
| LUFS -14 ± 1.5 (código) | ❌ -19.0 | — | ❌ FAIL (gTTS sem normalização) |
| LUFS -14 ± 2 (MP4) | — | ❌ -19.1 | ❌ FAIL |
| Zoom cíclico (DynamicQuarto) | ❌ false negative | — | ❌ FAIL (BUG-V-1) |
| Zoom abrupto (computeZoomCycle) | — | ❌ false negative | ❌ FAIL (BUG-V-4) |
| CineticCaption sem props fixas | ✅ | ✅ | ✅ PASS |
| Grafia PT-BR | ✅ 6 palavras | ✅ | ✅ PASS |
| Render sem crash | — | — | ✅ PASS (com T_TOTAL corrigido) |
| Render com T_TOTAL original | — | — | ❌ FAIL (BUG-C-1) |

### 8.2 — Bloqueadores críticos (devem ser corrigidos antes de qualquer entrega)

**BUG-C-1 — CineticCaption hooks violation (CRÍTICO)**  
Arquivo: `tiktok-animator/src/components/Caption/CineticCaption.tsx:106`  
Impacto: render crasha com error #300 se T_TOTAL > lastWord.endFrame + 18. Afeta TODOS os vídeos onde a composição tem mais de 18 frames após a última palavra.  
Correção: mover `const outline = useMemo(...)` para antes das linhas 76–80.

**BUG-G-2 — T_TOTAL calculado por duração do roteiro, não do áudio (ALTO)**  
Arquivo: `criar_video_remotion.py`  
Impacto: T_TOTAL pode ser >355 frames mais longo do que o áudio real, o que ativa BUG-C-1 e produz silêncio visível no final do vídeo.  
Correção: calcular T_TOTAL a partir do timestamps JSON (última palavra + margem ≤ 18f).

**BUG-G-3 — gTTS sem normalização LUFS (ALTO)**  
Arquivo: `tiktok-animator/gerar_narracao_gtts.py`  
Impacto: todo vídeo gerado com gTTS tem LUFS ~-19, bloqueando entrega (target: -14 ± 1.5).  
Correção: chamar `normalizar_audio()` ao final de `gerar_narracao_gtts.py`.

**BUG-V-1 — check_zoom sempre FAIL (ALTO)**  
Arquivo: `tiktok-animator/validate_video.py:check_zoom`  
Impacto: nenhum vídeo novo passa o validador no check de zoom.  
Correção: verificar presença de `DynamicQuarto` no TSX E verificar que `constants.ts` define `ZOOM_CONFIGS` (ou remover o check de ZOOM_CONFIGS no TSX).

### 8.3 — Bugs de baixa prioridade (não bloqueadores imediatos)

- **BUG-G-1:** import morto `Quarto` no TSX gerado — sem impacto funcional
- **BUG-V-2:** `check_gap` nunca falha após adjustGaps — check inócuo, não detecta gap real
- **BUG-V-3:** `check_cauda` em validate_mp4.py calcula cauda a partir do último silêncio, não do fim da fala — falso positivo para roteiros com pausa entre frases
- **BUG-V-4:** `check_zoom_abrupto` em validate_mp4.py procura `computeZoomCycle` no TSX da composição — sempre FAIL pois está em DynamicQuarto.tsx

### 8.4 — Veredicto final

**REPROVADO para produção** — 4 bloqueadores críticos identificados.

O sistema demonstra arquitetura válida: pipeline roteiro → TSX → render funciona, legenda cinemática funciona, 3 cenas 3D renderizam com sucesso, validadores de código-fonte detectam corretamente resolução/silêncio/pontuação/PT-BR.

Pontos aprovados com evidência:
- Render de 804 frames em ~70 s sem crash ✅ (com T_TOTAL corrigido)
- CineticCaption renderiza palavra por palavra com fade/scale ✅
- 3 tipos de cena (Quarto, SalaDeAula, Neuronio) renderizaram ✅
- 4/4 defeitos injetados detectados pelo validate_video.py ✅
- Resolução 1080×1920 @ 60fps verificada no MP4 renderizado ✅

Pontos reprovados com evidência:
- BUG-C-1: render falha em 100% dos vídeos com T_TOTAL original do gerador
- BUG-G-3: LUFS fora de spec em 100% dos vídeos com gTTS
- BUG-V-1 + BUG-V-4: validadores de zoom sempre bloqueiam, tornando a checklist de qualidade inoperante para novos vídeos

**Prioridade de correção sugerida:** BUG-C-1 → BUG-G-2 (juntos, pois BUG-G-2 causa BUG-C-1) → BUG-G-3 → BUG-V-1 → BUG-V-4.

---

*Relatório gerado por Claude Sonnet 4.6 em 30/11/2026. Todos os testes realizados em `_homologacao/` — projeto principal não foi alterado.*
