# 07 · Modelos de decisão: Jev e Laya

Quadro comparando LLM, SLM e modelo de decisão, mais um mapa mental com três decisões que cabem em um modelo de decisão e duas que exigem um LLM. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

### LLM x SLM x Modelo de decisão

| Critério | LLM | SLM | Modelo de decisão (Jev / Laya) |
|----------|-----|-----|-------------------------------|
| **O que devolve** | Texto livre, gerado token a token | Texto livre, gerado token a token (em domínio mais restrito) | Valor tipado: uma opção de uma lista (Choice), uma nota numa escala (Score) ou uma probabilidade de sim/não (Noul), sempre com probabilidade e confiança |
| **Custo** | O mais alto: paga entrada e saída, e a saída custa caro | Bem menor; rodando localmente, o custo vira infraestrutura | O mais baixo: o Jev cobra só a entrada (saída grátis); o Laya é open source e roda na sua máquina |
| **Velocidade** | Segundos | Rápido, principalmente local | Milissegundos (todas as perguntas respondidas em paralelo, numa única chamada) |
| **Quando usar** | Precisa gerar texto, explicar, raciocinar em várias etapas ou lidar com o imprevisto | Tarefas de texto delimitadas, alto volume e dados que não podem sair da empresa | A resposta cabe numa lista, numa nota ou num sim/não, e a decisão se repete milhares de vezes |

### Mapa mental

![Mapa mental: decisões para modelo de decisão e para LLM](mapa-mental.png)

Versão em PDF: [mapa-mental.pdf](mapa-mental.pdf)

**Cabem em um modelo de decisão**
1. **Qual é a intenção da mensagem?** (Choice: 2ª via, status do pedido, cancelamento, reclamação, outro) → direciona para o fluxo certo.
2. **Qual o nível de frustração do cliente?** (Score: calmo, irritado, muito bravo) → nota alta prioriza ou transborda.
3. **O cliente pediu para falar com um humano?** (Noul: probabilidade de 0 a 1) → acima de 0,8, transfere para um atendente.

**Exigem um LLM**
1. **Responder uma dúvida aberta**, consultando manuais e políticas (RAG) e escrevendo uma resposta clara e personalizada.
2. **Resumir o atendimento no transbordo**, explicando ao atendente humano o que aconteceu e o que já foi tentado.

---

## Material de estudo

### 1. O problema que o modelo de decisão resolve

Boa parte das chamadas de LLM em produção não precisa de um parágrafo, precisa de **uma decisão**: "isso é urgente?", "qual equipe atende?", "essa resposta está correta?". Usar um LLM para isso tem três custos:

- **Lento:** o LLM gera token por token, então até um simples JSON leva tempo.
- **Caro:** paga-se entrada e saída, e em alto volume a conta cresce rápido.
- **Frágil:** a saída é texto, que precisa ser interpretado (parsing), pode quebrar o formato e não traz uma probabilidade confiável.

O modelo de decisão nasce para esse formato de problema: **um julgamento rápido, repetido milhares de vezes, cuja resposta é um único valor.**

### 2. System 1 x System 2

A TypeSafe chama o Jev de **System One Model**, em referência ao livro *Rápido e Devagar* (Daniel Kahneman):

| | System 1 | System 2 |
|---|----------|----------|
| No humano | Julgamento rápido e automático (ler o humor de alguém pelo rosto) | Raciocínio lento e trabalhoso (resolver uma conta difícil) |
| Na IA | **Modelo de decisão**: resposta imediata, tipada | **LLM**: pensa token a token, gera texto, raciocina em etapas |

Os dois se complementam. O sistema bem desenhado usa o System 1 para triar e o System 2 só quando precisa.

### 3. Como funciona: state + perguntas tipadas

Toda chamada tem o mesmo formato: um **state** (o contexto, em texto ou JSON) e um conjunto de **perguntas tipadas**.

