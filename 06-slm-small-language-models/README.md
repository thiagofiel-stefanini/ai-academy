# 06 · SLM (Small Language Models)

Resumo definindo SLM, quadro comparativo SLM x LLM e dois exemplos de tarefas da plataforma: uma em que um SLM bastaria e outra que exigiria um LLM. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

### O que é um SLM

Um SLM (Small Language Model) é um modelo de linguagem construído com a mesma base dos LLMs, mas bem menor: em geral, entre 1 e 13 bilhões de parâmetros, contra centenas de bilhões dos modelos grandes. Ele não sabe fazer tudo o que um LLM faz, e essa é justamente a ideia. Treinado ou ajustado para um domínio específico, como atendimento, triagem de chamados ou análise de documentos, ele faz aquele conjunto de tarefas com boa precisão, menor custo e resposta mais rápida.

Por ser leve, pode rodar localmente, em dispositivos de borda ou em nuvem privada, sem mandar dados para servidores de terceiros. Por isso as empresas usam SLMs em tarefas de alto volume e baixa latência, deixando os LLMs para o que exige raciocínio complexo, contexto longo ou criatividade.

### SLM x LLM

| Critério | SLM | LLM |
|----------|-----|-----|
| **Parâmetros** | Geralmente de 1 a 13 bilhões | De centenas de bilhões a trilhões |
| **Latência** | Baixa, podendo chegar a milissegundos quando roda localmente | Maior, já que normalmente depende de chamadas a servidores na nuvem |
| **Custo de inferência** | Baixo, cerca de uma ordem de grandeza menor em alto volume | Alto, e cresce rápido com o volume de requisições |
| **Amplitude de tarefas** | Restrita: muito bom em tarefas delimitadas de um domínio | Ampla: generalista, lida com assuntos e tarefas variados |
| **Privacidade** | Pode rodar on-premise, na borda ou em nuvem privada, sem dados saírem da empresa | Normalmente consumido via API de terceiros, o que exige cuidado com dados sensíveis |
| **Fine-tuning** | Mais barato e rápido de ajustar para um domínio específico | Caro e complexo; na prática, costuma ser usado como vem |

### Na nossa plataforma

**Onde um SLM bastaria:** classificar a intenção da mensagem do cliente no início do atendimento (por exemplo, segunda via, status de pedido ou reclamação) para direcionar ao fluxo certo. É uma tarefa fechada, repetitiva, de altíssimo volume e que precisa ser rápida.

**Onde seria necessário um LLM:** responder dúvidas abertas do cliente consultando documentos variados (RAG), ou avaliar a qualidade de uma conversa inteira, entendendo contexto, tom e se o problema foi realmente resolvido. Essas tarefas exigem raciocínio, contexto longo e flexibilidade para lidar com entradas imprevisíveis.

---

## Material de estudo

### 1. O problema que o SLM resolve

Um LLM grande é como um centro de usinagem universal: faz qualquer peça, mas custa caro por hora, ocupa espaço e você paga por capacidade que quase nunca usa. Num atendimento com 100 mil mensagens por dia, a maior parte das perguntas é repetitiva ("segunda via", "status do pedido", "horário de funcionamento"). Mandar tudo isso para o modelo mais caro é usar o centro de usinagem para furar chapa.

O SLM é a máquina dedicada: faz menos coisas, mas faz aquelas muito bem, rápido e barato. A pergunta de engenharia deixa de ser "qual é o melhor modelo?" e passa a ser "qual é o menor modelo que resolve esta tarefa com a qualidade exigida?".

Não existe um corte oficial de tamanho. Na prática, o mercado chama de SLM o que cabe numa GPU comum ou num notebook, o que hoje significa algo até a faixa de 10 a 15 bilhões de parâmetros.

### 2. Onde cada modelo fica no espectro

![Espectro de tamanho dos modelos, do SLM ao LLM](espectro-slm-llm.png)

O que define se um modelo "cabe" em algum lugar é a memória, e a conta é simples: **parâmetros × bytes por parâmetro**. Rodei o cálculo abaixo para ver a diferença na prática (conta só os pesos; o uso real é maior por causa do cache de contexto e da própria execução):

