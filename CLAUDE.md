# TikTok Storyboard — Regras do Projeto

## Comportamento automático

**Link de vídeo** (`tiktok.com/…/video/…`, `vm.tiktok.com`, `vt.tiktok.com`):
→ Acione a skill `tiktok-storyboard`. Ao entregar, passe automaticamente para `video-ze` §1 (Ideias).

**Link de perfil** (`tiktok.com/@usuario`, sem `/video/`):
→ Acione a skill `video-ze` §0 (Analisar perfil de referência).

**Pedido de ideias ou roteiro**:
→ Acione a skill `video-ze`. Leia sempre `referencias/_consolidado.md` antes de sugerir qualquer coisa.

Execute `python`, `ffmpeg` e `yt-dlp` sem pedir confirmação.
Se o download falhar, atualize o yt-dlp (`pip install -U yt-dlp`) e tente de novo antes de avisar.

## Salvamento

- Storyboards: `./tiktok_storyboards/<id_do_video>/`
- Vídeos do Zé: `./videos/<slug>/`

## ComfyUI

Inicie **apenas sob demanda** — quando faltar uma imagem de fundo para produção. Não inicie ao abrir a sessão.

## Responda sempre em português do Brasil.
