# 03 · IA, Machine Learning, Deep Learning e IA Generativa

Mapa mental de uma página relacionando os quatro conceitos, com um exemplo real de cada. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

![Mapa mental](mapa-mental.png)

Versão em PDF: [mapa-mental.pdf](mapa-mental.pdf)

### Resumo

Os conceitos formam camadas, uma dentro da outra: toda IA Generativa é Deep Learning, todo Deep Learning é Machine Learning e todo Machine Learning é IA, mas o contrário não vale.

| Camada | Ideia central | Exemplo real |
|--------|---------------|--------------|
| Inteligência Artificial | Sistemas que executam tarefas que exigiriam inteligência humana, com ou sem aprendizado | Deep Blue (IBM, 1997), que venceu Kasparov no xadrez usando busca e regras |
| Machine Learning | Aprende padrões a partir de dados | Detecção de fraude em cartão de crédito |
| Deep Learning | Redes neurais de muitas camadas, para imagem, áudio e texto | Reconhecimento facial para desbloquear o celular |
| IA Generativa | Cria conteúdo novo: texto, imagem, áudio e código | ChatGPT, Claude e Gemini |

---

## Material de estudo

### 1. O problema que esses conceitos resolvem

Em reunião, "IA" vira sinônimo de qualquer coisa: o menu da URA, o modelo de previsão de demanda e o chatbot com LLM. Misturar tudo isso leva a decisões ruins, como usar um LLM para aplicar uma regra de elegibilidade que caberia num "se/então" ou tentar resolver com regras um problema que precisa aprender com dados.

Separar as quatro camadas é como separar, num projeto mecânico, desenho, cálculo, simulação e otimização generativa: todas são "engenharia assistida por computador", mas cada uma serve para um tipo de pergunta, com custo e risco diferentes.

### 2. O que muda de uma camada para a outra

A diferença principal está em **quem escreve a lógica**:

| Camada | Quem define a lógica | O que precisa | Exemplo no atendimento |
|---|---|---|---|
| IA por regras e busca | Uma pessoa escreve as regras | Conhecimento do negócio | Menu "digite 1 para segunda via" |
| Machine Learning | O algoritmo aprende com dados rotulados, a partir de características (*features*) que alguém escolhe | Dados históricos organizados | Prever quais clientes vão cancelar |
| Deep Learning | Redes neurais de muitas camadas aprendem sozinhas as características, direto do dado bruto | Muitos dados e GPU | Transformar a voz do cliente em texto |
| IA Generativa | Modelos profundos treinados para **criar** conteúdo novo, não só classificar | Modelos enormes, quase sempre pré-treinados por terceiros | Escrever a resposta em linguagem natural |

Dentro do Machine Learning existem três formas de aprender, que aparecem muito em conversa técnica:

| Tipo | Como aprende | Exemplo |
|---|---|---|
| Supervisionado (*supervised*) | Com exemplos que já têm a resposta certa (rótulo) | Mensagem → intenção |
| Não supervisionado (*unsupervised*) | Procura grupos e padrões sem rótulo | Agrupar reclamações parecidas para descobrir temas novos |
| Por reforço (*reinforcement*) | Testa ações e recebe recompensa ou punição | O RLHF que deixa os LLMs mais úteis (atividade 04) |

### 3. Setenta anos em uma linha

![Linha do tempo da IA, colorida por camada](linha-do-tempo-ia.png)

A linha mostra que as camadas não se substituíram: foram se somando. O ELIZA, de 1966, já era um chatbot, só que feito de regras. O ChatGPT, de 2022, faz a mesma coisa com IA Generativa. Os dois convivem até hoje em muitos atendimentos, e o desafio de projeto é decidir onde cada um entra.

### 4. Regra x Machine Learning, em Python

Para sentir a diferença, montei o mesmo problema de duas formas: classificar a intenção de uma mensagem com regras escritas à mão e com um modelo de ML simples (TF-IDF + regressão logística) treinado com 12 exemplos.