```python
"""Quanta memória um modelo precisa só para carregar os pesos, conforme a precisão."""

BYTES_POR_PARAMETRO = {"FP16": 2.0, "INT8": 1.0, "INT4": 0.5}
modelos = {"SLM 3B": 3e9, "SLM 8B": 8e9, "SLM 14B": 14e9, "LLM 70B": 70e9, "LLM 400B": 400e9}

print(f"{'Modelo':<10}" + "".join(f"{p:>11}" for p in BYTES_POR_PARAMETRO))
for nome, parametros in modelos.items():
    linha = f"{nome:<10}"
    for precisao, b in BYTES_POR_PARAMETRO.items():
        gb = parametros * b / 1e9
        linha += f"{gb:>8.1f} GB"
    print(linha)
```

Saída:

```
Modelo           FP16       INT8       INT4
SLM 3B         6.0 GB     3.0 GB     1.5 GB
SLM 8B        16.0 GB     8.0 GB     4.0 GB
SLM 14B       28.0 GB    14.0 GB     7.0 GB
LLM 70B      140.0 GB    70.0 GB    35.0 GB
LLM 400B     800.0 GB   400.0 GB   200.0 GB
```

A leitura é direta: um SLM de 8B quantizado em 4 bits ocupa cerca de 4 GB e roda numa placa de vídeo comum ou num notebook. Um modelo de 400B, mesmo comprimido, exige um servidor com várias GPUs.

**Exemplos de SLMs abertos em nov/2026** (tamanhos informados pelos próprios fabricantes):

| Família | Tamanhos pequenos | Observação |
|---|---|---|
| Qwen3 (Alibaba) | 0,6B a 8B | Vários idiomas, incluindo português |
| Gemma 4 (Google, abr/2026) | E2B, E4B e 12B | Os menores foram pensados para celular e notebook |
| Phi-4-mini (Microsoft) | 3,8B | Forte em raciocínio para o tamanho |
| Ministral 3 (Mistral, dez/2025) | 3B, 8B e 14B | Obtidos por destilação e poda de um modelo maior |
| Llama 3.2 (Meta) | 1B e 3B | Feitos para rodar no próprio dispositivo |

### 3. Como se chega a um modelo pequeno e bom

![Destilação, quantização e poda](tecnicas-de-compressao.png)

- **Destilação (*distillation*):** um modelo grande (professor) gera respostas e probabilidades, e o pequeno (aluno) aprende a imitá-las. O exemplo clássico é o DistilBERT: 40% menor e 60% mais rápido que o BERT, mantendo 97% da capacidade de compreensão de linguagem. A família Ministral 3 foi criada assim, alternando poda e destilação a partir de um modelo maior.
- **Quantização (*quantization*):** guardar cada peso com menos bits. É o que permite rodar um 8B em 4 GB. É também a base do QLoRA, que ajusta modelos quantizados em 4 bits numa única GPU.
- **Poda (*pruning*):** remover pesos, neurônios ou camadas que pouco contribuem e reajustar o que sobrou.
- **Ajuste fino (atividade 12):** é o que transforma um SLM genérico num especialista da tarefa. Um modelo pequeno ajustado com chamados reais pode empatar com um LLM genérico naquela tarefa específica, mas só naquela.

### 4. O padrão que mais aparece em produção: o roteador

![Roteador SLM e LLM, com simulação de custo](roteador-slm-llm.png)

Na prática, a escolha raramente é "SLM ou LLM". O desenho mais comum é usar os dois em cascata (*cascade* ou *routing*): o SLM recebe tudo, resolve o que é simples e sobe para o LLM só o que é aberto, ambíguo ou de baixa confiança.

O artigo do FrugalGPT (Stanford) testou essa ideia: chamar primeiro o modelo mais barato e só subir quando a resposta não passa num avaliador. Nos testes deles, a cascata igualou o melhor LLM individual com até 98% menos custo. Em 2025, pesquisadores da NVIDIA defenderam no artigo "Small Language Models are the Future of Agentic AI" que a maior parte das chamadas de um agente são tarefas repetitivas e estreitas, perfeitas para SLMs, com o LLM reservado para o que exige raciocínio amplo.

### 5. A conta do roteador, em Python

Para entender de onde vem a economia, simulei um dia de atendimento. Os preços são **hipotéticos** (o LLM custando 20 vezes o SLM), só para mostrar a mecânica:

