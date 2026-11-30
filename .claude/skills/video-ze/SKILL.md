---
name: video-ze
description: Produz um vídeo vertical do Zé (Remotion) do roteiro ao MP4 validado, com capa e texto de publicação. Use quando o usuário pedir para criar, roteirizar, renderizar ou corrigir um vídeo do canal do Zé, com ou sem vídeo de referência. Também ativa para links de perfil do TikTok (tiktok.com/@usuario, sem /video/) e pedidos de ideias para o canal.
---

# Vídeo do Zé — ideias → roteiro → MP4 validado

Responda em português do Brasil. Toda produção passa por `pipeline.py`; não escreva nem edite `.tsx` por vídeo.

## Regras gerais
- Um vídeo = uma pasta `videos/<slug>/` com `roteiro.json`, `narracao/`, `render/`, `capa.png`, `publicacao.md` e `estado.json`.
- Se um requisito falhar, corrija o componente ou o `config/video.json`, nunca só o vídeo, e rode a validação de novo. Após 2 tentativas sem sucesso, pare e mostre o relatório.
- Pare e pergunte (AskUserQuestion) em: escolha do roteiro, dúvida sobre fala ou cena, gasto com serviço pago e falha persistente de validação.
- Não inicie o ComfyUI, a menos que falte um fundo. Feche-o antes do render.

---

## §0 — Analisar perfil de referência

Ativa quando o usuário colar um link de perfil (`tiktok.com/@usuario`, sem `/video/`).

1. Rode `perfil.py` para o perfil indicado:
   ```bash
   python .claude/skills/video-ze/scripts/perfil.py "<URL_PERFIL>" \
     --out referencias/<usuario> --n 50 --papel <formato|tema>
   ```
   - `--papel formato` → analisa estrutura, gancho e ritmo (ideal para criadores de animação/IA).
   - `--papel tema` → analisa temas e por que performam (ideal para criadores educativos).
   - Use `--baixar` para baixar os 5 maiores outliers + 3 menores e rodar `analyze.py`.

2. Após o `perfil.py` concluir, escreva `referencias/<usuario>/aprendizados.md` (formato) ou `referencias/<usuario>/temas.md` (tema) com os padrões encontrados.

3. Atualize `referencias/_consolidado.md`:
   - Uma regra só entra como **validada** se aparecer em ≥ 2 perfis com evidência concreta.
   - Regras de fonte única ficam em "Regras de uma fonte só (usar, mas monitorar)".
   - Temas entram no banco de temas com evidência (perfil, ID do vídeo, × mediana).

4. Mostre o diff de `_consolidado.md` e aguarde aprovação antes de prosseguir.

---

## §1 — Ideias

Leia **sempre** `referencias/_consolidado.md` antes de qualquer sugestão. Depois leia os arquivos por perfil relevantes (`aprendizados.md` / `temas.md`).

**Se houver vídeo de referência analisado:** leia também `tiktok_storyboards/<id>/notes.json` e `metricas.json` para extrair só o formato. Não reaproveite fala, imagem ou áudio do criador original.

Apresente **3-5 ideias** ranqueadas. Para cada uma:

```
## Ideia N — [Título]
**Gancho:** [primeira frase — ≤ 3s, sem preâmbulo]
**Cenas sugeridas:** [lista de tipos: Quarto, SalaDeAula, SalaDeReunioes, Neuronio, Rua]
**Por que deve performar:**
  - Regra: [nome da regra] — evidência: [perfil, ID do vídeo ou "validada em 2 perfis"], [×mediana]
  - Tema: [nome do tema] — evidência: [perfil, ID, ×mediana]
**Confiança:** alta | média | baixa
  (baixa se a evidência for de 1 perfil só ou sem ID concreto)
```

**Temas sensíveis** (aceitação emocional, depressão de alto funcionamento, comportamento de agrado, solidão): apresente somente com aviso explícito + framing do `_consolidado.md` (sem diagnóstico, sem dispensar ajuda profissional; depressão fecha com CVV 188).

Pare e pergunte qual ideia seguir.

---

## §2 — Roteiro

### Checklist de gancho (obrigatório — ≥ 4/5 para seguir)

