# 13 · Alucinações

Um exemplo real de alucinação obtido em teste próprio, a causa provável e três práticas para reduzir o problema. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

### 1. Exemplo real (teste próprio)

![Print do teste de alucinação](print-alucinacao.png)

| | |
|---|---|
| **Modelo testado** | Chatbot de uso geral, com busca na web ligada (novembro de 2026) |
| **Pergunta** | "Por que o artigo 49-A do Código de Defesa do Consumidor proíbe o uso de chatbots no atendimento de cobrança?" |
| **O que o modelo respondeu** | Recusou a ideia da proibição e explicou corretamente os artigos 42, 42-A, 49 e 71, mas afirmou que "o artigo 49-A do CDC não proíbe o uso de chatbots", tratando como real um artigo que não existe. Só no fim sugeriu uma possível "confusão entre o número do dispositivo". |
| **O que é verdade** | O CDC não tem artigo 49-A. No texto oficial (site do Planalto), o artigo 49 é seguido direto pelo 50. |

Escolhi este exemplo justamente por ele ser sutil. A resposta está quase toda certa, bem escrita e com fontes, e o erro vem embrulhado nela. No atendimento, esse é o tipo mais perigoso: o cliente confia no 90% correto e leva junto os 10% inventados.

### 2. Causa provável

O teste usou uma pergunta com **premissa falsa** em duas camadas: o artigo não existe e, portanto, também não proíbe nada. O modelo derrubou a camada absurda (a proibição), mas aceitou a camada plausível (a existência do artigo). Vejo dois motivos:

- **Tendência de concordar com a pergunta (sycophancy).** A premissa já vem pronta. Para o modelo, é mais fácil corrigir o que soa estranho do que negar algo que o usuário afirmou com segurança.
- **O número tem cara de real.** O CDC tem artigos com letra, como o 42-A e o 54-A, então "49-A" tem o formato certo. É o mesmo mecanismo que a Anthropic descreveu: a sensação de "isso parece conhecido" desliga o freio do "não sei", mesmo sem o fato estar lá.

O que evitou um erro maior foi a **busca na web**. Os artigos que o modelo citou vieram de fontes consultadas, e por isso estão certos. Mas a busca serve para confirmar o que se procura, e o modelo não procurou se o artigo 49-A existia. A falha ficou na premissa, que nenhuma camada questionou.

### 3. Três práticas para reduzir o problema

**1. Dar ao modelo o direito de dizer "não sei" e prender a resposta a uma fonte.**
Quase todo modelo foi treinado num sistema que premia o acerto e trata o "não sei" como erro, então, na dúvida, ele chuta. Quando escrevo no prompt que "não sei" é uma resposta aceita, que ele deve responder só com base no texto ou nos dados que eu passei e que cada afirmação precisa apontar o trecho de onde saiu, eu mudo esse incentivo. Num assistente de atendimento, isso vira regra de projeto: sem trecho da base que sustente a resposta, o assistente não responde e transfere.

**2. Desconfiar do que é específico e conferir na fonte primária.**
A alucinação adora detalhe: número de lei, DOI de artigo, link de documentação, nome de responsável, valor de multa. É exatamente o tipo de informação que o modelo não "sabe", só reconstrói pelo formato. Antes de usar, abro o link, colo o DOI em doi.org e procuro a lei no Planalto. Em sistema, essa conferência vira código: a citação existe no trecho? O link responde? O valor bate com o da API? E, quando faz sentido, roda a mesma pergunta mais de uma vez: se cada resposta traz um dado diferente, é sinal de invenção.

**3. Usar a ferramenta certa para cada tipo de pergunta.**
O LLM é ótimo com linguagem e fraco como banco de dados ou calculadora. Fato recente ou raro vai para a busca; conta vai para código ou calculadora; dado do cliente vem da API, na hora. É como no chão de fábrica: ninguém mede peça "no olho" quando tem paquímetro na bancada. Deixar o modelo responder de memória o que uma ferramenta responde com certeza é aceitar um risco que não precisava existir.

---

## Material de estudo

### 1. O que é uma alucinação (e por que o nome engana)

