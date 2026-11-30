# 04 · LLM: o que é e como funciona

Resumo explicando LLM para um colega de outra área, mais três limitações do modelo. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

### O que é um LLM

Um LLM (como ChatGPT ou Claude) é uma IA treinada com bilhões de textos da internet, livros e códigos. No treino, ele aprende tentando adivinhar a próxima palavra de uma frase; a cada erro, ele ajusta seus parâmetros até dominar os padrões da nossa linguagem.

Quando você faz uma pergunta, ele não "pensa" como um humano: ele calcula e monta a resposta palavra por palavra, escolhendo sempre a continuação mais provável. É como o corretor automático do celular, só que incrivelmente avançado por ter lido quase tudo na internet. Depois, ele ainda passa por um ajuste fino com avaliações humanas para aprender a ser útil, seguro e seguir instruções.

### Limitações do modelo

1. **Alucinação:** como ele busca o texto mais provável e não necessariamente o verdadeiro, pode inventar dados, datas e regras com total convicção.
2. **Conhecimento congelado (data de corte):** ele só sabe o que estava nos dados até o fim do seu treino. Fatos recentes ou dados internos da empresa exigem integração externa (como RAG).
3. **Viés dos dados:** ele aprende com textos humanos, então pode reproduzir preconceitos, estereótipos ou visões parciais presentes na internet.

---

## Material de estudo

### 1. O problema que o LLM resolve

Antes dos LLMs, cada tarefa de linguagem precisava de um modelo próprio: um classificador de intenção, um extrator de dados, um tradutor, um modelo de sentimento. Cada um com o seu conjunto de dados rotulados, o seu treino e a sua manutenção. Um assistente de atendimento era uma colcha de retalhos de modelos pequenos e de regras.

O LLM mudou isso: **um único modelo generalista** que faz todas essas tarefas, guiado por instruções em linguagem natural (o prompt). Em vez de treinar um modelo novo para cada tarefa, a gente descreve a tarefa. É o que torna possível a engenharia de prompt (atividade 08), o RAG (atividade 11) e os agentes (atividade 15).

O "L" de *Large* se refere ao número de **parâmetros**: os números ajustados durante o treino, que guardam tudo o que o modelo aprendeu. Os modelos atuais têm de bilhões a trilhões de parâmetros.

### 2. Como um LLM é treinado

![Como um LLM é treinado: pré-treino, ajuste por instruções e alinhamento](como-um-llm-e-treinado.png)

| Fase | O que o modelo aprende | Dados | Resultado |
|---|---|---|---|
| **Pré-treino** (*pre-training*) | Prever o próximo token | Trilhões de tokens de texto | Modelo base: completa texto, mas não conversa |
| **Ajuste por instruções** (*SFT*) | Imitar respostas boas | Milhares de pares pergunta → resposta | Segue instruções e responde no formato de conversa |
| **Alinhamento por preferência** (*RLHF* e variações) | Preferir a resposta melhor | Comparações feitas por pessoas (ou por IA) | Respostas mais úteis, honestas e seguras |

O pré-treino dá o **conhecimento**. As duas fases seguintes ensinam a **usar** esse conhecimento do jeito que as pessoas esperam. O trabalho que popularizou esse caminho foi o InstructGPT (Ouyang et al., 2022): os autores primeiro ajustaram o GPT-3 com demonstrações escritas por pessoas e depois com aprendizado por reforço a partir de comparações entre respostas. O resultado mais citado: nas avaliações humanas, as respostas do InstructGPT de 1,3 bilhão de parâmetros foram preferidas às do GPT-3 de 175 bilhões, apesar de ele ter 100 vezes menos parâmetros.

**Analogia:** o pré-treino é o ciclo básico da faculdade de engenharia (muita teoria de tudo); o SFT é o estágio, copiando o jeito de quem já sabe; o alinhamento é a avaliação de desempenho, com feedback sobre o que ficou melhor ou pior.

### 3. Como um LLM gera uma resposta

![Do texto ao próximo token: tokens, embeddings, Transformer, probabilidades e sorteio](do-texto-ao-proximo-token.png)

