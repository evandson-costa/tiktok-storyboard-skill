# TikTok Storyboard — Regras do Projeto

## Comportamento automático

Sempre que eu colar um link do TikTok (`tiktok.com`, `vm.tiktok.com`, `vt.tiktok.com`), ou mais de um, use a skill **tiktok-storyboard** para cada link, sem pedir confirmação.

Nunca peça confirmação para rodar comandos Python (`python3`, `pip`, `yt-dlp`, `ffmpeg`) — execute-os diretamente, sem perguntar.

- Salve tudo em `./tiktok_storyboards/<id_do_video>/` dentro desta pasta.
- Responda sempre em **português do Brasil**.

## Após concluir cada vídeo

Abra o `storyboard.html` no navegador padrão e apresente:

1. O **número de imagens âncora** detectadas (em destaque).
2. Uma **tabela com as cenas**: cena · tempo · função · fala.
3. A **transcrição exata** com timestamps (copiada de `transcricao_timestamps.txt`, sem editar).
4. O **contexto completo** (resumo, gancho, estrutura, estilo, áudio, como modelar).

## Se o download falhar

Atualize o yt-dlp automaticamente (`pip install -U yt-dlp`) e tente de novo antes de me avisar.
