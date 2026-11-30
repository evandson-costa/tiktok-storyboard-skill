---
name: video-ze
description: Transforma um vídeo de referência já analisado em ideias ranqueadas, roteiro e vídeo do Zé (Remotion) validado, com capa e texto de publicação. Use após a skill tiktok-storyboard ou quando o usuário pedir ideias, roteiro, render ou correção de um vídeo do Zé.
---

# Vídeo do Zé — roteiro → MP4 validado

Responda em português do Brasil. Toda a produção passa por `pipeline.py`; não escreva nem edite `.tsx` por vídeo.

## Regras
- Um vídeo = uma pasta `videos/<slug>/` com `roteiro.json`, `narracao/`, `render/`, `capa.png`, `publicacao.md` e `estado.json`.
- Se um requisito falhar, corrija o componente ou o `config/video.json`, nunca só o vídeo, e rode a validação de novo. Após 2 tentativas sem sucesso, pare e mostre o relatório.
- Pare e pergunte (AskUserQuestion) em: escolha do roteiro, dúvida sobre fala ou cena, gasto com serviço pago e falha persistente de validação.
- Não inicie o ComfyUI, a menos que falte um fundo. Feche-o antes do render.

## Fluxo completo
Link de referência → `tiktok-storyboard` (análise + métricas) → ideias ranqueadas → você escolhe → roteiro → produção (esta skill).

## 1. Ideias a partir da referência
1. Leia `tiktok_storyboards/<id>/notes.json`, `metricas.json` e `perfil.json`.
2. Pesquisa breve (até ~5 buscas): o tema no TikTok e no YouTube Shorts, com link de cada fonte. Não invente números.
3. Apresente 3-5 ideias para o Zé, ranqueadas com nota por critério:
   - **Demanda comprovada:** o tema foi outlier no perfil de referência (views vs. mediana) ou aparece nas buscas;
   - **Encaixe no canal** (memória, cérebro, comportamento);
   - **Viabilidade** com as cenas disponíveis;
   - **Ângulo próprio:** o que o Zé traz de diferente.
   Para cada uma: gancho, por que deve performar (evidência), e a nota de confiança (alta, média, baixa).
4. Use da referência só o formato (gancho, ritmo, estrutura). Não reaproveite fala, imagem ou áudio dele.
5. Pare e pergunte qual ideia seguir.

## 2. Roteiro
1. Escreva o roteiro da ideia escolhida com gancho ≥ 4/5 no checklist (2s, loop aberto, emoção, especificidade, fala natural).
2. Mostre a fala completa e as cenas. Pare para aprovação.
3. Grave `roteiro.json` e valide: `python pipeline.py videos/<slug> --etapa roteiro`.

```json
{
  "titulo": "O Arquivo Morto",
  "slug": "o-arquivo-morto",
  "parte": 2,
  "voz": {"provedor": "elevenlabs", "id": "mateus"},
  "cenas": [
    {"tipo": "Quarto", "ze": "surprised", "fala": "Lembrar de tudo parece incrível."},
    {"tipo": "SalaDeAula", "ze": "thinking", "fala": "Mas o Zé passava as noites revivendo cada briga."}
  ],
  "destaques": ["hipertimesia"],
  "card_final": {"titulo": "PARTE 3", "subtitulo": "O dia que a memória do Zé salvou alguém além dele"},
  "capa": {"linha1": "O ARQUIVO", "linha2": "MORTO", "datas": ["2015", "2017", "2023"]}
}
```

A duração das cenas vem da fala: cada cena dura do início da sua primeira palavra ao início da próxima cena. Não há `duracao_s`.

## 3. Narração
`python pipeline.py videos/<slug> --etapa narracao`

Gera o áudio pelo provedor, corta pausas acima de 0,3s, normaliza em -14 LUFS, retranscreve e grava `narracao/timestamps.json` em segundos. Provedor pago: informe o custo e peça aprovação antes.

## 4. Prévia
`python pipeline.py videos/<slug> --etapa previa`

Renderiza stills do 1º quadro, do meio de cada cena, de uma pausa e do card final em `render/previa.jpg`. Abra com Read e confira legenda x rosto, zoom e card antes do render completo.

## 5. Render e validação
`python pipeline.py videos/<slug> --etapa render` e depois `--etapa validar`

O validador mede só o MP4 e sai com código ≠ 0 se falhar. Mostre o relatório item a item.

## 6. Capa e publicação
`python pipeline.py videos/<slug> --etapa capa` gera `capa.png` pela composição `CapaZe`, com o mesmo Zé do vídeo.
Escreva `publicacao.md`: título curto, descrição com pergunta para comentários e 3-5 hashtags do nicho. Marque "conteúdo gerado por IA" se a voz for sintética.

## Retomada
`estado.json` guarda a última etapa concluída. Rode `python pipeline.py videos/<slug>` sem `--etapa` para continuar de onde parou.