1. **Tokens:** o texto é quebrado em pedaços com um número cada (atividade 05).
2. **Embeddings:** cada token vira um vetor de significado (atividade 10).
3. **Camadas Transformer:** dezenas de camadas em sequência. Em cada uma, o mecanismo de **atenção** (*attention*) deixa cada token "olhar" os outros e ajustar o próprio significado. É assim que o modelo entende que "ela", em "o cliente pagou a fatura, mas ela continua em aberto", se refere à fatura, e não ao cliente.
4. **Probabilidades:** no fim, o modelo dá uma nota para cada token possível do vocabulário.
5. **Sorteio:** um token é escolhido, guiado pela temperatura (atividade 05).
6. **Repete:** o token escolhido entra no texto e tudo roda de novo. Esse laço se chama **geração autorregressiva**.

O Transformer foi apresentado em 2017 no artigo *Attention Is All You Need* (Vaswani et al.), e é a arquitetura por trás de praticamente todos os LLMs atuais. A grande sacada foi substituir o processamento palavra por palavra das redes anteriores pela atenção, que olha a frase inteira de uma vez e pode ser treinada em paralelo, em GPUs.

### 4. Na prática: um "LLM de brinquedo" em Python

Este código **foi executado** e a saída abaixo é real. Ele aprende, contando, qual palavra costuma vir depois de outra num corpus minúsculo de frases de atendimento, e depois gera texto palavra por palavra. É a mesma tarefa de um LLM (prever o próximo token), só que sem rede neural e olhando **apenas a última palavra**.

```python
import math
import random
from collections import Counter, defaultdict

# 1. "Pré-treino": um corpus minúsculo de frases de atendimento
corpus = """
a fatura vence no dia dez .
a fatura vence no dia quinze .
a fatura chegou com valor errado .
a fatura chegou atrasada .
o pedido chegou atrasado .
o pedido foi enviado ontem .
o pedido foi cancelado .
a internet caiu ontem .
a internet está lenta .
""".split()

# 2. Conta quantas vezes cada palavra veio depois de cada palavra
proximas = defaultdict(Counter)
for atual, seguinte in zip(corpus, corpus[1:]):
    proximas[atual][seguinte] += 1


def probabilidades(palavra, temperatura=1.0):
    """Transforma contagens em probabilidades, aplicando a temperatura."""
    contagens = proximas[palavra]
    # log das contagens faz o papel dos "logits" de um modelo de verdade
    logits = {p: math.log(c) / temperatura for p, c in contagens.items()}
    maior = max(logits.values())
    exps = {p: math.exp(v - maior) for p, v in logits.items()}
    total = sum(exps.values())
    return {p: v / total for p, v in sorted(exps.items(), key=lambda x: -x[1])}


def gerar(inicio, n=6, temperatura=1.0, semente=7):
    """Gera texto palavra por palavra: sempre sorteia a próxima e repete."""
    random.seed(semente)
    texto = inicio.split()
    for _ in range(n):
        probs = probabilidades(texto[-1], temperatura)
        if not probs:
            break
        proxima = random.choices(list(probs), weights=list(probs.values()))[0]
        texto.append(proxima)
        if proxima == ".":
            break
    return " ".join(texto)


print("Depois de 'fatura':", {p: round(v, 2) for p, v in probabilidades("fatura").items()})
print("Depois de 'chegou':", {p: round(v, 2) for p, v in probabilidades("chegou").items()})
print()
for inicio, semente in [("o pedido", 2), ("a fatura", 1), ("a fatura", 2)]:
    print("Geração:", gerar(inicio, semente=semente))
```

**Saída:**

```text
Depois de 'fatura': {'vence': 0.5, 'chegou': 0.5}
Depois de 'chegou': {'com': 0.33, 'atrasada': 0.33, 'atrasado': 0.33}

Geração: o pedido chegou atrasado .
Geração: a fatura vence no dia dez .
Geração: a fatura chegou atrasado .
```

