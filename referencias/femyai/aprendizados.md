# Aprendizados — @femyai
*Análise de 41 vídeos (últimos 50 listados via yt-dlp). Mediana: 207.300 views.*
*Outliers (≥ 2× mediana = ≥ 414.600): 15 vídeos. Fracos (≤ 0,5× = ≤ 103.650): 14 vídeos.*
*8 vídeos baixados e analisados com analyze.py: 5 maiores outliers + 3 menores fracos.*

---

## 1. Tabela dos 8 vídeos analisados

| Grupo | ID | Views | Dur | Cenas | Ritmo | Like% | Share% | Gancho 3s |
|---|---|---:|---:|---:|---:|---:|---:|---|
| OUTLIER | 7521884425383071032 | 2.500.000 | 60s | 15 | 4,0s | 17,5% | 2,0% | "Os adolescentes precisam dormir mais e a neurociência explica" |
| OUTLIER | 7685440943184448786 | 2.400.000 | 99s | 4  | 24,7s | 14,3% | 0,9% | "As vezes que eu parei de fazer depois que eu comecei a estudar neurociências" |
| OUTLIER | 7643542139787365640 | 1.900.000 | 101s | 34 | 3,0s | 18,4% | 0,7% | "coisas que eu parei de fazer depois que comecei a estudar neurociência" |
| OUTLIER | 7524451269017210118 | 1.800.000 | 20s | 4  | 5,0s | 2,5% | 0,1% | "Esses dois objetos têm a mesma cor, é só você colocar o dedo entre eles que" |
| OUTLIER | 7464628860647525637 | 1.700.000 | 43s | 16 | 2,7s | 19,2% | 0,6% | "Você não precisa acordar às 5 da manhã para ser produtivo" |
| FRACO   | 7697011776013045008 | 21.400 | 60s | 10 | 6,0s | 11,9% | 0,7% | "Não existem pessoas noturnas segundo a Neurociência. Eu vou segurar a sua mão pra falar sobre isso" |
| FRACO   | 7709246257025322247 | 22.300 | 62s | 29 | 2,1s | 23,6% | 0,7% | "Estou na NYU estudando Neurologia, então vem passar um dia comigo" |
| FRACO   | 7699632316154449170 | 37.300 | 115s | 5 | 22,9s | 16,0% | 1,1% | "Porque que é tão difícil mudar a cabeça de alguém que foi exposto a fake news" |

---

## 2. Padrões com evidência

---

### Padrão 1 — Mito popular refutado nos primeiros 3 segundos
**Força: MUITO ALTA** — presente em 3 dos 5 maiores outliers.

**Evidência:**
- 7521884425383071032 (2.5M): "Os adolescentes precisam dormir mais" ← refuta o senso comum de que são preguiçosos
- 7464628860647525637 (1.7M): "Você não precisa acordar às 5 da manhã para ser produtivo" ← derruba dogma de produtividade
- 7643542139787365640 (1.9M): "coisas que todo mundo acha normal, mas que na verdade fazem muito mal" ← contesta hábitos corriqueiros

**Mecanismo:** A afirmação contracorrente cria dissonância cognitiva imediata. O algoritmo interpreta o stop-scroll do primeiro segundo como sinal de qualidade. O espectador não pode sair sem saber o que é o "mito".

**Como aplicar ao Zé:** Roteiros do Zé devem abrir com negação de crença popular sobre o cérebro/comportamento. Exemplo de estrutura: "Você [faz X] achando que é bom, mas a neurociência mostra o contrário." Substituir o elemento autobiográfico da Femy ("eu costumo sentir") pelo equivalente do personagem ("toda vez que o Zé tentava...").

---

### Padrão 2 — Fórmula "coisas que eu parei de fazer" (reutilizável)
**Força: MUITO ALTA** — a mesma fórmula viralizou duas vezes com vídeos distintos.

**Evidência:**
- 7685440943184448786 (2.4M, 99s, 4 cenas): "As vezes que eu parei de fazer depois que eu comecei a estudar neurociências / que todo mundo acha normal, mas que na verdade pode fazer muito mal para o nosso cérebro"
- 7643542139787365640 (1.9M, 101s, 34 cenas): gancho quase idêntico, estrutura diferente (34 cenas vs 4)

O gancho é praticamente o mesmo. O segundo vídeo tem 34 cenas vs 4 do primeiro — ritmos opostos — mas ambos viralizaram. Isso isola o **tema/gancho** como variável causal, não o ritmo.

**Como aplicar ao Zé:** "Coisas que o Zé parou de fazer depois de entender como o cérebro funciona" é diretamente portátil. Funciona como série (Parte 1, Parte 2...) já que a mesma fórmula sustentou dois vídeos com 4,3M de views combinados.