```python
"""Classificar a intenção de uma mensagem: regra escrita à mão x Machine Learning."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

# ---------- 1. IA por regras: alguém escreve o "se/então" ----------
REGRAS = {
    "segunda_via": ["segunda via", "boleto"],
    "cancelamento": ["cancelar", "cancelamento"],
    "suporte_tecnico": ["internet", "sem sinal", "lenta"],
}


def classificar_por_regra(texto: str) -> str:
    t = texto.lower()
    for intencao, palavras in REGRAS.items():
        if any(p in t for p in palavras):
            return intencao
    return "nao_sei"


# ---------- 2. Machine Learning: aprende com exemplos rotulados ----------
exemplos = [
    ("quero a segunda via da fatura", "segunda_via"),
    ("me manda o boleto de novo", "segunda_via"),
    ("perdi a conta desse mês, pode reenviar?", "segunda_via"),
    ("não recebi a fatura por e-mail", "segunda_via"),
    ("quero cancelar meu plano", "cancelamento"),
    ("não quero mais o serviço, encerrem o contrato", "cancelamento"),
    ("como faço para desistir da assinatura", "cancelamento"),
    ("vou trocar de operadora, quero sair", "cancelamento"),
    ("a internet está lenta", "suporte_tecnico"),
    ("estou sem sinal desde ontem", "suporte_tecnico"),
    ("o modem fica piscando vermelho", "suporte_tecnico"),
    ("a conexão cai toda hora", "suporte_tecnico"),
]
textos, rotulos = zip(*exemplos)
modelo = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(max_iter=1000))
modelo.fit(textos, rotulos)

# ---------- 3. Mensagens novas, que nenhum dos dois viu ----------
testes = [
    "quero a segunda via, por favor",
    "pode reenviar a conta do mês passado?",
    "quero encerrar o contrato",
    "a conexão está caindo",
    "o boleto veio com valor errado, quero cancelar a cobrança",
]
print(f"{'Mensagem':<62}{'Regra':<18}ML")
for t in testes:
    print(f"{t:<62}{classificar_por_regra(t):<18}{modelo.predict([t])[0]}")
```

Saída real:

```
Mensagem                                                      Regra             ML
quero a segunda via, por favor                                segunda_via       segunda_via
pode reenviar a conta do mês passado?                         nao_sei           segunda_via
quero encerrar o contrato                                     nao_sei           cancelamento
a conexão está caindo                                         nao_sei           suporte_tecnico
o boleto veio com valor errado, quero cancelar a cobrança     segunda_via       cancelamento
```

O que a tabela mostra:

- **A regra quebra com sinônimos.** "Reenviar a conta", "encerrar" e "conexão caindo" não têm as palavras-chave, então ela responde "não sei". Para cobrir, alguém teria que escrever mais regras, e a lista nunca termina.
- **O ML generaliza a partir dos exemplos.** Acertou as três frases que a regra errou, sem ninguém escrever uma regra nova.
- **Os dois erram a última.** A intenção real é contestar uma cobrança, uma classe que nenhum dos dois conhece. A regra viu "boleto" e o ML viu "cancelar". O ML só sabe escolher entre as classes do treino.

É aqui que entra a IA Generativa. Um LLM consegue ler a mensagem e responder "isso é uma contestação de cobrança" sem ter sido treinado com esse rótulo, e ainda explicar o motivo. O exemplo abaixo é **ilustrativo** (não executei a chamada), só para mostrar o formato:

```json
{
  "instrucao": "Classifique a intenção do cliente. Se nenhuma das opções servir, proponha uma nova e explique.",
  "opcoes": ["segunda_via", "cancelamento", "suporte_tecnico"],
  "mensagem": "o boleto veio com valor errado, quero cancelar a cobrança",
  "resposta_esperada": {"intencao": "contestacao_de_cobranca", "nova_classe": true, "motivo": "o cliente não quer cancelar o serviço, e sim a cobrança indevida"}
}
```

O preço disso é custo por mensagem, latência e o risco de inventar (atividade 13). Por isso o desenho mais comum combina as camadas.