**O que a última linha ensina:** "a fatura chegou atrasado" está errado, porque o modelo de brinquedo só olha a palavra anterior ("chegou") e não lembra que o sujeito era "fatura", feminino. Depois de "chegou", "atrasada" e "atrasado" têm a mesma chance. Um LLM de verdade não erra isso porque a **atenção** olha a frase inteira: ao decidir entre "atrasada" e "atrasado", ele dá peso a "fatura". Esse é, em miniatura, o salto dos modelos antigos para o Transformer.

### 5. As limitações e onde a trilha trata cada uma

| Limitação | Por que acontece | Como se contorna | Atividade |
|---|---|---|---|
| Alucinação | Gera o texto mais provável, não o verdadeiro | RAG, permitir "não sei", verificação, guardrails | 11, 13, 14 |
| Data de corte | O conhecimento fica congelado no pré-treino | RAG e ferramentas de busca | 11, 15 |
| Não conhece a empresa | Nunca viu os documentos internos | RAG | 11 |
| Viés | Aprende com textos humanos | Avaliação, guardrails, revisão humana | 13, 14 |
| Janela limitada | Só lê uma quantidade fixa de tokens por vez | Curadoria do contexto, resumo, memória externa | 05, 09 |
| Contas e letras | Vê pedaços de texto, não dígitos e letras | Ferramentas (calculadora, código) | 05, 15 |
| Não age no mundo | Só gera texto | Agentes com ferramentas e MCP | 15 |
| Custo e latência | Bilhões de parâmetros a cada token gerado | Modelos menores (SLM), cache, prompts curtos | 06 |
| Não lembra de conversas | Cada chamada é independente | O app reenvia o histórico ou guarda memória | 05, 09 |

### 6. Concepções erradas que aparecem em reunião

- **"O modelo pesquisa na internet."** Só se o app der a ele uma ferramenta de busca. Sem ela, responde de memória (atividade 15).
- **"Ele lembra do que conversamos ontem."** O modelo não guarda nada entre chamadas. Quem "lembra" é o app, que reenvia o histórico ou guarda uma memória fora do modelo.
- **"Maior é sempre melhor."** O InstructGPT mostrou o contrário, e os SLMs (atividade 06) fazem tarefas estreitas tão bem quanto modelos grandes, com custo menor.
- **"Temperatura 0 dá a resposta certa."** Dá a resposta mais provável, de forma mais repetível. Mais provável não é o mesmo que verdadeira.
- **"Se ele escreve com segurança, ele sabe."** O tom não muda quando o modelo não sabe (atividade 13).

### 7. Como escolher e avaliar um LLM

| Critério | O que olhar |
|---|---|
| Qualidade na **sua** tarefa | Um conjunto de testes com casos reais do produto (evals, atividade 08). Benchmarks públicos ajudam a filtrar, mas não substituem |
| Português | Testar com o vocabulário, as gírias e os erros de digitação reais do público |
| Custo | Preço por milhão de tokens de entrada e de saída, multiplicado pelo volume esperado |
| Latência | Tempo até o primeiro token e tempo total. Na URA, isso pesa muito |
| Janela de contexto | Se cabe o que o caso de uso precisa (atividade 05) |
| Dados e conformidade | Onde os dados são processados, retenção, LGPD |

### 8. Conexão com as outras atividades e com os meus projetos

