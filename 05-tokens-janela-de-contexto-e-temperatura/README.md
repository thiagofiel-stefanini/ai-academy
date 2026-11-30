# 05 · Tokens, janela de contexto e temperatura

Definição de token, janela de contexto e temperatura em uma frase cada, mais um exemplo do que acontece quando a conversa ultrapassa a janela. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

### Definições

| Conceito | Definição |
|----------|-----------|
| **Token** | É o pedacinho de texto que o modelo realmente lê e gera, que pode ser uma palavra inteira, parte de uma palavra ou até um sinal de pontuação, e é por ele que se mede o tamanho (e o custo) de cada pergunta e resposta. |
| **Janela de contexto** | É o limite de tokens que o modelo consegue considerar de uma vez numa chamada, somando instruções, histórico da conversa, documentos e a própria resposta, funcionando como a "memória de trabalho" dele, já que entre uma chamada e outra ele não guarda nada. |
| **Temperatura** | É o ajuste que controla o quanto o modelo arrisca na hora de escolher o próximo token: baixa deixa as respostas mais previsíveis e consistentes, alta deixa mais variadas e criativas (e com mais chance de erro). |

### Quando a conversa passa da janela

Imagine um chatbot de atendimento em que o cliente informa o número do pedido logo no começo e depois passa um bom tempo conversando sobre outros assuntos. Como o modelo não tem memória, o sistema reenvia toda a conversa a cada mensagem. Quando o histórico passa do tamanho da janela, as mensagens mais antigas precisam ser cortadas, ou a chamada simplesmente dá erro. Aí o cliente pergunta "e o meu pedido, como está?" e o bot não sabe mais de que pedido se trata, porque essa informação saiu da janela.

Por isso, em produção, é preciso guardar os dados importantes fora do modelo (por exemplo, num banco) e reenviá-los sempre que forem necessários.

---

## Material de estudo

### 1. Por que tokens existem

O modelo não lê letras nem palavras: ele trabalha com um **vocabulário fixo** de pedaços de texto, em geral entre algumas dezenas e algumas centenas de milhares. Cada pedaço é um token, com um número (id).

Por que não usar palavras inteiras? Porque o vocabulário ficaria infinito (todo nome próprio, toda conjugação, todo erro de digitação). E por que não letras? Porque as sequências ficariam longas demais. A solução usada hoje fica no meio: **subpalavras** (*subword tokenization*). Palavras comuns viram um token só; palavras raras se quebram em pedaços conhecidos. O método mais usado, o BPE (*Byte Pair Encoding*), começa com caracteres e vai juntando os pares que mais aparecem juntos no texto de treino, até chegar ao tamanho de vocabulário desejado (Sennrich et al., 2016).

Consequência prática: **quem decide os pedaços é o texto de treino do tokenizer.** Como ele tem muito mais inglês, o inglês fica mais "barato".

### 2. Tokens na prática

![Como um texto vira tokens: português x inglês, palavras longas e valores](texto-em-tokens.png)

Contei os tokens de verdade com o tokenizer **o200k_base** (o da família GPT-4o):

| Frase | Tokens |
|---|---|
| "Quero a segunda via da minha fatura de novembro." | **12** |
| "I want a copy of my November invoice." | **9** |
| "O cliente informou que a internet está instável desde ontem à noite." | **14** |
| "The customer reported that the internet has been unstable since last night." | **13** |

Nesses exemplos, a mesma ideia em português gastou de 8% a 33% mais tokens. O estudo de Petrov et al. (2023), apresentado na NeurIPS, mostrou que essa diferença aparece já na tokenização, antes de o modelo entrar em ação, e que o mesmo texto traduzido para línguas diferentes pode ter tamanhos de tokenização até 15 vezes diferentes em alguns casos. Os autores apontam três efeitos: custo maior, mais latência e menos conteúdo cabendo na janela de contexto.