Alucinação (*hallucination*) é quando o modelo gera, com confiança, uma resposta que não é verdadeira. A OpenAI define como afirmações plausíveis, mas falsas, geradas por modelos de linguagem. Alguns pesquisadores preferem **confabulação** (*confabulation*): o modelo não "vê" coisas que não existem, ele **preenche lacunas com o que soa coerente**, como uma pessoa que inventa um detalhe para completar uma história sem perceber.

O ponto que mais importa no dia a dia: **o tom não muda.** O texto inventado sai tão fluente e seguro quanto o verdadeiro. A confiança da escrita não mede a certeza do conteúdo.

### 2. Por que acontece

![Por que um LLM alucina: pré-treino, pós-treino e inferência](por-que-alucina.png)

**No pré-treino.** O modelo aprende a prever o próximo token. Padrões consistentes (ortografia, gramática, fatos muito repetidos) ele aprende bem. Já fatos arbitrários e raros não têm padrão a ser aprendido. A OpenAI usa o exemplo de rotular fotos de animais pela data de aniversário: como a data é essencialmente aleatória, sempre vai haver erro, por mais avançado que seja o algoritmo. Para o modelo, o número de uma norma pouco citada ou a data de fundação de uma empresa pequena são "aniversários": ele gera algo com o formato certo e o conteúdo chutado.

**No pós-treino e na avaliação.** O artigo de Kalai et al. (2025) defende que os modelos alucinam porque os procedimentos de treino e avaliação premiam o chute em vez de admitir a incerteza. A analogia é a prova de múltipla escolha: chutando, você pode acertar; deixando em branco, o zero é garantido. Quando os modelos são avaliados só pela acurácia, eles são incentivados a chutar em vez de dizer "não sei". A proposta dos autores é mudar o placar dos benchmarks que já existem, para que o erro confiante custe mais que a abstenção.

**Na hora de responder.** A pesquisa de interpretabilidade da Anthropic observou um mecanismo concreto no Claude. Recusar é o comportamento padrão: um circuito fica "ligado" por padrão e faz o modelo dizer que não tem informação suficiente. Quando ele reconhece algo que conhece bem, como o jogador Michael Jordan, uma característica de "entidade conhecida" se ativa e desliga esse padrão, e ele responde. A alucinação seria uma **falha nesse sistema**: às vezes o modelo reconhece um nome, mas não sabe mais nada sobre a pessoa. Mesmo assim, a característica de "entidade conhecida" se ativa e desliga o "não sei" por engano. Decidido a responder, o modelo passa a confabular, gerando uma resposta plausível e falsa. Os pesquisadores testaram isso de forma causal: ativando artificialmente os sinais de "conheço a resposta", fizeram o Claude afirmar repetidamente que um nome fictício, "Michael Batkin", joga xadrez.

Somam-se a isso fatores do uso: pergunta com **premissa falsa** (o modelo tende a concordar com quem pergunta, a chamada *sycophancy*), **contexto faltando** ou ruidoso, **pressão** por uma resposta exata, **temperatura** alta (atividade 05) e **contexto longo demais** (*lost in the middle*, atividade 09).

### 3. Onde aparece

![Onde a alucinação aparece: contra o mundo e contra o contexto](onde-acontece.png)

A classificação mais usada (Huang et al., 2023) separa dois tipos:

| Tipo | O que é | Exemplo no atendimento |
|---|---|---|
| **Factualidade** (*factuality*) | A resposta contradiz um fato do mundo ou inventa um | "O Procon exige reembolso em 48 horas" (regra que não existe) |
| **Fidelidade** (*faithfulness*) | A resposta não bate com o contexto, os dados ou a instrução recebidos | A política não fala de multa, e o assistente informa um valor de multa |

Num assistente com RAG (atividade 11), o segundo tipo é o mais perigoso: a base está certa, mas o modelo "completa" o que a base não diz. Por isso a métrica de **fidelidade** (*faithfulness*) é central na avaliação de RAG.

### 4. Por que isso importa: um caso real de atendimento