| Primitiva | Pergunta | Devolve |
|-----------|----------|---------|
| **Choice** | Qual destas opções? | A opção escolhida, a probabilidade de cada opção e uma confiança |
| **Score** | Em que nível desta escala? | Uma nota, a probabilidade de cada nível e uma confiança |
| **Noul** | Isto é verdade? | Uma probabilidade de 0 a 1 (o nome vem de *Bernoulli*) |

Exemplo (adaptado da documentação da TypeSafe):

```json
{
  "state": "Estou tentando pagar a fatura há 3 dias e dá erro. Preciso resolver HOJE.",
  "model": "jev-1.13.0",
  "questions": {
    "intencao": {
      "type": "choice",
      "instructions": "Qual é o assunto principal da mensagem",
      "criteria": {
        "segunda_via": "Pedido de boleto ou fatura",
        "pagamento": "Problema ao pagar",
        "cancelamento": "Quer cancelar o serviço"
      }
    },
    "frustracao": {
      "type": "score",
      "instructions": "Quão frustrado o cliente parece",
      "criteria": ["Calmo", "Irritado, mas educado", "Muito bravo"]
    },
    "urgente": {
      "type": "noul",
      "instructions": "A mensagem transmite urgência"
    }
  }
}
```

Resposta (ilustrativa):

```json
{
  "answers": {
    "intencao":   { "choice": "pagamento", "probabilities": { "segunda_via": 0.08, "pagamento": 0.90, "cancelamento": 0.02 }, "confidence": 0.81 },
    "frustracao": { "score": 1.4, "confidence": 0.77 },
    "urgente":    { "noul": 0.97 }
  }
}
```

Não há texto para interpretar: `intencao.choice` é sempre uma das chaves que você definiu, e `urgente.noul` é um número que você compara com um limite (threshold).

**Por que é tão rápido:** o modelo lê o state uma vez e responde todas as perguntas na mesma passada, em paralelo, sem gerar texto. Por isso, no Jev, a saída é gratuita.

**Probabilidade x confiança:** a probabilidade diz *qual* é a resposta; a confiança diz *se vale agir* sobre ela. Boa prática: agir acima de um limite e escalar (para um LLM ou um humano) abaixo dele.

**Calibração:** um modelo bem calibrado que diz "0,9" em 100 casos deve acertar cerca de 90. O Jev é treinado com um método chamado RLCD (*Reinforcement Learning for Calibrated Decisions*) justamente para isso. Mesmo assim, calibração deve ser **testada no seu caso de uso**, não assumida.

### 4. Onde ele entra na arquitetura

![Arquitetura: mensagem, modelo de decisão, resposta tipada, código e destinos](arquitetura.png)

O padrão é sempre o mesmo: **uma etapa gera o state, o modelo de decisão julga, e o seu código age.** A regra de negócio (o que fazer com a resposta) fica no código, nunca dentro do modelo.

Usos comuns: classificar e rotear mensagens, roteamento de modelos (mandar para um modelo barato ou caro conforme a dificuldade), reranking de resultados de busca, checar se uma citação realmente apoia a afirmação, filtrar tentativas de prompt injection e avaliar se uma ação de um agente é perigosa antes de executá-la.

### 5. Jev x Laya

| | Jev (TypeSafe) | Laya |
|---|----------------|------|
| Tipo | Serviço hospedado, pesos fechados, acesso por API | Open source (Apache 2.0), roda localmente |
| Modelo | Arquitetura própria da TypeSafe | Baseado em ModernBERT, cerca de 421 milhões de parâmetros |
| Custo | US$ 0,042 por milhão de tokens de entrada; saída grátis | Sem custo de licença; você paga a infraestrutura (GPU/CPU) |
| Latência | ~70 a 500 ms | ~33 ms por decisão em uma GPU (dado do próprio projeto) |
| Precisão | Em geral mais preciso "de fábrica" | Varia por tarefa; cai bastante em listas com muitas opções; melhora muito com fine-tuning |
| Privacidade | Dados vão para a API da TypeSafe | Dados ficam na sua infraestrutura |
| Compatibilidade | API `/v1/systemone` | Fala a mesma API: dá para trocar mudando a URL |