```python
"""Roteador SLM -> LLM: quanto custa mandar tudo para o LLM x usar o SLM primeiro.

Preços HIPOTÉTICOS, por 1.000 mensagens, só para mostrar a conta.
"""
CUSTO_SLM = 0.10      # por 1.000 mensagens
CUSTO_LLM = 2.00      # por 1.000 mensagens (20x o SLM)
MENSAGENS_DIA = 100_000


def custo_dia(fracao_que_sobe_para_llm: float) -> float:
    lotes = MENSAGENS_DIA / 1000
    # o SLM roda em todas as mensagens (é ele que classifica e decide)
    custo = lotes * CUSTO_SLM
    # só uma parte sobe para o LLM
    custo += lotes * fracao_que_sobe_para_llm * CUSTO_LLM
    return custo


so_llm = (MENSAGENS_DIA / 1000) * CUSTO_LLM
print(f"Tudo no LLM:              {so_llm:8.2f} por dia")
for fracao in (0.5, 0.3, 0.2, 0.1):
    c = custo_dia(fracao)
    print(f"SLM + {int(fracao * 100):>2}% sobe para LLM: {c:8.2f} por dia  (economia de {1 - c / so_llm:.0%})")
```

Saída:

```
Tudo no LLM:                200.00 por dia
SLM + 50% sobe para LLM:   110.00 por dia  (economia de 45%)
SLM + 30% sobe para LLM:    70.00 por dia  (economia de 65%)
SLM + 20% sobe para LLM:    50.00 por dia  (economia de 75%)
SLM + 10% sobe para LLM:    30.00 por dia  (economia de 85%)
```

Dois aprendizados. Primeiro, a economia depende quase toda da **fração que sobe**, então é essa a métrica a acompanhar. Segundo, a frase da tabela da entrega ("cerca de uma ordem de grandeza menor") é uma estimativa típica e não um número medido: a diferença real depende dos preços de cada fornecedor, de onde o SLM roda (API, nuvem própria ou máquina local) e do volume. Com os preços reais na mão, a conta acima responde em segundos.

### 6. Armadilhas e boas práticas

- **Escolher pelo ranking geral.** Benchmark público mede tarefa genérica. O que importa é o desempenho no seu conjunto de testes, com mensagens reais (anonimizadas).
- **Esquecer o português.** Muitos SLMs são treinados majoritariamente em inglês. Teste com gírias, erros de digitação e mensagens curtas, que é o que o cliente realmente escreve.
- **Quantizar sem medir.** 8 bits costuma perder pouco; 4 bits pode perder mais em algumas tarefas. Compare antes e depois no mesmo conjunto de testes.
- **Roteador sem saída de emergência.** Se o SLM não tem confiança, a mensagem precisa subir para o LLM ou para um humano, nunca receber um palpite.
- **Contar só o custo por token.** Rodar SLM próprio tem custo de infraestrutura, monitoramento e atualização. Às vezes um SLM via API sai mais barato que manter um servidor.
- **Achar que local significa seguro.** Rodar na empresa resolve a saída de dados, mas os guardrails da atividade 14 continuam necessários.

### 7. Como medir

| Métrica | O que responde |
|---|---|
| Acurácia ou F1 por intenção | O SLM acerta a tarefa? Em quais classes ele erra mais? |
| Latência p50 e p95 | O tempo de resposta típico e o dos piores casos |
| Custo por 1.000 mensagens | Quanto custa cada caminho, já com infraestrutura |
| Taxa de escalonamento | Que fração sobe para o LLM; se crescer, algo mudou na demanda |
| Qualidade após escalonar | O LLM resolveu o que o SLM não conseguiu? |
| Memória ocupada | Cabe no hardware disponível, com folga para o pico |

### 8. Conexão com as outras atividades e com os meus projetos