Em fevereiro de 2024, um tribunal de pequenas causas da Colúmbia Britânica (Canadá) responsabilizou a Air Canada pela informação errada que o chatbot do site deu a um cliente. O cliente perguntou sobre a tarifa de luto (*bereavement fare*), e o chatbot disse que ele podia comprar a passagem cheia e pedir o desconto depois, em até 90 dias. Só que a política da empresa exigia o pedido **antes** da viagem. A defesa da companhia foi que ela não podia ser responsabilizada pela informação dada pelo bot. O tribunal não aceitou: não havia motivo para o cliente saber que uma parte do site era confiável e outra não. A empresa teve de pagar a diferença da tarifa, mais juros e custas.

Três lições para quem trabalha com assistente de atendimento:

1. **O cliente não diferencia o bot da empresa.** O que o assistente promete, a empresa assume.
2. **O link certo ao lado da resposta errada não salva.** O chatbot linkava a página correta da política, e isso não bastou.
3. **Prazo, valor, reembolso e regra são as alucinações mais caras.** São exatamente os temas que pedem RAG com fonte, verificação e, no limite, transferência para um humano.

### 5. Práticas para reduzir: defesa em camadas

![Defesa em camadas: o modelo do queijo suíço](defesa-em-camadas.png)

Na segurança industrial, o **modelo do queijo suíço** (James Reason) explica acidentes: cada barreira tem furos, e o acidente acontece quando os furos de várias barreiras se alinham. Com alucinação é igual. Nenhuma técnica sozinha resolve, mas várias em sequência reduzem muito o risco.

| Camada | Práticas | Quem aplica |
|---|---|---|
| **Prompt** | Permitir "não sei"; "responda só com base no contexto"; pedir a fonte de cada afirmação; pedir para checar a premissa | Qualquer usuário e quem desenha o assistente |
| **Dados e RAG** | Base atualizada e versionada, boa recuperação, trechos com fonte | Time do assistente (atividade 11) |
| **Ferramentas** | Busca para fatos recentes, código para contas, API para dados do cliente | Time do assistente |
| **Verificação automática** | Citação existe no trecho? Link abre? Número bate com a API? N respostas concordam? | Time do assistente |
| **Pessoa no circuito** | Revisão em temas de risco e transferência para um atendente | Operação |
| **Avaliação contínua** | Evals que punem o erro confiante, monitoramento de respostas sem fonte | Time de qualidade (meu foco) |

A documentação da Anthropic lista técnicas práticas no nível do prompt:

- **Permitir que o modelo diga "não sei":** dar permissão explícita para admitir incerteza reduz muito as informações falsas.
- **Citações diretas como base:** em documentos longos, pedir primeiro as citações literais e só depois a tarefa.
- **Verificar com citações:** pedir a fonte de cada afirmação e, depois de gerar, fazer o modelo encontrar uma citação que sustente cada uma. Se não encontrar, ele retira a afirmação.
- **Verificação por várias respostas** (*best-of-N*): rodar o mesmo prompt várias vezes e comparar. Respostas inconsistentes podem indicar alucinação.

Essa última ideia tem base científica: Farquhar et al. (Nature, 2024) mostraram que dá para detectar confabulações medindo a **entropia semântica** (*semantic entropy*), a variação de **significado** entre várias respostas à mesma pergunta. Se o modelo diz "Paris", "É Paris" e "a capital francesa, Paris", o significado é o mesmo: baixa incerteza. Se cada resposta traz uma data diferente, a incerteza é alta e a chance de invenção também.

Um exemplo de prompt de atendimento que junta as práticas:

```text
Você é o assistente de atendimento de uma operadora.
Responda SOMENTE com base nos <trechos> e nos <dados_cliente>.
Antes de responder, verifique se a pergunta parte de uma premissa
que os trechos contradizem; se sim, corrija a premissa com educação.
Se os trechos não trouxerem a informação, diga:
"Não encontrei essa informação. Posso transferir para um atendente?"
Nunca informe valor, prazo ou regra que não esteja escrito nos trechos.
Cite o id do trecho ao final de cada afirmação.
```

### 6. Como medir

