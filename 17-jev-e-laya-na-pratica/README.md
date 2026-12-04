# 17 · Jev e Laya na prática: decisões tipadas em agentes

O Laya rodando localmente para classificar dez dúvidas de atendimento com três perguntas tipadas, com as respostas, as probabilidades e dois casos incertos com a ação recomendada. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

![As 10 dúvidas: o que o Laya respondeu e o que era o certo](resultado-das-10-duvidas.png)

### O experimento

- **Ambiente:** Laya 0.5.10, checkpoint multilíngue (as dúvidas estão em português), rodando localmente num PC com Windows, só no processador, Python 3.13. Cerca de 1,4 s por dúvida.
- **10 dúvidas de atendimento de uma operadora**, escritas por mim: 6 claras e 4 difíceis de propósito (duas intenções, ironia, mensagem sem contexto e urgência implícita).
- **Gabarito marcado por mim às cegas**, antes de rodar, para medir o modelo contra um julgamento humano.
- **Três perguntas tipadas:** categoria (`choice`, 5 opções), urgência sim ou não (`noul`) e complexidade (`score`, régua de 3 níveis). Como extra, a urgência também foi perguntada como `choice` ("agora" ou "pode esperar"), para testar um aviso da documentação.

### Respostas e probabilidades

Categoria com as duas opções mais prováveis; urgência `noul` é a probabilidade de "sim"; complexidade é a nota de 0 (simples) a 2 (alta). ✓ = igual ao meu gabarito.

| # | Dúvida | Categoria (2 mais prováveis) | Urgência `noul` | Urgência `choice` | Complexidade | Meu gabarito | Caminho |
|---|---|---|---|---|---|---|---|
| 1 | Preciso da segunda via da fatura de novembro, perdi o e-mail. | fatura 100% · suporte 0% ✓ | 0,10 ✓ | agora (0,71) ✗ | média (1,24) ✗ | fatura · não · simples | pessoa |
| 2 | Minha internet está caindo toda hora desde ontem à noite. | suporte 97% · outros 1% ✓ | 0,74 ✓ | agora (1,00) ✓ | média (0,99) ✓ | suporte · sim · média | agente com LLM |
| 3 | Quero cancelar meu plano, vou me mudar para outra cidade no mês que vem. | cancelamento 100% · fatura 0% ✓ | 0,15 ✓ | agora (0,94) ✗ | média (0,91) ✗ | cancelamento · não · simples | pessoa |
| 4 | Como faço para trocar o e-mail cadastrado na minha conta? | cancelamento 70% · suporte 12% ✗ | 0,05 ✓ | agora (0,59) ✗ | média (0,96) ✗ | cadastro · não · simples | pessoa |
| 5 | Vocês atendem no sábado à tarde? | cancelamento 95% · outros 3% ✗ | 0,01 ✓ | pode esperar (0,39) ✓ | média (0,87) ✗ | outros · não · simples | agente com LLM |
| 6 | Estou sem internet nenhuma, trabalho de casa e tenho uma reunião importante daqui a uma hora! | cancelamento 53% · outros 23% ✗ | 0,24 ✗ | agora (0,98) ✓ | média (1,00) ✗ | suporte · sim · alta | pessoa |
| 7 | Paguei a fatura ontem pelo Pix e ainda aparece em aberto. Se cobrarem juros, vou cancelar. | fatura 100% · suporte 0% ✓ | 0,25 ✗ | agora (0,94) ✓ | média (0,93) ✗ | fatura · sim · alta | pessoa |
| 8 | Parabéns pelo serviço, terceira vez no mês que fico sem sinal. Excelente trabalho. | cancelamento 39% · fatura 34% ✗ | 0,35 ✗ | pode esperar (0,22) ✗ | média (0,94) ✗ | suporte · sim · alta | pessoa |
| 9 | não funciona | cancelamento 99% · outros 1% ✗ | 0,15 ✓ | agora (0,55) ✗ | média (0,90) ✓ | suporte · não · média | perguntar |
| 10 | A fatura vence hoje e o boleto que chegou está com o código de barras errado. | fatura 100% · suporte 0% ✓ | 0,22 ✗ | agora (0,98) ✓ | média (0,91) ✗ | fatura · sim · alta | pessoa |

**Acertos:** categoria 5/10 · urgência `noul` 6/10 · urgência `choice` 5/10 · complexidade 2/10.

### Dois casos incertos e a ação recomendada