**Como contar tokens em Python** (o mesmo tokenizer que usei acima; a contagem da tabela foi feita com a biblioteca `gpt-tokenizer`, que traz o mesmo o200k_base):

```python
import tiktoken

tokenizer = tiktoken.get_encoding("o200k_base")
frase = "Quero a segunda via da minha fatura de novembro."
ids = tokenizer.encode(frase)
print(len(ids), [tokenizer.decode([i]) for i in ids])
# 12 ['Qu', 'ero', ' a', ' segunda', ' via', ' da', ' minha', ' f', 'atura', ' de', ' novembro', '.']
```

Cada fornecedor tem o seu tokenizer, e a mesma frase dá números diferentes em modelos diferentes. Para os modelos Claude, por exemplo, a contagem exata é feita pela própria API, com o endpoint de contagem de tokens. Ao trocar de modelo, refaça as estimativas de custo.

### 3. A janela de contexto como orçamento

![A janela de contexto é um orçamento que o histórico vai consumindo](orcamento-da-janela.png)

Pela documentação da Anthropic, a janela de contexto guarda o histórico da conversa **mais a nova resposta** que o modelo vai gerar. Ou seja, a resposta também consome a janela, e é preciso reservar espaço para ela (o parâmetro `max_tokens`). Hoje, os modelos mais recentes da Anthropic têm janela de 1 milhão de tokens, e um único pedido pode gerar até 128 mil tokens de saída.

Mas **janela grande não resolve tudo**:

- **Custo:** o modelo não tem memória, então tudo é reenviado a cada mensagem. Um histórico de 50 mil tokens é pago 50 mil vezes por mensagem nova (o cache de prompt ajuda, mas não zera).
- **Latência:** mais tokens de entrada, mais tempo até a primeira palavra da resposta.
- **Qualidade:** o modelo usa pior o que está no meio de contextos longos (*lost in the middle*), e a precisão cai conforme o contexto cresce (atividade 09).

As quatro estratégias do diagrama (cortar, resumir, memória externa e RAG) se combinam. Num assistente de atendimento, o padrão é: dados-chave do cliente sempre na memória externa, histórico recente completo, histórico antigo resumido e documentos buscados sob demanda.

### 4. Temperatura: o que acontece por dentro

![O que a temperatura faz com a escolha do próximo token](temperatura.png)

O modelo dá uma nota (*logit*) para cada token possível. A função **softmax** transforma essas notas em probabilidades, e a temperatura entra **dividindo as notas antes do softmax**:

- **Temperatura menor que 1** aumenta a diferença entre as notas: o favorito fica ainda mais favorito.
- **Temperatura maior que 1** diminui a diferença: as opções ficam mais parecidas, e as fracas ganham chance.

Código **executado**, com a saída real:

```python
import numpy as np

# Notas (logits) ilustrativas para completar: "O status do seu pedido é ..."
candidatos = ["enviado", "aprovado", "entregue", "pendente", "cancelado", "laranja"]
logits = np.array([3.2, 2.6, 2.1, 1.7, 1.0, -2.0])


def softmax(z, temperatura):
    z = z / temperatura
    z = z - z.max()          # estabilidade numérica
    e = np.exp(z)
    return e / e.sum()


for t in (0.2, 0.7, 1.0, 1.5):
    p = softmax(logits, t)
    print(f"T={t:<4}", "  ".join(f"{c}={v:.2f}" for c, v in zip(candidatos, p)))
```

```text
T=0.2  enviado=0.95  aprovado=0.05  entregue=0.00  pendente=0.00  cancelado=0.00  laranja=0.00
T=0.7  enviado=0.56  aprovado=0.24  entregue=0.12  pendente=0.07  cancelado=0.02  laranja=0.00
T=1.0  enviado=0.45  aprovado=0.25  entregue=0.15  pendente=0.10  cancelado=0.05  laranja=0.00
T=1.5  enviado=0.36  aprovado=0.24  entregue=0.17  pendente=0.13  cancelado=0.08  laranja=0.01
```