### 5. As quatro camadas no mesmo atendimento

![Onde cada camada entra num atendimento por voz](camadas-no-atendimento.png)

Num único atendimento por voz, as quatro camadas trabalham em sequência: Deep Learning para ouvir e falar, Machine Learning para entender a intenção, regras para aplicar a política do negócio e IA Generativa para montar a resposta. Nos bastidores, o ML ainda prevê o volume de ligações e o risco de cancelamento.

### 6. Como escolher a camada

| Pergunta | Se a resposta for sim |
|---|---|
| A lógica é fixa, auditável e definida pelo negócio? | Regra. É barata, previsível e fácil de explicar a um auditor. |
| Existem dados históricos com a resposta certa e as classes são conhecidas? | Machine Learning clássico. |
| A entrada é imagem, áudio ou texto livre em grande volume? | Deep Learning (normalmente um modelo pronto). |
| A saída precisa ser um texto novo, ou as entradas são abertas e imprevisíveis? | IA Generativa, com guardrails (atividade 14). |

### 7. Armadilhas

- **Chamar tudo de IA Generativa.** Muita coisa que funciona bem hoje é ML clássico ou regra, e trocar por LLM só aumenta custo e risco.
- **Usar LLM para decidir regra de negócio.** Elegibilidade, preço e prazo devem vir de regra ou de sistema; o LLM só explica.
- **ML sem dados de qualidade.** Rótulos errados ensinam o modelo a errar com confiança.
- **Esquecer a classe "outros".** Todo classificador precisa de uma saída para o que não conhece, que vá para um humano ou para o LLM.
- **Achar que Deep Learning é sempre melhor.** Com poucos dados tabulares, uma árvore de decisão costuma ganhar de uma rede neural.

### 8. Como medir

| Camada | Métrica típica |
|---|---|
| Regras | Cobertura: que fração das mensagens alguma regra reconhece |
| Machine Learning | Acurácia, precisão, recall e F1 por classe |
| Deep Learning (voz) | WER (*word error rate*): fração de palavras transcritas erradas |
| IA Generativa | Fidelidade às fontes, taxa de alucinação e avaliação humana (atividades 11 e 13) |

### 9. Conexão com as outras atividades e com os meus projetos

- **04 · LLM:** detalha a camada mais interna, a IA Generativa baseada em texto.
- **06 · SLM:** um SLM ajustado pode substituir o classificador de ML da seção 4 quando as intenções são muitas e o texto é muito variado.
- **10 · Embeddings:** é a ponte entre o TF-IDF da seção 4 e a forma como os LLMs representam significado.
- **13 · Alucinações:** é o custo da flexibilidade da camada generativa.
- **Hotel Pet Analytics:** é um projeto de análise de dados históricos, que é justamente a matéria-prima de que a camada de Machine Learning precisa para aprender.
- **UrbanIQ:** a classificação de solicitações dos cidadãos é o mesmo problema da seção 4, com a mesma escolha entre regra, ML e LLM.

### 10. Vocabulário

| Termo | Significado |
|---|---|
| IA (*Artificial Intelligence*) | Sistemas que executam tarefas que exigiriam inteligência humana |
| Sistema baseado em regras (*rule-based*) | A lógica é escrita à mão como "se/então" |
| Machine Learning | O sistema aprende padrões a partir de dados |
| *Feature* | Uma característica usada como entrada do modelo |
| Rótulo (*label*) | A resposta certa de um exemplo de treino |
| Rede neural (*neural network*) | Modelo formado por camadas de unidades que ajustam pesos |
| Deep Learning | Redes neurais com muitas camadas, que aprendem as features sozinhas |
| IA Generativa (*Generative AI*) | Modelos que criam conteúdo novo: texto, imagem, áudio e código |
| TF-IDF | Forma clássica de transformar texto em números pela frequência das palavras |
| ASR e TTS | Fala para texto (*speech recognition*) e texto para fala (*text-to-speech*) |
| Generalização | A capacidade de acertar em exemplos que o modelo nunca viu |