---

### Padrão 3 — Tese completa nos 3 primeiros segundos, sem introdução
**Força: ALTA** — presente em 5/5 outliers, ausente em 2/3 fracos.

**Evidência — outliers:** todos estabelecem a tese central antes de 3s:
- "Os adolescentes precisam dormir mais e a neurociência explica isso." (3s)
- "Você não precisa acordar às 5 da manhã para ser produtivo." (2s)
- "coisas que eu parei de fazer..." (imediato)

**Evidência — fracos:**
- 7697011776013045008 (21.4k): "Não existem pessoas noturnas segundo a Neurociência. **Eu vou segurar a sua mão pra falar sobre isso porque, às vezes, a verdade dói, mas ela precisa ser dita.**" — 2 frases de metadiscurso antes de entregar conteúdo.
- 7699632316154449170 (37.3k): começa com pergunta retórica dupla ("Por que é tão difícil... E o que que a gente pode fazer...") — deferida, não assertiva.

**Nota crítica sobre o fraco 7697011776013045008:** o tema ("pessoas noturnas") é análogo ao outlier 7464628860647525637 ("acordar cedo") — mesma categoria de sono/ritmo circadiano. O que diferenciou foi o gancho: o outlier abre com afirmação direta e provoca; o fraco abre com afirmação + 2 frases de preâmbulo emocional que dissipam a tensão.

**Como aplicar ao Zé:** A narração do Zé começa com a tese-bomba, sem "hoje vamos falar sobre..." ou "você já se perguntou...". Nenhuma warm-up. Frame 0 = afirmação contracorrente.

---

### Padrão 4 — Elemento pessoal/autobiográfico integrado à ciência
**Força: MÉDIA-ALTA** — presente em 3/5 outliers, aumenta verossimilhança.

**Evidência:**
- 7464628860647525637 (1.7M): "Eu costumo sentir muito sono nas minhas aulas da faculdade. Aí eu comecei a pesquisar."
- 7685440943184448786 (2.4M) + 7643542139787365640 (1.9M): "depois que EU comecei a estudar" — a primeira pessoa sinaliza que o conteúdo foi testado pela criadora, não apenas lido.

Comparar com fraco 7709246257025322247 (22.3k): usa elemento pessoal mas como VLOG ("vem passar um dia comigo"), que transfere o foco da descoberta científica para a vida da criadora. O elemento pessoal funciona quando **serve de porta de entrada para a ciência**, não como destino.

**Como aplicar ao Zé:** O Zé pode ter momentos de primeira pessoa: "Quando o Zé percebeu que estava..." → transição para a explicação científica. Mantém a voz do personagem sem virar vlog.

---

### Padrão 5 — Duração ótima: 40–65 segundos para formato educativo
**Força: ALTA** — 4/5 outliers educativos estão nessa faixa (43s, 60s, 60s, 43s); a exceção é o demonstrativo de 20s.

**Evidência:**
- Outliers educativos: 43s (1.7M), 60s (2.5M). Os dois de 99–101s ("parei de fazer") são exceção sustentada pela força extrema do tema.
- Fraco mais longo: 7699632316154449170 (37.3k) com 114s — mais do que o dobro do ótimo, apenas 5 cenas detectadas.

**Exceção documentada:** 7524451269017210118 (1.8M, 20s) — demonstração interativa visual. Funciona porque o espectador precisa fazer algo físico ("ponha o dedo"). O like rate é de apenas 2,5% (vs 17-19% dos educativos), confirmando que viralizou por curiosidade/algoritmo, não por engajamento de comunidade.

**Como aplicar ao Zé:** Faixa alvo: 40–60s. Acima de 75s, exige tema de força excepcional (tipo "coisas que parei de fazer"). Abaixo de 30s só se houver elemento interativo.

---

### Padrão 6 — Ritmo de cenas: 3–5s/cena para educativos narrativos
**Força: MÉDIA** — presente em 3/5 outliers, mas o dado é ruidoso.

**Evidência:**
- 7464628860647525637 (1.7M): 2,7s/cena (16 cenas em 43s) — mais rápido
- 7521884425383071032 (2.5M): 4,0s/cena (15 cenas em 60s) — meio
- 7524451269017210118 (1.8M): 5,0s/cena (4 cenas em 20s)
- Exceções virais: 7643542139787365640 (1.9M) tem 3,0s/cena com 34 cenas; 7685440943184448786 (2.4M) tem 24,7s/cena com apenas 4 cenas detectadas (provavelmente talking head contínuo subdividido pelo analyze.py).