- **04 · LLM:** o SLM usa a mesma arquitetura Transformer e o mesmo pré-treino, só que em escala menor.
- **05 · Tokens:** custo e latência crescem com os tokens; um SLM cobra menos por cada um.
- **08 · Engenharia de prompt:** modelos pequenos são mais sensíveis ao prompt; instruções curtas e exemplos ajudam mais.
- **11 · RAG:** dá para usar um SLM para gerar a resposta a partir de trechos recuperados, quando a pergunta é bem delimitada.
- **12 · Fine-tuning:** é o passo que faz o SLM virar especialista.
- **UrbanIQ:** a classificação das solicitações dos cidadãos (buraco, iluminação, coleta) é exatamente o tipo de tarefa fechada e de alto volume em que um SLM faria sentido, com o LLM reservado para os relatos longos e ambíguos.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| SLM (*Small Language Model*) | Modelo de linguagem pequeno, que cabe em hardware comum |
| Parâmetros | Os pesos que o modelo aprendeu; medem o tamanho dele |
| Destilação (*distillation*) | Treinar um modelo pequeno para imitar um grande |
| Quantização (*quantization*) | Guardar os pesos com menos bits para ocupar menos memória |
| Poda (*pruning*) | Remover partes do modelo que pouco contribuem |
| FP16, INT8, INT4 | Precisões numéricas: 16, 8 ou 4 bits por peso |
| Inferência local (*on-device*, *edge*) | Rodar o modelo no próprio aparelho ou servidor da empresa |
| Roteamento (*routing*) | Decidir qual modelo atende cada mensagem |
| Cascata (*cascade*) | Tentar o modelo barato primeiro e subir só quando necessário |
| Taxa de escalonamento | Fração das mensagens que sobe para o modelo maior |
| Pesos abertos (*open weights*) | Modelo cujos pesos podem ser baixados e rodados por conta própria |

### Fontes

- [Sanh et al. (2019): DistilBERT, a distilled version of BERT](https://arxiv.org/abs/1910.01108)
- [Chen, Zaharia e Zou (2023): FrugalGPT](https://arxiv.org/abs/2305.05176)
- [Belcak et al. (NVIDIA, 2025): Small Language Models are the Future of Agentic AI](https://arxiv.org/abs/2506.02153)
- [Dettmers et al. (2023): QLoRA, Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314)
- [Qwen Team (2025): Qwen3 Technical Report](https://arxiv.org/abs/2505.09388)
- [Google: Gemma 4 model card](https://ai.google.dev/gemma/docs/core/model_card_4)
- [Microsoft (2025): Phi-4-Mini Technical Report](https://arxiv.org/abs/2503.01743)
- [Mistral AI: Introducing Mistral 3](https://mistral.ai/news/mistral-3)
- [Mistral AI (2026): Ministral 3 (Cascade Distillation)](https://arxiv.org/abs/2601.08584)
- [Meta: Llama 3.2, modelos para borda e dispositivos móveis](https://ai.meta.com/blog/llama-3-2-connect-2024-vision-edge-mobile-devices/)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Quanto de memória, aproximadamente, um modelo de 8 bilhões de parâmetros precisa só para os pesos em INT4?

- A) 1 GB
- B) 32 GB
- C) 16 GB
- D) 4 GB

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: D.** INT4 usa meio byte por parâmetro: 8 bilhões × 0,5 byte = 4 GB.

- **A)** 1 GB caberia num modelo de 2B em INT4, não de 8B.
- **B)** 32 GB corresponderia a 4 bytes por parâmetro (FP32), que nem entrou na tabela.
- **C)** 16 GB é o tamanho do mesmo modelo em FP16 (2 bytes por parâmetro).

</details>

### Pergunta 2

Num roteador SLM → LLM, qual métrica mais influencia a economia final?

- A) A temperatura usada no SLM
- B) O número de parâmetros do LLM
- C) A fração de mensagens que sobe para o LLM
- D) O idioma das mensagens

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** Na simulação, sair de 50% para 10% de escalonamento levou a economia de 45% para 85%. É essa fração que precisa ser medida.

- **A)** A temperatura não muda o custo por mensagem.
- **B)** O tamanho do LLM afeta o preço unitário, mas quem define quanto se paga no total é quantas mensagens chegam até ele.
- **D)** O idioma muda um pouco a contagem de tokens, mas não é o fator principal do roteador.

</details>

### Pergunta 3

Qual técnica treina um modelo pequeno para imitar as respostas e probabilidades de um modelo grande?

- A) Destilação
- B) Quantização
- C) RAG
- D) Poda

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: A.** Na destilação, o modelo grande é o professor e o pequeno é o aluno. O DistilBERT é o exemplo clássico.

- **B)** Quantização reduz os bits de cada peso, sem professor nem aluno.
- **C)** RAG traz documentos para o contexto na hora da pergunta. Não muda o modelo.
- **D)** Poda remove partes do próprio modelo. Ela costuma ser combinada com destilação, mas é outra técnica.

</details>

---

[← 05 · Tokens, janela de contexto e temperatura](../05-tokens-janela-de-contexto-e-temperatura/) · [Índice da trilha](../) · [07 · Modelos de decisão: Jev e Laya →](../07-modelos-de-decisao-jev-e-laya/)