Resumo: **Jev** para começar rápido e com mais precisão; **Laya** quando os dados não podem sair da empresa, quando o volume torna a API cara, ou quando você quer ajustar o modelo para o seu domínio.

### 6. Armadilhas e limitações

- **"Não alucina" ≠ "não erra".** O modelo nunca devolve algo fora das opções que você definiu, mas pode escolher a opção errada.
- **Leitura literal:** responde exatamente o que você perguntou, não o que você quis dizer. Escreva critérios claros e inclua os casos de fronteira.
- **Contas, contagens e datas:** não é calculadora. Faça a matemática no código.
- **Perguntas indiretas (várias etapas):** perdem precisão. Quebre em perguntas menores.
- **State grande e com ruído:** informação irrelevante atrapalha. Mande só o necessário.
- **Conteúdo malicioso:** instruções escondidas no texto podem influenciar a resposta. Critérios específicos e testes ajudam.
- **Não gera texto:** para escrever, explicar ou criar, use um LLM.
- **A probabilidade pode estar mal calibrada:** avalie com dados reais antes de confiar nos limites.

### 7. Boas práticas para produção

1. Comece com **uma decisão só**, com critérios bem literais.
2. Compare com o que você usa hoje (LLM, regra ou humano) em **pelo menos 100 exemplos reais**.
3. Defina **limites (thresholds)** e um caminho de escalonamento para os casos de baixa confiança.
4. **Fixe a versão** do modelo (ex.: `jev-1.13.0`, não `jev-latest`) para o comportamento não mudar sem aviso.
5. Monitore a taxa de acerto e a distribuição das probabilidades ao longo do tempo.

### 8. Na prática, em Python: do JSON à ação e o teste de calibração

As boas práticas 3 e 5 (limites e monitoramento) ficam mais claras em código. O script abaixo faz duas coisas: transforma a resposta tipada da seção 3 numa ação, com a regra de negócio no código, e testa a calibração de dois modelos **simulados** (os dados são gerados aleatoriamente, não vêm do Jev nem do Laya). Rodei o script e a saída é a real.

```python
"""Modelo de decisão na prática: (1) transformar a resposta tipada em ação e
(2) testar se a confiança do modelo é calibrada."""
import random

# ---------- 1. Do JSON à ação: a regra de negócio fica no código ----------
resposta = {  # a resposta ilustrativa da seção 3
    "intencao":   {"choice": "pagamento", "confidence": 0.81},
    "frustracao": {"score": 1.4, "confidence": 0.77},
    "urgente":    {"noul": 0.97},
}

LIMITE_CONFIANCA = 0.70   # abaixo disso, não age sozinho
LIMITE_URGENCIA = 0.80


def decidir(r: dict) -> str:
    if r["intencao"]["confidence"] < LIMITE_CONFIANCA:
        return "escalar para LLM ou humano (confiança baixa)"
    fila = {"segunda_via": "autoatendimento", "pagamento": "financeiro",
            "cancelamento": "retenção"}[r["intencao"]["choice"]]
    if r["urgente"]["noul"] >= LIMITE_URGENCIA or r["frustracao"]["score"] >= 1.5:
        return f"fila {fila}, prioridade alta"
    return f"fila {fila}, prioridade normal"


print("Ação:", decidir(resposta))
resposta["intencao"]["confidence"] = 0.55
print("Ação com confiança 0,55:", decidir(resposta))

# ---------- 2. Teste de calibração com dados simulados ----------
# Dois modelos hipotéticos dizem a mesma confiança, mas um acerta de acordo
# com o que diz e o outro é "convencido" (acerta 15 pontos a menos).
random.seed(42)


def simular(n: int, penalidade: float):
    casos = []
    for _ in range(n):
        conf = random.uniform(0.5, 1.0)
        acertou = random.random() < max(0.0, conf - penalidade)
        casos.append((conf, acertou))
    return casos


def tabela_e_ece(casos, faixas=((0.5, 0.7), (0.7, 0.9), (0.9, 1.0))):
    ece = 0.0
    linhas = []
    for a, b in faixas:
        grupo = [(c, ok) for c, ok in casos if a <= c < b or (b == 1.0 and c == 1.0)]
        conf_media = sum(c for c, _ in grupo) / len(grupo)
        acerto = sum(ok for _, ok in grupo) / len(grupo)
        ece += len(grupo) / len(casos) * abs(conf_media - acerto)
        linhas.append(f"  {a:.1f}-{b:.1f}: diz {conf_media:.0%}, acerta {acerto:.0%}")
    return linhas, ece


for nome, pen in (("calibrado", 0.0), ("convencido", 0.15)):
    linhas, ece = tabela_e_ece(simular(5000, pen))
    print(f"\nModelo {nome}  (ECE = {ece:.3f})")
    print("\n".join(linhas))
```