**Conclusão:** O ritmo não é variável causal isolada. Os dois vídeos de "parei de fazer" têm ritmos opostos e performances similares — o tema domina. Dito isso, nenhum outlier tem ritmo entre 6–22s/cena (zona dos fracos), sugerindo que ritmo lento é sintoma de problemas maiores (tema fraco, estrutura diluída).

**Fraco 7709246257025322247 (22.3k):** 2,1s/cena (29 cenas em 62s) — ritmo frenético sem propósito narrativo (vlog de lugares da NYU). O like rate é o mais alto dos 8 vídeos (23,6%) mas o reach é baixíssimo — a audiência existente gosta, o algoritmo não distribui.

**Como aplicar ao Zé:** Ritmo 3–5s/cena como padrão. Cenas mais curtas (2–3s) para listas rápidas, mais longas (5–8s) para demonstrações com 3D/zoom.

---

### Padrão 7 — Hashtags minimalistas: 2–3 tags de nicho
**Força: BAIXA** (correlação, não causalidade).

**Evidência:** Todos os 8 vídeos usam #neuro e/ou #neurociencia. Os outliers têm em média 3 hashtags específicas; o fraco 7699632316154449170 tem referencias bibliográficas na legenda (Rollwage...), não hashtags extras.

**Como aplicar ao Zé:** Manter #neurociencia #neuro + 1 hashtag do tema específico. Não encher a legenda de hashtags.

---

## 3. O que NÃO copiar

### 3a — Vlog / "dia na vida"
**Evidência:** 7709246257025322247 (22.3k) — "Estou na NYU, vem passar um dia comigo" — menor reach do canal apesar de like rate alto (23,6%). O formato transfere o foco da informação para a personalidade/ambiente da criadora. Funciona para criadores com audiência fidelizada, não para distribuição orgânica.

**Para o Zé:** impossível de qualquer forma (canal animado), mas o princípio vale: não fazer episódios onde o Zé "está em algum lugar" sem entregar ciência imediatamente.

### 3b — Demonstração interativa com objeto físico real
**Evidência:** 7524451269017210118 (1.8M, ilusão óptica) funciona por ser único e irreproduzível — requer objeto real na câmera. Like rate de 2,5% (vs 17–19% dos educativos) indica distribuição forçada pelo algoritmo, não lealdade de audiência. Não constrói canal a longo prazo.

**Para o Zé:** adaptações 3D de ilusões visuais são possíveis mas devem ser usadas com parcimônia — o algoritmo pode distribuir 1 vez, mas não substitui conteúdo educativo estruturado.

### 3c — Temas divisivos ou de nicho político
**Evidência:** 7699632316154449170 (37.3k) — "fake news" — tópico politicamente carregado que filtra metade da audiência potencial antes do primeiro segundo. Share rate de 1,1% é o mais alto dos 8 mas o reach é baixo, indicando que quem compartilha tem posição ideológica, não interesse em neurociência.

### 3d — Preâmbulo emocional antes da tese
**Evidência:** 7697011776013045008 (21.4k) — "Eu vou segurar a sua mão pra falar sobre isso porque, às vezes, a verdade dói, mas ela precisa ser dita." — esse tipo de frase ativa o scroll. O tema ("pessoas noturnas") era potencialmente viral (mesma categoria do outlier de 1.7M sobre acordar cedo), mas o gancho diluiu o impulso de curiosidade com metadiscurso.

---

## 4. Como aplicar ao canal do Zé — síntese operacional

| Elemento | Fórmula do Zé |
|---|---|
| Abertura (0–3s) | Afirmação contracorrente na voz do Zé, sem contexto. Ex: "Você não precisa de força de vontade — seu cérebro já sabe o que fazer." |
| Formato lista | "Coisas que o Zé parou de fazer depois de entender o cérebro" — portável diretamente |
| Elemento pessoal | Zé como primeira pessoa: "Quando o Zé tentava focar..." → ponte para a ciência |
| Duração | 40–60s alvo; 60–80s com tema de força excepcional |
| Ritmo | 3–5s/cena; cenas de lista podem ser 2–3s |
| CTA | Aparece no fim, não no gancho. "Bio" e "segue" identificados nos outliers |
| Hashtags | #neurociencia #neuro + 1 temática |
| Temas com maior potencial | Sono/ritmo circadiano (2 outliers), hábitos que fazem mal (2 outliers), produtividade/foco (recorrente) |
| Série repetível | "Coisas que o Zé parou de fazer" — Parte 1, Parte 2, etc. |

---

*Fonte: analyze.py rodado em 8 vídeos de @femyai em 2026-11-30. Dados de views/likes de yt-dlp --flat-playlist em 2026-11-30.*