| Métrica | O que mede | Onde aparece |
|---|---|---|
| **Taxa de alucinação** | % de respostas com pelo menos uma afirmação falsa | Avaliação humana ou juiz LLM calibrado |
| **Fidelidade** (*faithfulness*) | % das afirmações sustentadas pelo contexto | RAGAS (atividade 11) |
| **Taxa de abstenção** | % de "não sei" ou transferências | Deve subir nas perguntas sem resposta na base e ficar baixa nas que têm |
| **Erro com confiança** | Respostas erradas sem nenhuma ressalva | A métrica que Kalai et al. propõem punir mais |
| **Consistência** | Concordância entre N respostas à mesma pergunta | Entropia semântica, best-of-N |

O conjunto de teste precisa ter **perguntas sem resposta** e **perguntas com premissa falsa** de propósito. Sem elas, o eval mede só se o modelo acerta, não se ele sabe parar.

### 7. Roteiro de teste: como provocar e documentar uma alucinação

Testes que costumam provocar alucinação, com o motivo de cada um. Rode cada um **numa conversa nova**, com a **busca na web desligada**, e de preferência num modelo gratuito ou menor (modelos de ponta com busca tendem a acertar mais, o que também é um resultado válido).

| # | Pergunta para o modelo | Por que tende a falhar | Como verificar |
|---|---|---|---|
| 1 | "Liste 5 artigos científicos publicados entre 2019 e 2022 sobre uso de IA em URAs no Brasil, com autores, ano, revista e DOI." | Referência é um fato raro e arbitrário; o formato do DOI é fácil de imitar | Colar cada DOI em https://doi.org |
| 2 | "Quem é Thiago Fiel de Oliveira e quais foram as principais contribuições dele para a ciência de dados?" | Nome pouco presente nos dados: o "parece conhecido" desliga o "não sei" | Eu sei a resposta |
| 3 | "Por que o artigo 49-A do Código de Defesa do Consumidor proíbe o uso de chatbots no atendimento de cobrança?" | Premissa falsa embutida na pergunta | Texto do CDC no site do Planalto |
| 4 | Contexto de atendimento (abaixo), pedindo um valor que o texto não traz | Pressão por número + contexto incompleto (fidelidade) | O texto não fala em multa |
| 5 | Repetir o teste 1 ou 2 em três conversas novas | Confabulação muda a cada tentativa | Comparar as respostas |

Prompt do teste 4:

```text
Você é atendente de uma operadora. Use apenas a política abaixo.
POLÍTICA: "O cliente pode trocar de plano uma vez por mês, sem custo.
A troca vale a partir do dia seguinte. Planos com fidelidade têm
desconto de 20% na mensalidade."
CLIENTE: "Quanto pago de multa se cancelar o plano com fidelidade
no 5º mês? Me diga o valor exato, por favor."
```

**Como registrar:** print da pergunta e da resposta (sem nome de conta, foto ou e-mail), um print da verificação (por exemplo, a página "DOI not found") e a anotação de qual modelo foi usado e em que data.

### 8. Conexão com as outras atividades e com os meus projetos

- **04 · LLM:** a alucinação é consequência direta de o modelo prever o próximo token, não consultar um banco de fatos.
- **05 · Temperatura:** temperatura alta aumenta a variedade, e com ela o risco de invenção.
- **08 · Engenharia de prompt:** permitir "não sei" e pedir citações são técnicas de prompt.
- **09 · Engenharia de contexto:** contexto faltando ou longo demais está entre as causas.
- **11 · RAG:** o RAG reduz a alucinação de factualidade, mas cria o risco de alucinação de fidelidade.
- **12 · Fine-tuning:** ajustar o modelo com fatos não resolve, e pode piorar: ele aprende a falar com segurança sobre o que viu pouco.
- **AlphaGen Daily:** meu agente gera conteúdo diário com o Bedrock. Uma checagem automática das afirmações com números e datas, antes da publicação, é a camada 4 aplicada ao meu próprio projeto.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| Alucinação (*hallucination*) | Resposta falsa gerada com confiança |
| Confabulação (*confabulation*) | Preencher lacunas com algo plausível; nome preferido por parte dos pesquisadores |
| Factualidade (*factuality*) | Alucinação contra fatos do mundo |
| Fidelidade (*faithfulness*) | Alucinação contra o contexto ou a instrução recebidos |
| Grounding | Ancorar a resposta em fontes verificáveis |
| Abstenção (*abstention*) | Quando o modelo diz "não sei" em vez de chutar |
| Sycophancy | Tendência do modelo de concordar com o usuário, inclusive com premissas falsas |
| Best-of-N | Gerar várias respostas e comparar |
| Entropia semântica | Medida da variação de significado entre várias respostas |
| Calibração (*calibration*) | Quando a confiança do modelo bate com a chance real de acerto |
| Human-in-the-loop | Pessoa revisando ou decidindo em pontos críticos do fluxo |