Com temperatura 0,2, "enviado" sai 95% das vezes. Com 1,5, sai só 36%, e até "laranja", sem sentido nenhum, passa a ter 1% de chance. Em milhares de atendimentos por dia, 1% é muita resposta estranha.

Outro controle comum é o **top-p** (*nucleus sampling*, Holtzman et al., 2019): em vez de sortear entre todos os tokens, sorteia só entre os mais prováveis que, somados, chegam a uma probabilidade p (por exemplo, 90%). Ele corta a "cauda" de opções absurdas. Em geral, ajusta-se a temperatura **ou** o top-p, não os dois ao mesmo tempo.

### 5. Tokens também são custo

O preço dos modelos é cobrado por milhão de tokens, e **saída costuma custar bem mais que entrada**. A conta de um atendimento é:

```text
custo por conversa = (tokens de entrada × preço de entrada) + (tokens de saída × preço de saída)
```

E os tokens de entrada **acumulam** a cada mensagem, porque o histórico é reenviado. Uma conversa de 10 trocas não custa 10 vezes uma mensagem: custa bem mais, porque a décima mensagem carrega as nove anteriores. É por isso que resumir o histórico e usar cache de prompt fazem tanta diferença no custo de um assistente em produção.

### 6. Armadilhas e boas práticas

- **Estimar por palavras.** Contar palavras e multiplicar por um fator dá um chute. Conte com o tokenizer do modelo.
- **Esquecer a reserva da resposta.** Se a entrada ocupa a janela inteira, não sobra espaço para responder.
- **Histórico sem limite.** O custo cresce a cada mensagem e a qualidade cai. Defina quando resumir.
- **Temperatura alta no atendimento.** Valor, prazo e regra pedem temperatura baixa.
- **Trocar de modelo e manter as estimativas.** Outro tokenizer, outra contagem, outro custo.
- **Pedir para o modelo contar letras ou fazer conta.** Ele vê pedaços, não caracteres. Use uma ferramenta.

### 7. Como medir

| Métrica | Para que serve |
|---|---|
| Tokens por conversa (média e percentil 95) | Prever custo e encontrar conversas fora da curva |
| % de conversas perto do limite da janela | Saber quando a estratégia de resumo precisa entrar |
| Custo por atendimento resolvido | Comparar modelos e versões do prompt pelo que importa |
| Consistência entre execuções | Rodar a mesma entrada várias vezes e ver se a resposta muda (efeito da temperatura) |
| Tempo até o primeiro token | Latência percebida pelo cliente, crítica na URA |

### 8. Conexão com as outras atividades e com os meus projetos

- **04 · LLM:** o token é a unidade em que o modelo lê e gera; a temperatura entra no último passo da geração.
- **09 · Engenharia de contexto:** é a disciplina de decidir o que entra no orçamento da janela.
- **10 · Embeddings:** cada token vira um vetor logo na entrada do modelo.
- **11 · RAG:** buscar só o trecho necessário é a forma mais eficiente de usar a janela.
- **13 · Alucinações:** temperatura alta aumenta a variedade e, com ela, o risco de invenção.
- **UrbanIQ e meus projetos de dados:** a lógica de "orçamento" é a mesma de dimensionar um pipeline: medir o volume, prever o pico e decidir o que guardar e o que descartar.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| Token | Pedaço de texto que o modelo lê e gera; unidade de tamanho e de custo |
| Tokenizer | O componente que quebra o texto em tokens e converte em números |
| BPE (*Byte Pair Encoding*) | Método de tokenização que junta os pares de símbolos mais frequentes |
| Vocabulário | O conjunto fixo de tokens que o modelo conhece |
| Janela de contexto (*context window*) | O máximo de tokens que o modelo considera numa chamada, entrada mais saída |
| max_tokens | O limite de tokens que a resposta pode ter |
| Logits | As notas brutas que o modelo dá a cada token possível |
| Softmax | A função que transforma notas em probabilidades |
| Temperatura | O divisor das notas antes do softmax: controla o quanto a escolha arrisca |
| Top-p (*nucleus sampling*) | Sorteio só entre os tokens mais prováveis até somar p |
| Cache de prompt (*prompt caching*) | Reaproveitar a parte repetida do prompt para pagar e esperar menos |
| Compaction | Resumir o histórico antigo para liberar espaço na janela |