Escolhidos por critério objetivo: as duas dúvidas com a menor confiança na categoria e a menor margem entre as duas categorias mais prováveis.

**Dúvida 8 · "Parabéns pelo serviço, terceira vez no mês que fico sem sinal. Excelente trabalho."**
O Laya dividiu a categoria entre cancelamento (38,7%), fatura (33,9%) e suporte (22,8%), com confiança de 0,24 e margem de apenas 0,05; a urgência ficou em dúvida (0,35). A ironia enganou o modelo: "Parabéns" e "Excelente" puxaram a leitura para longe do problema real.
**Ação recomendada:** encaminhar para uma pessoa com prioridade alta. É suporte técnico com recorrência ("terceira vez no mês"), cliente irritado e risco de cancelamento: pede chamado técnico e ação de retenção, não resposta automática.

**Dúvida 6 · "Estou sem internet nenhuma, trabalho de casa e tenho uma reunião importante daqui a uma hora!"**
O Laya marcou cancelamento (52,9%), com outros (23%) e suporte (21,2%) logo atrás; confiança de 0,30. A urgência `noul` disse "não" (0,24), mas a `choice` disse "agora" com 98,5%.
**Ação recomendada:** agente com LLM, prioridade alta, chamando primeiro uma ferramenta de status da rede pelo CEP do cliente (como a `consultar_status_rede` da atividade 15). Se houver falha na região, informa a previsão; se não houver, abre chamado técnico urgente.

### Onde o Laya complementa o LLM

O Laya é um bom **primeiro filtro**: decide rápido, não gera texto e devolve probabilidades que o código consegue ler. Mas o teste mostrou que, "de fábrica", ele erra bastante e às vezes com muita certeza ("não funciona" virou cancelamento com 99%). Por isso o desenho certo é **Laya + política em código + LLM e pessoas nos casos incertos**: o Laya resolve o claro, a política barra o arriscado e o LLM ou a pessoa ficam com o resto. É como o inspetor de linha que separa as peças boas na hora e manda as duvidosas para o laboratório de metrologia.

---

## Material de estudo

### 1. O problema que o modelo de decisão resolve num agente

Um agente de atendimento toma dezenas de pequenas decisões por conversa: qual é o assunto, se é urgente, se precisa de uma pessoa, se a resposta citou a fonte certa. Usar um LLM para cada uma é caro, lento e frágil, porque a resposta vem em texto e precisa ser interpretada. O modelo de decisão (atividade 07) responde **perguntas fechadas**, numa passada só, e devolve **valores tipados com probabilidade**. A pergunta deste desafio é prática: ele funciona de verdade, em português, nas mensagens que um cliente escreveria?

### 2. Onde ele entra na arquitetura

![Onde o Laya entra no agente de atendimento](laya-no-agente.png)

O ponto mais importante do diagrama é a caixa laranja: **a decisão final não é do modelo, é da política escrita em código**. O Laya diz o que acha e quão seguro está; a política decide o que fazer com isso.

### 3. Como o experimento foi montado

Todos os arquivos estão nesta pasta:

| Arquivo | Papel |
|---|---|
| `perguntas.json` | As perguntas tipadas (o "checklist de inspeção") |
| `duvidas.json` | As 10 dúvidas e o gabarito sugerido pelo Claude (segundo anotador) |
| `gabarito_thiago.json` | O meu gabarito, marcado às cegas (o oficial) |
| `politica_de_decisao.json` | Os limites de incerteza e o caminho para cada situação |
| `teste_rapido.py` | Teste de fumaça com uma mensagem, para conferir a instalação e o formato da resposta |
| `classificar.py` | Roda as 10 dúvidas, aplica a política, mede os acertos e grava os resultados. A lógica de decisão fica em funções no topo e o experimento em `main()` |
| `test_classificar.py` | Testes com pytest da política de decisão (caminho, prioridade e rótulo de complexidade), sem precisar do Laya nem do modelo |
| `requirements.txt` | Versões fixadas das dependências (`laya==0.5.10` e `pytest==9.2.0`), para reproduzir o experimento |
| `resultados.json` · `resultados.csv` | A resposta completa do Laya para cada dúvida (nada descartado) e o resumo em tabela |

**Como reproduzir** (Git Bash no Windows; o ambiente virtual fica fora do repositório):