Saída:

```
Ação: fila financeiro, prioridade alta
Ação com confiança 0,55: escalar para LLM ou humano (confiança baixa)

Modelo calibrado  (ECE = 0.005)
  0.5-0.7: diz 60%, acerta 59%
  0.7-0.9: diz 80%, acerta 80%
  0.9-1.0: diz 95%, acerta 94%

Modelo convencido  (ECE = 0.161)
  0.5-0.7: diz 60%, acerta 43%
  0.7-0.9: diz 80%, acerta 63%
  0.9-1.0: diz 95%, acerta 83%
```

O que a saída mostra:

- **A mesma resposta muda de destino só pela confiança.** Com 0,81 o código age sozinho; com 0,55 escala. O modelo nunca decide a fila: quem decide é o dicionário no código, que o time de negócio consegue ler e auditar.
- **Dois modelos que "dizem" a mesma confiança podem valer coisas muito diferentes.** O convencido diz 95% e acerta 83%. Se o limite de 0,70 tivesse sido escolhido com base no que ele diz, muita decisão errada passaria sem escalar.
- **ECE** (*Expected Calibration Error*) resume a tabela num número: a distância média entre o que o modelo diz e o que ele acerta, ponderada pelo tamanho de cada faixa. Perto de zero é bom. É esse o teste da boa prática 2, feito com 100 ou mais exemplos reais rotulados no lugar dos simulados.

### 9. Vocabulário para reunião

| Termo | Significado |
|-------|-------------|
| Typed output / saída tipada | Resposta com formato garantido (opção, número ou probabilidade) |
| Calibration / calibração | Quanto as probabilidades batem com a realidade |
| ECE (*Expected Calibration Error*) | Distância média entre a confiança declarada e o acerto real |
| Threshold / limiar | Valor de corte a partir do qual o sistema age |
| Routing / roteamento | Decidir para onde vai a mensagem (fluxo, modelo ou humano) |
| Reranking | Reordenar resultados de busca por relevância |
| Human in the loop | Humano entra quando o modelo não tem confiança suficiente |
| Escalation / transbordo | Passar o caso para um nível acima (LLM mais forte ou atendente) |

### 10. Conexão com um projeto real: o score de prioridade do UrbanIQ