- **03 · Hierarquia:** o LLM é IA Generativa, que é Deep Learning, que é Machine Learning, que é IA.
- **05 · Tokens e temperatura:** os passos 1 e 5 do diagrama da seção 3.
- **06 · SLM:** o mesmo mecanismo, em escala menor e especializada.
- **10 · Embeddings:** o passo 2 do diagrama.
- **12 · Fine-tuning:** continuar o treino do modelo com dados próprios, como nas fases 2 e 3.
- **AlphaGen Daily:** meu agente serverless usa um LLM pelo Amazon Bedrock. Entender o que é custo por token e o que é data de corte mudou como eu escrevo os prompts dele.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| LLM (*Large Language Model*) | Modelo de linguagem de grande porte, treinado para prever o próximo token |
| Parâmetros | Os números ajustados no treino, que guardam o que o modelo aprendeu |
| Pré-treino (*pre-training*) | Treino inicial em grande volume de texto, prevendo o próximo token |
| Modelo base (*base model*) | O modelo depois do pré-treino, antes de aprender a conversar |
| SFT (*supervised fine-tuning*) | Ajuste com exemplos de resposta ideal |
| RLHF | Aprendizado por reforço a partir de preferências humanas |
| Transformer | A arquitetura de rede neural por trás dos LLMs atuais |
| Atenção (*attention*) | Mecanismo que deixa cada token considerar os outros tokens do texto |
| Geração autorregressiva | Gerar um token por vez, usando os anteriores como entrada |
| Inferência (*inference*) | Usar o modelo já treinado para gerar uma resposta |
| Data de corte (*knowledge cutoff*) | Até quando vão os dados do pré-treino |
| Logits | As notas brutas que o modelo dá a cada token antes de virar probabilidade |

### Fontes

- [Vaswani et al. (2017): Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- [Ouyang et al. (2022): Training language models to follow instructions with human feedback (InstructGPT)](https://arxiv.org/abs/2203.02155)
- [OpenAI: Aligning language models to follow instructions](https://openai.com/index/instruction-following/)
- [Anthropic: Glossário (Claude Platform Docs)](https://platform.claude.com/docs/en/about-claude/glossary)
- [Jay Alammar: The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

O que um LLM faz, no nível mais básico, a cada passo da geração?

- A) Escreve a frase inteira de uma vez e depois revisa
- B) Consulta a internet para confirmar a informação
- C) Busca a resposta pronta num banco de dados
- D) Calcula a probabilidade de cada token possível e escolhe o próximo

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: D.** O LLM gera um token por vez: dá uma nota a cada token do vocabulário, transforma as notas em probabilidades e escolhe o próximo.

- **A)** A geração é sequencial, token a token. Cada token novo entra como contexto para o seguinte.
- **B)** Sozinho, o LLM não acessa nada externo. Busca na internet é uma ferramenta que a aplicação oferece (atividade 15).
- **C)** O modelo não guarda respostas prontas. O que ele guarda são pesos aprendidos no treino.

</details>

### Pergunta 2

No InstructGPT, um modelo de 1,3 bilhão de parâmetros foi preferido pelas pessoas a um GPT-3 de 175 bilhões. O que explica isso?

- A) O modelo menor usava RAG
- B) O modelo maior tinha um erro de configuração
- C) O modelo menor tinha dados mais recentes
- D) O modelo menor passou por ajuste com instruções e feedback humano (SFT e RLHF)

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: D.** O pré-treino ensina a continuar texto; o ajuste com instruções e preferência humana ensina a ser útil. Esse segundo passo pesou mais que o tamanho.

- **A)** O InstructGPT não usava RAG. O ganho veio do ajuste, não de busca externa.
- **B)** O GPT-3 funcionava como projetado: ele só não tinha sido ajustado para seguir instruções.
- **C)** A diferença não estava nos dados de pré-treino, e sim no que foi feito depois dele.

</details>

### Pergunta 3

Qual é o papel do mecanismo de atenção no Transformer?

- A) Reduzir o tamanho do modelo
- B) Impedir que o modelo alucine
- C) Deixar cada token considerar os outros tokens do contexto ao formar seu significado
- D) Guardar a memória entre uma conversa e outra

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** A atenção permite que, em "o banco estava cheio", a palavra "banco" seja interpretada pelas palavras ao redor.

- **A)** A atenção não comprime o modelo. Compressão é assunto de destilação e quantização (atividade 06).
- **B)** A atenção não verifica fatos. Alucinação continua possível (atividade 13).
- **D)** O modelo não tem memória entre chamadas. A atenção atua só dentro da janela de contexto da chamada atual.

</details>

---

[← 03 · IA, Machine Learning, Deep Learning e IA Generativa](../03-ia-ml-dl-ia-generativa/) · [Índice da trilha](../) · [05 · Tokens, janela de contexto e temperatura →](../05-tokens-janela-de-contexto-e-temperatura/)