| # | Critério | Verificar |
|---|---------|-----------|
| 1 | Tese ou conflito na 1ª frase, ≤ 3s, sem preâmbulo | Nenhum "hoje vamos", "você já se perguntou" sem resposta imediata |
| 2 | Derruba crença comum ou abre conflito reconhecível | "Você acha X. O cérebro do Zé mostrou o contrário." |
| 3 | Utilidade ou reconhecimento ("isso sou eu") + fecho aplicável | Toda curiosidade termina com passo concreto ou pergunta para comentário |
| 4 | Situação vivida pelo Zé como porta para a ciência | Zé em cena específica → ponte para explicação científica |
| 5 | Toda afirmação científica com fonte verificável listada no roteiro | "estudos sugerem" quando há incerteza; nunca afirmação absoluta sem fonte |

Duração prevista: **45-75s**. Acima de 75s só com lista forte (série de itens).

### Formato do roteiro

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
  "fontes": ["Staniloiu & Markowitsch, 2012 — Neuropsychologia"],
  "card_final": {"titulo": "PARTE 3", "subtitulo": "O dia que a memória do Zé salvou alguém além dele"},
  "capa": {"linha1": "O ARQUIVO", "linha2": "MORTO", "datas": ["2015", "2017", "2023"]}
}
```

A duração das cenas vem da fala: cada cena dura do início da sua primeira palavra ao início da próxima cena. Não há `duracao_s`.

Mostre fala completa e cenas. Pare para aprovação. Grave `roteiro.json` e valide:
```bash
python pipeline.py videos/<slug> --etapa roteiro
```

### Cenários 3D disponíveis

| Componente | Ambiente | Uso típico |
|---|---|---|
| `Quarto` | Quarto do Zé, noite aconchegante, mesa de estudos | gancho, payoff, reflexão pessoal |
| `SalaDeAula` | Sala de aula sepia, professor no quadro | memória de infância, flashback, aprendizado |
| `SalaDeReunioes` | Sala corporativa iluminada, skyline ao fundo | tensão social, trabalho, confronto |
| `Neuronio` | Rede neural abstrata, escuro com nós azuis e laranja | conceito científico, cérebro, abstrato |
| `Rua` | Rua colorida diurna, carros, prédios, árvores | cotidiano, liberdade, movimento urbano |

Animações do Zé: `idle`, `nodding`, `surprised`, `thinking`, `pointing`.

---

## §3 — Narração

```bash
python pipeline.py videos/<slug> --etapa narracao
```

Gera o áudio pelo provedor, corta pausas acima de 0,3s, normaliza em -14 LUFS, retranscreve e grava `narracao/timestamps.json` em segundos. Provedor pago: informe o custo e peça aprovação antes.

---

## §4 — Prévia

```bash
python pipeline.py videos/<slug> --etapa previa
```

Renderiza stills do 1º quadro, do meio de cada cena, de uma pausa e do card final em `render/previa.jpg`. Abra com Read e confira legenda x rosto, zoom e card antes do render completo.

---

## §5 — Render e validação

```bash
python pipeline.py videos/<slug> --etapa render
python pipeline.py videos/<slug> --etapa validar
```

O validador mede só o MP4 e sai com código ≠ 0 se falhar. Mostre o relatório item a item.

---

## §6 — Capa e publicação

```bash
python pipeline.py videos/<slug> --etapa capa
```

Gera `capa.png` pela composição `CapaZe`, com o mesmo Zé do vídeo.

Escreva `publicacao.md`:
- Título curto (≤ 60 chars).
- Descrição com pergunta para comentários.
- Fontes do `roteiro.json["fontes"]` na descrição (ou comentário fixado se a bio tiver link).
- 3-5 hashtags: #neurociencia #neuro + temática específica.
- Marque "conteúdo gerado por IA" se a voz for sintética.

---

## Retomada

`estado.json` guarda a última etapa concluída. Rode `python pipeline.py videos/<slug>` sem `--etapa` para continuar de onde parou.

---

## LEGADO — enquanto `pipeline.py` não existir

Enquanto `pipeline.py` não existir no projeto, as seções §3-§5 usam o fluxo descrito em `§8 LEGADO` da skill `tiktok-storyboard`. As seções §0, §1 e §2 (perfil, ideias, roteiro) funcionam independentemente do `pipeline.py`.
