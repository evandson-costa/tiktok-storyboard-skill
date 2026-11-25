# TikTok Storyboard

Mapeia vídeos de IA do TikTok: detecta cenas, extrai imagens âncora e transcreve a fala.

## Como usar

1. Abra esta pasta no VS Code: **File → Open Folder** → selecione `TikTok-Storyboards`
2. Abra o Claude Code no terminal integrado
3. Cole um link do TikTok no chat — o Claude faz tudo automaticamente

## O que você recebe

- Imagens âncora de cada cena (`frames/`)
- Storyboard visual (`storyboard.html` e `storyboard.jpg`)
- Transcrição com timestamps (`transcricao_timestamps.txt`)
- Prompts para recriar cada cena (imagem + vídeo)
- Análise estratégica do vídeo

## Resultado salvo em

`./tiktok_storyboards/<id_do_video>/`