### Fontes

- [Turing (1950): Computing Machinery and Intelligence](https://academic.oup.com/mind/article/LIX/236/433/986238)
- [McCarthy et al. (1955): A Proposal for the Dartmouth Summer Research Project on Artificial Intelligence](https://jmc.stanford.edu/articles/dartmouth/dartmouth.pdf)
- [Samuel (1959): Some Studies in Machine Learning Using the Game of Checkers](https://ieeexplore.ieee.org/document/5392560)
- [Weizenbaum (1966): ELIZA](https://dl.acm.org/doi/10.1145/365153.365168)
- [Rumelhart, Hinton e Williams (1986): Learning representations by back-propagating errors](https://www.nature.com/articles/323533a0)
- [IBM: Deep Blue](https://www.ibm.com/history/deep-blue)
- [Krizhevsky, Sutskever e Hinton (2012): ImageNet Classification with Deep Convolutional Neural Networks](https://papers.nips.cc/paper/2012/hash/c399862d3b9d6b76c8436e924a68c45b-Abstract.html)
- [Vaswani et al. (2017): Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- [Goodfellow, Bengio e Courville: Deep Learning (livro aberto)](https://www.deeplearningbook.org/)
- [Anthropic: Donating the Model Context Protocol and establishing the Agentic AI Foundation](https://www.anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation)
- [scikit-learn: Working With Text Data](https://scikit-learn.org/stable/tutorial/text_analytics/working_with_text_data.html)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Um sistema de URA com menu "digite 1 para segunda via, 2 para cancelamento" pertence a qual camada?

- A) Machine Learning
- B) IA por regras
- C) IA Generativa
- D) Deep Learning

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** A lógica foi escrita por uma pessoa como "se o cliente digitar 1, então...". Nada foi aprendido com dados.

- **A)** Machine Learning exige que o sistema aprenda padrões com exemplos. O menu não aprende nada.
- **C)** O menu não cria conteúdo novo: as opções e as falas são sempre as mesmas.
- **D)** Não há rede neural envolvida, só uma tabela de opções fixas.

</details>

### Pergunta 2

No exemplo em Python da seção 4, por que o modelo de ML errou a frase "o boleto veio com valor errado, quero cancelar a cobrança"?

- A) Porque TF-IDF não entende português
- B) Porque a regressão logística não serve para texto
- C) Porque a intenção real (contestar a cobrança) não existe entre as classes do treino
- D) Porque foi treinado com poucos exemplos e precisaria de mais dados

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** Um classificador só escolhe entre as classes que conhece. Como "contestação" não estava no treino, ele escolheu a mais parecida (cancelamento).

- **A)** O TF-IDF trabalha com as palavras de qualquer idioma, e o mesmo modelo acertou outras frases em português.
- **B)** Regressão logística com TF-IDF é um método clássico e eficaz para texto, e acertou 4 das 5 frases do teste.
- **D)** Mais exemplos das mesmas três classes não criam uma quarta classe. O erro continuaria.

</details>

### Pergunta 3

Qual afirmação sobre as camadas é verdadeira?

- A) Toda IA Generativa é Deep Learning
- B) Deep Learning substituiu os sistemas por regras
- C) IA Generativa não usa Machine Learning
- D) Todo Machine Learning é Deep Learning

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: A.** As camadas são uma dentro da outra: a IA Generativa atual é construída com redes neurais profundas, logo é Deep Learning.

- **B)** As camadas convivem. Regras continuam sendo a melhor opção para lógica fixa e auditável, como elegibilidade.
- **C)** IA Generativa é ML: os modelos aprendem com dados durante o treino.
- **D)** É o contrário: Deep Learning é um tipo de ML. Uma árvore de decisão é ML sem ser Deep Learning.

</details>

---

[← 02 · Code Review](../02-code-review/) · [Índice da trilha](../) · [04 · LLM: o que é e como funciona →](../04-llm-o-que-e-e-como-funciona/)