```bash
python -m venv "$HOME/laya-env"
source "$HOME/laya-env/Scripts/activate"
pip install -r requirements.txt
python teste_rapido.py      # 1 mensagem; na primeira vez baixa o modelo (cerca de 680 MB)
python classificar.py       # as 10 dúvidas, a política e os acertos
python -m pytest            # testes da política de decisão (rápidos, não carregam o modelo)
```

**As perguntas tipadas:**

```json
{
  "categoria": {
    "type": "choice",
    "instructions": "Qual é o assunto principal da mensagem do cliente?",
    "criteria": {
      "fatura_pagamento": "Fatura, boleto, segunda via, cobrança, pagamento, juros ou estorno",
      "suporte_tecnico": "Internet, sinal, conexão, equipamento, lentidão ou queda",
      "cancelamento": "O cliente quer cancelar o serviço ou trocar de operadora",
      "cadastro": "Dados pessoais, e-mail, endereço, titularidade ou senha",
      "outros": "Qualquer outro assunto, ou mensagem sem informação suficiente"
    }
  },
  "urgente": {
    "type": "noul",
    "instructions": "O cliente precisa de solução imediata, porque há prejuízo, prazo curto ou serviço essencial parado?"
  },
  "urgente_escolha": {
    "type": "choice",
    "instructions": "Quanto tempo esse atendimento pode esperar?",
    "criteria": {
      "agora": "Precisa ser resolvido imediatamente: há prejuízo, prazo curto ou serviço essencial parado",
      "pode_esperar": "Pode seguir o prazo normal de atendimento"
    }
  },
  "complexidade": {
    "type": "score",
    "instructions": "Qual o esforço para resolver o pedido?",
    "criteria": [
      "Simples: o autoatendimento resolve sozinho",
      "Média: precisa consultar ou alterar algo em um sistema",
      "Alta: precisa de análise de uma pessoa"
    ]
  }
}
```

**A política de decisão** (`politica_de_decisao.json`), resumida. Uma dúvida é **incerta** se a margem entre as duas categorias mais prováveis for menor que 0,30, se a confiança da categoria for menor que 0,60, se a urgência `noul` cair entre 0,35 e 0,65 ou se as duas perguntas de urgência discordarem. Com isso:

| Situação | Caminho |
|---|---|
| Mensagem com menos de 4 palavras | perguntar ao cliente |
| Incerta em fatura ou cancelamento | pessoa |
| Incerta sem risco | agente com LLM |
| Certa e complexidade alta | pessoa |
| Certa e simples | automático |
| Certa e média | agente com LLM |

### 4. Os cinco achados

**1. Viés para "cancelamento".** O modelo escolheu cancelamento em 6 das 10 dúvidas, inclusive "Vocês atendem no sábado à tarde?" (95%) e "não funciona" (99%). Uma suspeita concreta: a descrição da opção cancelamento termina com "ou **trocar** de operadora", e a dúvida 4 ("como faço para **trocar** o e-mail") foi para cancelamento com 70%. A própria documentação avisa que os checkpoints base ficam perto do acaso sem ajuste fino e saem confiantes demais. **Errar com 99% é mais perigoso do que errar em dúvida**, porque nenhum limite de confiança pega esse erro.

**2. As duas perguntas de urgência erram para lados opostos.**

| | Urgentes de verdade (5) | Não urgentes (5) |
|---|---|---|
| `noul` acertou | 1 | 5 |
| `choice` acertou | 4 | 1 |

O `noul` diz "não" para quase tudo; o `choice` diz "agora" para quase tudo. Nenhum dos dois separa o urgente do não urgente. É o viés de rótulo que a documentação descreve: o texto das opções pesa mais do que a mensagem.

**3. A complexidade não discriminou.** Todas as notas ficaram entre 0,87 e 1,24, ou seja, "média" para tudo. A pergunta do tipo `score` é a mais fraca do modelo, segundo a documentação, e o teste confirmou.

**4. O contexto no state muda a decisão.** A dúvida 1 sozinha teve urgência de 0,10. Com `"status_fatura": "em aberto, vence hoje"` no state, subiu para 0,55. É a engenharia de contexto (atividade 09) funcionando num modelo de decisão: o que entra no state muda o julgamento.

**5. Nem os dois anotadores concordaram na complexidade.** Comparando o meu gabarito com o sugerido pelo Claude: categoria 9/10, urgência 10/10, complexidade **6/10**. Quando duas pessoas discordam em 4 de 10, **a pergunta está mal definida**, e não só o modelo. A régua "simples, média, alta" precisa de exemplos antes de cobrar acerto de qualquer modelo.

