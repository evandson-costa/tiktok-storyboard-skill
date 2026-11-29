# TikTok Storyboard — Regras do Projeto

## Comportamento automático

Sempre que eu colar um link do TikTok (`tiktok.com`, `vm.tiktok.com`, `vt.tiktok.com`), ou mais de um, use a skill **tiktok-storyboard** para cada link, sem pedir confirmação.

Nunca peça confirmação para rodar comandos Python (`python3`, `pip`, `yt-dlp`, `ffmpeg`) — execute-os diretamente, sem perguntar.

- Salve tudo em `./tiktok_storyboards/<id_do_video>/` dentro desta pasta.
- Responda sempre em **português do Brasil**.

## Ao iniciar a sessão

Faça isso **uma única vez** no início de cada sessão, sem esperar o usuário pedir:

1. Verifique se o ComfyUI está online chamando a ferramenta MCP `status_comfyui` (se disponível).
2. Se estiver **offline**, inicie-o automaticamente com o comando PowerShell:
   ```
   Start-Process "cmd.exe" -ArgumentList "/c \"C:\Users\evand\Documents\TikTok-Storyboards\tiktok-animator\tools\start_comfyui.bat\"" -WindowStyle Normal
   ```
3. Informe: "ComfyUI iniciado em segundo plano — aguarde ~30s para o modelo FLUX carregar."
4. Não repita nem volte a verificar na mesma sessão.

## Após concluir cada storyboard — pipeline completo

Depois de entregar o storyboard de qualquer vídeo, **continue automaticamente** para a Fase 2:
apresente 3 sugestões de roteiro no mesmo nicho e estilo do vídeo analisado.
Aguarde aprovação antes de prosseguir para a Fase 3 (produção do vídeo Remotion).

Detalhes completos do pipeline estão na skill `tiktok-storyboard` (seções 7 e 8).

## Após concluir cada vídeo (storyboard)

Abra o `storyboard.html` no navegador padrão e apresente:

1. O **número de imagens âncora** detectadas (em destaque).
2. Uma **tabela com as cenas**: cena · tempo · função · fala.
3. A **transcrição exata** com timestamps (copiada de `transcricao_timestamps.txt`, sem editar).
4. O **contexto completo** (resumo, gancho, estrutura, estilo, áudio, como modelar).

## Se o download falhar

Atualize o yt-dlp automaticamente (`pip install -U yt-dlp`) e tente de novo antes de me avisar.
