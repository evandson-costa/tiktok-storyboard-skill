# Refatoração do pipeline de vídeos do Zé

Trabalhe numa branch `refatoracao-pipeline`. Pare ao fim de cada fase, mostre `git diff --stat`, os testes e um MP4 de teste, e espere minha aprovação. Não apague vídeos, composições antigas nem a skill global até a fase 3 estar aprovada.

## Fase 0 — Base de testes (antes de mudar qualquer coisa)
- Crie `tests/` com o roteiro do HomologacaoV1 e as variantes defeituosas.
- Testes que reprovam hoje e devem passar ao fim: render com 60 quadros após a última palavra; pausa interna de 0,5s; legenda sobre o rosto em SalaDeAula e SalaDeReunioes; card final com legenda; fade no 1º quadro; cena sem zoom; -19 LUFS.
- Rode e mostre que reprovam.

## Fase 1 — Causas raiz confirmadas no código
1. `CineticCaption.tsx`: todos os hooks antes de qualquer `return`.
2. `PAUSE_MAX_FRAMES = 18` está em quadros (0,3s só em 60 fps; vira 0,6s em 30 fps). Calcule por segundos x fps. Faça o mesmo nos validadores e no `trim_silences.py`.
3. `bottomOffset` é fixo (430px) em todas as cenas, por isso a legenda cobre o rosto em sala de aula e reunião. Cada cena deve declarar sua área segura de legenda; o ideal é exportar a posição da cabeça do Zé por quadro e posicionar a legenda abaixo dela.
4. Zoom só existe no `DynamicQuarto`. Crie um wrapper de zoom usado por todas as cenas, com corte visível (ex.: 100% -> 118%) a cada 3-5s.
5. `SceneFade` envolve toda cena gerada: remova o fade do 1º quadro e torne-o opcional nos cortes.
6. Legenda: `entryScale` 0.85->1 faz palavras parecerem menores; a opacidade 0.6 e o cinza das palavras passadas geram a "legenda fantasma". Oculte a legenda durante o card final.
7. Narração: crie um módulo pós-narração comum a gTTS e ElevenLabs (cortar pausas > 0,3s, -14 LUFS, retranscrever, timestamps em segundos). Generalize o `trim_silences.py` e remova o fixo do OArquivoMorto.

## Fase 2 — Validador único e medido
- Una `validate_video.py` e `validate_mp4.py` em `validar.py`, que mede **só o MP4** (e o JSON do roteiro antes do render).
- Remova checks por texto do código (`ZOOM_CYCLE`, `computeZoomCycle`, `ZOOM_CONFIGS`, props fixas). O `check_zoom` procura `ZOOM_CYCLE`, que não existe em lugar nenhum: sempre falha.
- Medir: resolução, fps, pausas internas (no máx. 0,35s), cauda (fim da fala até o fim, sem card), LUFS, zoom por diferença entre quadros em todas as cenas, legenda x cabeça (metadados exportados pela composição), legenda ausente no card, 1º quadro sem fade, pixel format yuv420p.
- A verificação visual que hoje só imprime aviso tem de reprovar. Sai com código ≠ 0.

## Fase 3 — Arquitetura
- Uma composição genérica `VideoZe` registrada uma vez no `Root.tsx`, lendo props (roteiro + timestamps) e calculando a duração com `calculateMetadata`. Cenas definidas pela fala. Card final e capa (`CapaZe`) como props. Acaba a geração de `.tsx` por vídeo e o `Root.tsx` editado por script.
- `pipeline.py videos/<slug> [--etapa ...]` com etapas roteiro, narracao, previa, render, validar e capa, guardando `estado.json` para retomar.
- Config única `config/video.json` (fps 30, fonte, pausas, LUFS, zoom).
- Skills versionadas em `.claude/skills/` do projeto:
  - `tiktok-storyboard`: análise do link (seções 1-6) + métricas. Ao terminar, passa para `video-ze` (ideias), sem produzir nada.
    - `analyze.py` grava `metricas.json` com os metadados do yt-dlp (views, likes, comentários, compartilhamentos, data, duração);
    - novo `perfil.py` lista os últimos ~30 vídeos do criador com views e marca outliers (≥ 2x a mediana) com legenda/título. Se o yt-dlp não conseguir, registre a falha e siga sem perfil;
  - `video-ze`: produção (use o `SKILL.md` anexo como base);
  - `storyboard-prompts`: remova "nunca use AskUserQuestion / auto-aprove", que contradiz as etapas de aprovação por print; leia keyframes só quando necessário.
- `CLAUDE.md`: não iniciar o ComfyUI em toda sessão (ele ocupa a VRAM que o render usa); só sob demanda. Remova "nunca peça confirmação para pip".
- Remova o hardcode de highlights ("hipertimesia", "amanhã") da skill e passe para `destaques` no roteiro.

Ao final: refaça o HomologacaoV1 e o OArquivoMorto pelo novo pipeline, rode os testes e me mande o relatório, os dois MP4 e as prévias.