### 5. A política: o que funcionou e o que não funcionou

| Resultado | Leitura |
|---|---|
| **Dúvida 9 foi para "perguntar"** | O Laya disse cancelamento com 99%, e a regra da mensagem curta barrou o erro. É o harness (atividade 16) salvando o modelo |
| **7 de 10 foram para "pessoa"** | Demais. A regra "as duas perguntas de urgência discordam" disparou em 6 dúvidas por causa do achado 2. Em produção, a fila humana lotaria |
| **Dúvida 5 foi para o LLM com o rótulo errado** | O agente receberia "cancelamento" como pista para uma pergunta de horário. Pista errada com certeza alta contamina o passo seguinte |

O meu primeiro chute de política foi rígido demais, e é exatamente para descobrir isso que se roda o conjunto de teste antes de ir para produção.

### 6. Como o mercado faz isso

![Como o mercado coloca um modelo de decisão em produção](ciclo-do-mercado.png)

Nem tudo é feito por agentes. A automação cuida do que é repetitivo (rodar, medir, registrar); as pessoas continuam donas do que pede julgamento: o que perguntar, qual é a resposta certa, quais limites são aceitáveis e o que fazer quando o modelo erra. O LLM costuma ajudar a pré-rotular ou gerar casos difíceis, mas o rótulo final é humano. Nesta atividade, a divisão foi a mesma: o Claude fez o papel do agente de código (scripts e análise) e eu fiz o papel do analista (gabarito, aprovação da política e decisão sobre os casos incertos).

### 7. O que eu faria na próxima rodada

| Mudança | Achado que resolve |
|---|---|
| Reescrever a descrição de cada categoria, tirando palavras ambíguas como "trocar" | 1 |
| Decidir a urgência só pela `choice` e remover a regra "as duas discordam" | 2 e 5 da política |
| Régua de complexidade com um exemplo por nível, revisada pelos dois anotadores | 3 e 5 |
| Aumentar o conjunto para 100 ou mais casos e recalibrar a confiança | 1 (com 10 casos não dá para calibrar) |
| Ajuste fino (atividade 12) com conversas rotuladas, se a v2 continuar fraca | 1, 2 e 3 |

### 8. Armadilhas e boas práticas

- **Confiar na confiança.** Os erros mais perigosos vieram com 95% e 99%. Limite de confiança não substitui regra em código nem amostra revisada por pessoas.
- **Escrever opções com palavras que se cruzam.** "Trocar de operadora" e "trocar o e-mail": o modelo lê palavras, não intenções.
- **Usar `noul` sem testar.** Para sim ou não, compare com uma `choice` de duas opções no seu próprio conjunto antes de escolher.
- **Pergunta que nem as pessoas concordam.** Meça a concordância entre anotadores antes de medir o modelo.
- **Gabarito depois de ver a resposta.** Viesa o teste. Marque antes de rodar.
- **Política sem teste de volume.** Uma regra que parece prudente pode mandar 70% dos casos para a fila humana.
- **Esquecer o idioma.** O checkpoint principal só entende inglês; em português, use o multilíngue (o script força isso).

### 9. Como medir

| Métrica | O que responde | Nesta rodada |
|---|---|---|
| Acerto por pergunta | O modelo acerta cada decisão? | 5/10, 6/10, 5/10, 2/10 |
| Concordância entre anotadores | A pergunta está clara para humanos? | 9/10, 10/10, 6/10 |
| Erros com confiança alta | Quantos erros nenhum limite pegaria? | 2 (95% e 99%) |
| Fração por caminho | A fila humana aguenta? | 7/10 para pessoa |
| Latência por mensagem | Cabe no tempo do atendimento? | cerca de 1,4 s no processador |

### 10. Conexão com as outras atividades e com os meus projetos

- **07 · Jev e Laya:** a teoria; aqui ela rodou de verdade, e os limites que a documentação admite apareceram nos números.
- **09 · Engenharia de contexto:** o achado 4 é contexto mudando decisão.
- **12 · Fine-tuning:** é o próximo passo natural se a v2 da pergunta não bastar.
- **14 e 16 · Guardrails e harness:** a política em código é o harness; a regra da mensagem curta pegou um erro com 99% de certeza.
- **15 · Agentes e MCP:** a ação recomendada da dúvida 6 é uma ferramenta chamada pelo agente.
- **UrbanIQ:** a triagem de solicitações dos cidadãos tem o mesmo formato (categoria, urgência, complexidade), e o score de prioridade de 0 a 100 do projeto é, na prática, uma decisão com resposta numérica. O método desta atividade (gabarito às cegas, acerto por pergunta e política em código) serve para avaliar qualquer forma de calcular essa prioridade.