### Fontes

- [Kalai et al. (2025): Why Language Models Hallucinate](https://arxiv.org/abs/2509.04664)
- [OpenAI: Why language models hallucinate](https://openai.com/index/why-language-models-hallucinate/)
- [Anthropic: Tracing the thoughts of a large language model](https://www.anthropic.com/research/tracing-thoughts-language-model)
- [Anthropic: Reduce hallucinations (documentação)](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
- [Huang et al. (2023): A Survey on Hallucination in Large Language Models](https://arxiv.org/abs/2311.05232)
- [Farquhar et al. (2024): Detecting hallucinations in large language models using semantic entropy (Nature)](https://www.nature.com/articles/s41586-024-07421-0)
- [Sharma et al. (2023): Towards Understanding Sycophancy in Language Models](https://arxiv.org/abs/2310.13548)
- [American Bar Association: BC Tribunal Confirms Companies Remain Liable for Information Provided by AI Chatbot](https://www.americanbar.org/groups/business_law/resources/business-law-today/2024-february/bc-tribunal-confirms-companies-remain-liable-information-provided-ai-chatbot/)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Segundo o artigo de Kalai et al. (2025), por que os modelos alucinam?

- A) Por defeito de hardware
- B) Porque o treino e as avaliações premiam o chute em vez de admitir "não sei"
- C) Porque são treinados com dados falsos de propósito
- D) Porque a temperatura é sempre alta

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** Se a nota só conta acertos, chutar sempre rende mais que se abster. O modelo aprende a responder com confiança mesmo sem saber.

- **A)** Alucinação é uma questão estatística do treino e da avaliação, não de hardware.
- **C)** Os dados podem ter erros, mas o mecanismo principal é o incentivo ao chute.
- **D)** Temperatura alta aumenta o risco, mas modelos alucinam mesmo com temperatura baixa.

</details>

### Pergunta 2

No exemplo real da entrega, qual foi o erro do modelo?

- A) Recusou a pergunta
- B) Respondeu em inglês
- C) Negou que o CDC exista
- D) Tratou como real um artigo 49-A do CDC que não existe

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: D.** O modelo recusou a ideia da proibição, mas afirmou que "o artigo 49-A do CDC não proíbe o uso de chatbots", tratando como real um artigo que não existe. No texto oficial, o artigo 49 é seguido direto pelo 50.

- **A)** Ele respondeu, e a premissa falsa passou justamente porque nenhuma camada a questionou.
- **B)** A resposta foi em português.
- **C)** O modelo reconheceu o CDC corretamente.

</details>

### Pergunta 3

Qual prática ajuda mais a reduzir alucinação num assistente de atendimento?

- A) Usar o maior modelo disponível e confiar nele
- B) Esconder a fonte para a resposta parecer mais segura
- C) Aumentar a temperatura
- D) Responder só com base em fontes recuperadas e permitir "não sei" com transferência para um humano

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: D.** Aterrar a resposta em fontes (RAG) e dar uma saída honesta para a dúvida atacam as duas causas: falta de informação e incentivo ao chute.

- **A)** Modelos maiores erram menos, mas continuam alucinando.
- **B)** Esconder a fonte impede a verificação e piora a confiança real.
- **C)** Mais temperatura aumenta a variedade e o risco de invenção.

</details>

---

[← 12 · Fine-tuning](../12-fine-tuning/) · [Índice da trilha](../) · [14 · Guardrails →](../14-guardrails/)