### Fontes

- [Petrov et al. (2023): Language Model Tokenizers Introduce Unfairness Between Languages](https://arxiv.org/abs/2305.15425)
- [Sennrich et al. (2016): Neural Machine Translation of Rare Words with Subword Units (BPE)](https://arxiv.org/abs/1508.07909)
- [Holtzman et al. (2019): The Curious Case of Neural Text Degeneration (top-p)](https://arxiv.org/abs/1904.09751)
- [Anthropic: Context windows (Claude Platform Docs)](https://platform.claude.com/docs/en/build-with-claude/context-windows)
- [Anthropic: Token counting (Claude Platform Docs)](https://platform.claude.com/docs/en/build-with-claude/token-counting)
- [OpenAI: tiktoken](https://github.com/openai/tiktoken)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Por que a mesma frase costuma gastar mais tokens em português do que em inglês?

- A) Porque os acentos são cobrados à parte
- B) Porque o português tem mais palavras por frase
- C) Porque os tokenizers foram treinados com mais texto em inglês e quebram o português em mais pedaços
- D) Porque o modelo traduz para o inglês antes de responder

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** O vocabulário de tokens é montado a partir dos textos de treino, que são majoritariamente em inglês. Palavras em português viram mais pedaços.

- **A)** Não existe cobrança separada para acentos. Eles só influenciam como a palavra é quebrada.
- **B)** A diferença aparece até em frases com o mesmo número de palavras. O motivo é o tokenizer, não a gramática.
- **D)** O modelo não faz uma tradução interna obrigatória. O texto é tokenizado diretamente.

</details>

### Pergunta 2

Num atendimento longo, o bot "esquece" o número do pedido informado no começo. Qual é a correção mais robusta?

- A) Trocar por um modelo com janela infinita
- B) Guardar o número fora do modelo (num banco) e reenviá-lo no contexto quando for necessário
- C) Aumentar a temperatura
- D) Pedir ao cliente para repetir o número a cada mensagem

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** O modelo só enxerga o que está na janela. Dados importantes devem ficar fora dele e voltar ao contexto quando precisar.

- **A)** Não existe janela infinita, e janelas enormes ficam mais caras e mais sujeitas a perder detalhes no meio.
- **C)** Temperatura muda a variedade da resposta, não o que cabe na janela.
- **D)** Resolve à custa do cliente e piora a experiência. O problema é do sistema.

</details>

### Pergunta 3

Com temperatura 0,2, o exemplo da seção 4 deu 95% de chance para "enviado". O que acontece ao subir para 1,5?

- A) As probabilidades ficam mais espalhadas e outras palavras ganham chance
- B) A resposta fica mais correta
- C) O modelo passa a responder mais rápido
- D) "enviado" passa a ter 100%

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: A.** A temperatura divide as notas antes do softmax. Valores altos achatam a distribuição: "enviado" caiu para 36% e as outras opções subiram.

- **B)** Mais variedade também significa mais chance de escolher um token ruim. Não há ganho de correção.
- **C)** A temperatura não muda a velocidade de geração.
- **D)** Isso acontece quando a temperatura se aproxima de zero, não quando sobe.

</details>

---

[← 04 · LLM: o que é e como funciona](../04-llm-o-que-e-e-como-funciona/) · [Índice da trilha](../) · [06 · SLM (Small Language Models) →](../06-slm-small-language-models/)