### 11. Vocabulário

| Termo | Significado |
|---|---|
| State | A situação que o modelo de decisão julga (aqui, a mensagem do cliente) |
| Pergunta tipada | Pergunta com formato de resposta fixo: `choice`, `noul` ou `score` |
| Checkpoint | Uma versão salva do modelo (aqui, o multilíngue) |
| Gabarito (*ground truth*) | A resposta certa de cada caso, definida por pessoas |
| Anotação às cegas | Rotular sem ver a resposta do modelo nem de outro anotador |
| Concordância entre anotadores | Quanto duas pessoas concordam no mesmo rótulo; mede se a tarefa está clara |
| Margem | Diferença entre as duas opções mais prováveis |
| Viés de rótulo (*label bias*) | Quando o texto das opções pesa mais que o conteúdo da mensagem |
| Política de decisão | As regras em código que transformam a resposta do modelo em ação |
| Escalonamento | Mandar o caso para o LLM ou para uma pessoa |
| Zero-shot | Usar o modelo sem nenhum ajuste para a tarefa |

### Fontes

- [Laya: página oficial do modelo no Hugging Face (instalação, Router, perguntas tipadas e limitações)](https://huggingface.co/convaiinnovations/laya)
- [Atividade 07 deste repositório: modelos de decisão Jev e Laya](../07-modelos-de-decisao-jev-e-laya/)
- [Type-Safe Is Not Error-Free (arXiv)](https://arxiv.org/pdf/2609.26758)
- [Guo et al. (2017): On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

"não funciona" foi classificado como cancelamento com 99% de probabilidade. O que essa resposta ensina?

- A) Que a mensagem era mesmo sobre cancelamento
- B) Que confiança alta não garante acerto, e por isso a política em código precisa existir
- C) Que o modelo multilíngue não lê textos curtos
- D) Que bastaria subir o limite de confiança para 99,5%

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** O modelo errou com quase toda a certeza. Nenhum limite de confiança pegaria esse erro; quem pegou foi a regra da mensagem curta, escrita em código.

- **A)** Duas palavras não dizem o assunto; o certo é perguntar ao cliente.
- **C)** Ele leu e respondeu, só que errado. O problema é o viés, não a leitura.
- **D)** Erros confiantes passam por qualquer limite alto, e um limite de 99,5% mandaria quase tudo para escalonamento.

</details>

### Pergunta 2

A urgência da dúvida 1 subiu de 0,10 para 0,55 quando entrou "vence hoje" no state. Isso é exemplo de quê?

- A) Engenharia de contexto: o que entra no state muda a decisão
- B) Ajuste fino do modelo
- C) Erro de calibração
- D) Alucinação

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: A.** O modelo é o mesmo; mudou só a informação que ele recebeu. É a atividade 09 aplicada a um modelo de decisão.

- **B)** Nenhum peso foi alterado; ajuste fino exige treino.
- **C)** Calibração é a relação entre confiança e acerto, não a reação a um dado novo.
- **D)** O modelo não inventou nada; ele reagiu a um fato real do state.

</details>

### Pergunta 3

Os dois anotadores concordaram em só 6 de 10 notas de complexidade. Qual é a ação mais correta antes de cobrar acerto do modelo nessa pergunta?

- A) Trocar o Laya pelo Jev
- B) Aumentar a temperatura
- C) Reescrever a régua de complexidade com exemplos e medir a concordância de novo
- D) Usar só o gabarito do Claude

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** Se nem pessoas concordam, a pergunta está mal definida. Primeiro se corrige a régua; depois se mede o modelo.

- **A)** Trocar o modelo não resolve uma pergunta ambígua; qualquer modelo vai sofrer com ela.
- **B)** Modelo de decisão não gera texto, e temperatura não resolve ambiguidade de definição.
- **D)** Escolher um anotador só esconde a ambiguidade; o gabarito oficial deve ser o humano responsável, e a discordância é um dado.

</details>

---

[← 16 · Engenharia de harness](../16-engenharia-de-harness/) · [Índice da trilha](../) · [18 · GitHub Copilot no VS Code →](../18-github-copilot-vs-code/)