No [UrbanIQ](https://github.com/Ant4rez/UrbanIq), cada chamado urbano recebe um **score de prioridade de 0 a 100**, calculado por uma fórmula ponderada (risco, tempo em aberto, reiterações e um bônus de equidade para territórios que pedem pouco), e o sistema usa esse número para priorizar o atendimento.

| | Score do UrbanIQ | Modelo de decisão (Jev / Laya) |
|---|---|---|
| Natureza | **Regra determinística**: fórmula com pesos definidos por pessoas | **Modelo aprendido**: julgamento treinado com dados |
| Entrada | Campos estruturados (categoria, datas, contagem de reiterações) | Texto livre ou JSON (o state) |
| Saída | Um número de 0 a 100 | Opção, nota ou probabilidade, com confiança |
| Explicabilidade | Total: dá para mostrar a conta | Parcial: mostra probabilidades, não o "porquê" |
| O que faz bem | Combinar números de forma transparente e auditável | Entender a linguagem do cidadão |

**A parte interessante é que eles se completam.** Um modelo de decisão poderia ler a descrição livre do chamado ("tem um fio caído na frente da escola") e extrair o que a fórmula precisa: o nível de risco (Score), se é reiteração de outro chamado (Noul) e a subcategoria certa (Choice). A fórmula do UrbanIQ continuaria fazendo a conta no código. É exatamente a boa prática do Jev: **o modelo julga, a matemática fica no código.**

### Fontes

- [InfoQ: TypeSafe AI Releases Jev](https://www.infoq.com/news/2026/10/typesafe-ai-jev-released/)
- [Firecrawl: What Is Jev? Inside TypeSafe's Decision-Only AI Model](https://www.firecrawl.dev/blog/what-is-jev)
- [Laya vs. TypeSafe Jev (Laya Studio)](https://laya.studio/blog/laya-vs-typesafe-jev-choosing-your-system-1-decision-model)
- [Laya: The Open-Source Jev Alternative, Benchmarked Honestly (Flowtivity)](https://flowtivity.ai/blog/laya-open-source-jev-alternative/)
- [Type-Safe Is Not Error-Free (arXiv)](https://arxiv.org/pdf/2609.26758)
- [Guo et al. (2017): On Calibration of Modern Neural Networks](https://arxiv.org/abs/1706.04599)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Qual é a principal vantagem de um modelo de decisão sobre um LLM para classificar 100 mil mensagens por dia?

- A) Ele devolve uma resposta tipada, com probabilidade, rápido e sem texto para interpretar
- B) Ele escreve respostas mais naturais
- C) Ele não precisa de nenhum critério
- D) Ele nunca erra

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: A.** A resposta é sempre uma das opções definidas, com probabilidade e confiança. Isso elimina o parsing frágil e reduz custo e latência.

- **B)** Modelo de decisão não gera texto. Para escrever, usa-se um LLM.
- **C)** Ele responde exatamente o que foi perguntado, então critérios claros são ainda mais importantes.
- **D)** "Não alucina" não é "não erra": ele pode escolher a opção errada.

</details>

### Pergunta 2

No teste de calibração da seção 8, o modelo "convencido" diz 95% e acerta 83%. Qual o risco disso?

- A) Nenhum, porque 83% ainda é alto
- B) O ECE ficar negativo
- C) Decisões erradas passarem sem escalar, porque o limite foi escolhido com base numa confiança inflada
- D) O modelo ficar mais lento

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** Se a confiança declarada é maior que a real, o limite de 0,70 deixa passar casos que deveriam ir para um humano ou um LLM.

- **A)** O problema não é o acerto absoluto, é a distância entre o que o modelo diz e o que ele acerta.
- **B)** O ECE é uma média de distâncias absolutas, então nunca é negativo.
- **D)** Calibração não tem relação com velocidade.

</details>

### Pergunta 3

Onde deve ficar a regra "mensagem de pagamento com urgência vai para a fila do financeiro com prioridade alta"?

- A) No treinamento do modelo
- B) No código que recebe a resposta tipada
- C) Na descrição de cada opção (criteria)
- D) Dentro do prompt do modelo de decisão

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** O modelo julga e o código age. Assim a regra é auditável, versionada e muda sem retreinar nada.

- **A)** Treinar a regra no modelo exigiria retreino a cada mudança de política.
- **C)** Os criteria descrevem as opções para o modelo escolher bem. A ação tomada depois é decisão do sistema.
- **D)** Colocar regra de negócio no modelo a torna difícil de auditar e de mudar.

</details>

---

[← 06 · SLM (Small Language Models)](../06-slm-small-language-models/) · [Índice da trilha](../) · [08 · Engenharia de prompt →](../08-engenharia-de-prompt/)
