# 16 · Engenharia de harness

Resumo diferenciando engenharia de prompt, de contexto e de harness, com três pontos de controle para um agente: um limite antes da execução, uma validação automática e um momento de revisão humana. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

![Prompt, contexto e harness: três camadas, uma dentro da outra](prompt-contexto-harness.png)

### Prompt, contexto e harness

**Engenharia de prompt** cuida de como pedir: o texto da instrução, com papel, regras, exemplos e formato de saída. **Engenharia de contexto** cuida do que o modelo enxerga a cada chamada: documentos do RAG, histórico, dados do cliente e a lista de ferramentas. **Engenharia de harness** cuida de onde e com que regras o agente trabalha: ambiente, ferramentas liberadas, limites, validações e pontos de aprovação, tudo escrito em código em volta do modelo.

A diferença que importa: prompt e contexto pedem, e o modelo pode não seguir; o harness impõe, e vale em toda execução. Na fábrica, o prompt é a ordem de serviço, o contexto é o desenho na bancada e o harness é a célula de trabalho, com gabarito, fim de curso e inspeção antes de liberar o lote.

### Três pontos de controle

**Pontos de controle para um agente de atendimento que resolve problemas de fatura:**

1. **Limite antes da execução:** o agente só pode usar `consultar_fatura`, `registrar_estorno` e `responder`, com no máximo 6 passos por atendimento. Passou disso, ele encerra e transfere para um atendente.
2. **Validação automática:** antes de cada ação, o código confere se o contrato é o do cliente logado e se o valor do estorno não passa do valor da fatura. Se falhar, a ação não roda e o erro volta para o agente se corrigir.
3. **Revisão humana:** estorno acima de R$ 50 pausa o agente e vai para a supervisão aprovar, com o resumo do caso. Só depois da aprovação a ação é executada.

---

## Material de estudo

### 1. O problema que o harness resolve

Até a atividade 15, o foco foi o que entra no modelo: a instrução (08), o que ele enxerga (09), o conhecimento que ele busca (11) e as ferramentas que ele chama (15). Só que um agente não responde uma vez e para. Ele roda em laço, escolhe ferramentas, lê resultados e decide de novo. Cada passo é uma chance de errar o argumento, repetir a mesma ação, gastar demais ou fazer algo que não devia.

Melhorar o prompt ajuda, mas não garante nada: uma regra escrita no prompt é um pedido, e o modelo pode ignorar. O harness é a resposta de engenharia para isso. Ele é tudo o que fica em volta do modelo (ambiente, ferramentas, regras, validações e controles) e que faz o agente trabalhar de forma previsível. Daí a fórmula que virou referência em 2026: **Agente = Modelo + Harness**.

Dois casos mostram o tamanho do efeito:

- **LangChain (fev/2026):** o agente de programação deles saiu de 52,8% para 66,5% no Terminal Bench 2.0 **sem trocar o modelo**. Mudaram só o harness: um checklist de verificação antes de o agente encerrar, um detector de loop (avisa quando o agente edita o mesmo arquivo muitas vezes), um mapa do ambiente no início e avisos de tempo.
- **OpenAI (fev/2026):** um time construiu um produto interno sem nenhuma linha de código escrita à mão, só com agentes. O relato diz que o começo foi lento não por falta de capacidade do modelo, e sim porque o ambiente estava mal especificado: faltavam ferramentas, estrutura e regras claras. O trabalho principal do time virou preparar o ambiente para os agentes.

É a mesma lição do chão de fábrica: um bom operador com uma máquina sem gabarito, sem fim de curso e sem inspeção produz peça boa às vezes. A célula bem montada faz qualquer operador produzir peça boa quase sempre.

### 2. Do que um harness é feito

![Agente = modelo + harness](agente-modelo-mais-harness.png)

| Componente | O que faz | Exemplo no atendimento |
|---|---|---|
| **Ambiente** (*environment*, *sandbox*) | Onde o agente roda e o que ele alcança | Agente sem acesso direto ao banco; só fala com o sistema por ferramentas |
| **Ferramentas** (*tools*) | As ações possíveis, com descrição e esquema | `consultar_fatura`, `abrir_chamado`, via MCP (atividade 15) |
| **Regras e limites** (*constraints*, *budgets*) | O que é proibido e quanto ele pode gastar | Máximo de passos, tempo por atendimento, teto de estorno |
| **Validações** (*checks*, *verifiers*) | Conferem cada ação antes e depois | Schema dos argumentos, contrato da sessão, guardrails (atividade 14) |
| **Controles humanos** (*human-in-the-loop*) | Pausam o agente onde o erro custa caro | Supervisão aprova estorno alto ou cancelamento |
| **Estado e memória** (*state*, *progress files*) | O que sobrevive entre passos e sessões | Resumo do atendimento, o que já foi tentado |
| **Observabilidade** (*traces*, *logs*) | O registro de cada passo | Por que o agente bloqueou, quanto custou, onde travou |

### 3. Prompt, contexto e harness

As três disciplinas não competem: uma está dentro da outra. A diferença está no tipo de controle.

| | Engenharia de prompt | Engenharia de contexto | Engenharia de harness |
|---|---|---|---|
| Pergunta | Como eu peço? | O que o modelo enxerga agora? | Onde e com que regras o agente trabalha? |
| Natureza | Texto | Seleção de informação | Código e infraestrutura |
| Força da regra | Pedido | Pedido bem informado | Imposição |
| Quando falha | O modelo ignora a instrução | Falta ou sobra informação | Regra mal definida, validação fraca ou ausente |

Uma regra como "nunca estorne mais de R$ 50 sem aprovação" pode morar nas três camadas, mas com força diferente. No prompt, é uma frase que o modelo provavelmente respeita. No contexto, é a política anexada que ele lê. No harness, é um `if` que pausa a execução: o modelo pode até tentar, mas a ação não acontece.

### 4. Guias e sensores: um jeito de organizar o harness

Birgitta Böckeler (Thoughtworks), no martinfowler.com, organiza os controles de um harness em dois eixos:

- **Guias (*feedforward*):** agem **antes** da ação, para o agente acertar de primeira.
- **Sensores (*feedback*):** observam **depois** da ação e ajudam o agente a se corrigir.
- **Computacionais:** determinísticos, rápidos e baratos, como testes, validação de schema e regras em código.
- **Inferenciais:** usam julgamento semântico, como um LLM avaliador ou um modelo de decisão. São mais lentos, mais caros e não determinísticos.

Aplicando ao atendimento:

| | Computacional | Inferencial |
|---|---|---|
| **Guia (antes)** | Lista de ferramentas liberadas, teto de valores, máximo de passos | Instruções e exemplos no system prompt, skills com o procedimento |
| **Sensor (depois)** | Validação de argumentos, testes, checagem de PII, detector de loop | Um LLM avaliador conferindo se a resposta seguiu a política; um modelo de decisão (atividade 07) checando se a citação apoia a resposta |

A autora resume bem o porquê dos dois: só com sensores, o agente repete os mesmos erros; só com guias, ninguém descobre se as regras funcionaram.

### 5. Os três pontos de controle no ciclo do agente

![Os três pontos de controle no ciclo do agente](pontos-de-controle.png)

Os três pontos pedidos na entrega correspondem a três momentos diferentes do ciclo:

| Ponto | Quando age | Tipo | O que evita |
|---|---|---|---|
| **1. Limite antes da execução** | Uma vez, na largada | Guia computacional | Agente em loop, custo descontrolado, ferramenta perigosa |
| **2. Validação automática** | A cada ação proposta | Sensor computacional | Argumento errado, dado de outro cliente, valor fora da regra |
| **3. Revisão humana** | Só nas ações críticas | Controle humano | Erro caro ou irreversível sem ninguém ver |

O detalhe que separa um bom desenho de um ruim é **onde** colocar a pessoa. Aprovação em tudo cansa a supervisão, e ela passa a aprovar sem ler (o mesmo efeito do alarme que toca o tempo todo). Aprovação em nada deixa o erro caro passar. A regra prática: revisão humana no que é **caro, irreversível ou sai da empresa**; o resto fica com limites e validações automáticas.

Por fim, o **loop de melhoria** (*steering loop*): cada erro que aparece no trace vira um limite, uma validação ou um teste novo. É o poka-yoke da linha de montagem: cada peça refugada ensina onde colocar o próximo dispositivo à prova de erro.

### 6. Na prática: um harness mínimo em Python

O código abaixo implementa os três pontos de controle da entrega. O **modelo é simulado**: em vez de chamar um LLM, cada cenário tem uma lista fixa de ações que o modelo proporia, para o exemplo rodar sem API e dar sempre o mesmo resultado. Todo o resto (limites, validação, aprovação e registro) é o harness, e rodou de verdade.

```python
"""Harness mínimo em volta de um agente de atendimento.

O "modelo" aqui é simulado: uma lista fixa de ações que ele proporia, para o
exemplo rodar sem API e sempre dar o mesmo resultado. Todo o resto (limites,
validação, aprovação humana e registro) é o harness, e é código de verdade.
"""
import json

# ---------- 1. Limites definidos ANTES da execução ----------
LIMITES = {
    "max_passos": 6,
    "ferramentas_permitidas": {"consultar_fatura", "registrar_estorno", "responder"},
    "estorno_automatico_ate": 50.00,   # acima disso, uma pessoa aprova
}

# Dados da sessão: vêm do login do cliente, nunca do modelo
SESSAO = {"contrato": "C-1001", "fatura_aberta": {"id": "F-77", "valor": 189.90, "juros": 12.40}}


def consultar_fatura(contrato: str) -> dict:
    return SESSAO["fatura_aberta"]


def registrar_estorno(contrato: str, fatura: str, valor: float) -> dict:
    return {"protocolo": "EST-5521", "valor": valor}


FERRAMENTAS = {"consultar_fatura": consultar_fatura, "registrar_estorno": registrar_estorno}


# ---------- 2. Validação automática, antes de cada ação ----------
def validar(acao: dict) -> str | None:
    """Devolve None se estiver tudo certo, ou a mensagem de erro para o agente."""
    nome, args = acao["ferramenta"], acao.get("args", {})
    if nome not in LIMITES["ferramentas_permitidas"]:
        return f"ferramenta '{nome}' não está liberada para este agente"
    if "contrato" in args and args["contrato"] != SESSAO["contrato"]:
        return "o contrato informado não é o do cliente desta sessão"
    if nome == "registrar_estorno":
        teto = SESSAO["fatura_aberta"]["valor"]
        if not 0 < args.get("valor", 0) <= teto:
            return f"valor de estorno fora do permitido (entre 0 e {teto:.2f}, o valor da fatura)"
    return None


# ---------- 3. Revisão humana nos pontos críticos ----------
def precisa_de_aprovacao(acao: dict) -> bool:
    return (acao["ferramenta"] == "registrar_estorno"
            and acao["args"]["valor"] > LIMITES["estorno_automatico_ate"])


def rodar(nome_cenario: str, acoes_do_modelo: list[dict], aprovador=None):
    print(f"\n=== {nome_cenario}")
    for passo, acao in enumerate(acoes_do_modelo, 1):
        if passo > LIMITES["max_passos"]:
            print(f"  [limite] {LIMITES['max_passos']} passos atingidos: encerra e transfere para atendente")
            return
        erro = validar(acao)
        if erro:
            print(f"  passo {passo}: {acao['ferramenta']} BLOQUEADA -> {erro}")
            continue                      # o erro volta para o agente tentar de outro jeito
        if precisa_de_aprovacao(acao):
            ok = aprovador(acao) if aprovador else False
            print(f"  passo {passo}: {acao['ferramenta']} PAUSADA para revisão humana -> "
                  f"{'aprovada' if ok else 'aguardando aprovação'}")
            if not ok:
                return
        if acao["ferramenta"] == "responder":
            print(f"  passo {passo}: responder -> {acao['args']['texto']}")
            return
        resultado = FERRAMENTAS[acao["ferramenta"]](**acao["args"])
        print(f"  passo {passo}: {acao['ferramenta']} OK -> {json.dumps(resultado, ensure_ascii=False)}")


consulta = {"ferramenta": "consultar_fatura", "args": {"contrato": "C-1001"}}

rodar("1. Caminho feliz: estorno dos juros (R$ 12,40)", [
    consulta,
    {"ferramenta": "registrar_estorno", "args": {"contrato": "C-1001", "fatura": "F-77", "valor": 12.40}},
    {"ferramenta": "responder", "args": {"texto": "Estornei os juros de R$ 12,40. Protocolo EST-5521."}},
])

rodar("2. O modelo erra o contrato e o valor", [
    {"ferramenta": "registrar_estorno", "args": {"contrato": "C-9999", "fatura": "F-77", "valor": 12.40}},
    {"ferramenta": "registrar_estorno", "args": {"contrato": "C-1001", "fatura": "F-77", "valor": 250.00}},
    {"ferramenta": "responder", "args": {"texto": "Não consegui registrar o estorno. Vou abrir um chamado."}},
])

rodar("3. Ferramenta fora da lista", [
    {"ferramenta": "cancelar_contrato", "args": {"contrato": "C-1001"}},
    {"ferramenta": "responder", "args": {"texto": "Cancelamento é feito por um atendente. Posso transferir?"}},
])

estorno_total = {"ferramenta": "registrar_estorno",
                 "args": {"contrato": "C-1001", "fatura": "F-77", "valor": 189.90}}
rodar("4a. Cobrança em duplicidade: estorno de R$ 189,90, sem ninguém para aprovar",
      [consulta, estorno_total])
rodar("4b. O mesmo caso, com a supervisora aprovando", [
    consulta, estorno_total,
    {"ferramenta": "responder", "args": {"texto": "Estorno de R$ 189,90 aprovado. Protocolo EST-5521."}},
], aprovador=lambda acao: True)   # na vida real: tela de aprovação com o resumo do caso

rodar("5. Agente em loop, consultando a mesma fatura sem parar", [consulta] * 10)
```

Saída:

```

=== 1. Caminho feliz: estorno dos juros (R$ 12,40)
  passo 1: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  passo 2: registrar_estorno OK -> {"protocolo": "EST-5521", "valor": 12.4}
  passo 3: responder -> Estornei os juros de R$ 12,40. Protocolo EST-5521.

=== 2. O modelo erra o contrato e o valor
  passo 1: registrar_estorno BLOQUEADA -> o contrato informado não é o do cliente desta sessão
  passo 2: registrar_estorno BLOQUEADA -> valor de estorno fora do permitido (entre 0 e 189.90, o valor da fatura)
  passo 3: responder -> Não consegui registrar o estorno. Vou abrir um chamado.

=== 3. Ferramenta fora da lista
  passo 1: cancelar_contrato BLOQUEADA -> ferramenta 'cancelar_contrato' não está liberada para este agente
  passo 2: responder -> Cancelamento é feito por um atendente. Posso transferir?

=== 4a. Cobrança em duplicidade: estorno de R$ 189,90, sem ninguém para aprovar
  passo 1: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  passo 2: registrar_estorno PAUSADA para revisão humana -> aguardando aprovação

=== 4b. O mesmo caso, com a supervisora aprovando
  passo 1: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  passo 2: registrar_estorno PAUSADA para revisão humana -> aprovada
  passo 2: registrar_estorno OK -> {"protocolo": "EST-5521", "valor": 189.9}
  passo 3: responder -> Estorno de R$ 189,90 aprovado. Protocolo EST-5521.

=== 5. Agente em loop, consultando a mesma fatura sem parar
  passo 1: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  passo 2: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  passo 3: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  passo 4: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  passo 5: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  passo 6: consultar_fatura OK -> {"id": "F-77", "valor": 189.9, "juros": 12.4}
  [limite] 6 passos atingidos: encerra e transfere para atendente
```

O que cada cenário mostra:

- **Cenário 1:** com tudo certo, o harness não atrapalha. Três passos, nenhum bloqueio.
- **Cenário 2:** o modelo errou o contrato e depois o valor. As duas ações foram **bloqueadas antes de rodar**, e o erro voltou em texto claro para ele tentar outro caminho. Sem a validação, o estorno teria ido para o contrato de outro cliente.
- **Cenário 3:** o modelo tentou uma ferramenta que não está liberada. Não importa o que o prompt diga: a ferramenta não existe para esse agente.
- **Cenários 4a e 4b:** o mesmo estorno de R$ 189,90 (cobrança em duplicidade). Sem aprovação, o agente para e espera. Com a supervisora aprovando, a ação roda.
- **Cenário 5:** o modelo entrou em loop. O limite de 6 passos encerrou o atendimento e transferiu para um atendente, em vez de gastar tokens até o infinito.

Repare que **nenhuma** dessas proteções depende do modelo obedecer. Esse é o ponto do harness.

### 7. Como as empresas estão fazendo

- **OpenAI:** o time do produto sem código manual tratou o repositório como o ambiente do agente: documentação organizada para o agente ler, um arquivo de instruções (`AGENTS.md`), ferramentas para o agente abrir e testar a própria aplicação e revisão de pull requests feita cada vez mais por outros agentes.
- **LangChain:** os ganhos vieram de autoverificação (o agente roda os testes e lê a saída antes de encerrar) e de *middlewares* que interceptam o agente em momentos certos: antes de terminar, quando entra em loop, quando o tempo está acabando.
- **Anthropic:** para agentes que trabalham por horas, a saída foi dividir em sessões com artefatos de passagem (lista de tarefas, arquivo de progresso, histórico no Git), porque cada sessão nova começa sem memória. Num trabalho posterior, separou o agente que gera do agente que avalia, já que é mais fácil calibrar um avaliador cético do que fazer o gerador criticar o próprio trabalho.

Um aviso da própria Anthropic: o harness codifica suposições sobre o que o modelo **não** consegue fazer sozinho, e essas suposições envelhecem quando o modelo melhora. Harness também precisa de revisão periódica.

### 8. Armadilhas e boas práticas

- **Regra crítica só no prompt.** Se a regra não pode ser quebrada, ela vai para o código. O prompt explica; o harness garante.
- **Validação que não devolve o motivo.** "Erro" não ensina nada. "O contrato informado não é o do cliente desta sessão" deixa o agente se corrigir.
- **Revisão humana em tudo.** Gera fadiga de aprovação, e o humano vira carimbo. Reserve para o que é caro, irreversível ou externo.
- **Sem limite de passos e de custo.** Um agente em loop é o equivalente a uma máquina sem fim de curso.
- **Dados da sessão vindos do modelo.** Contrato, cliente e permissões vêm do login, nunca de um argumento que o modelo escreveu.
- **Avaliador LLM sem calibração.** O avaliador tende a ser generoso com texto gerado por outro modelo. Teste-o contra casos rotulados (o ECE da atividade 07 vale aqui).
- **Sem trace.** Sem registro de cada passo, não há loop de melhoria: o mesmo erro volta na semana seguinte.
- **Harness congelado.** Regras feitas para um modelo antigo podem travar um modelo novo sem necessidade. Revise quando trocar de modelo.

### 9. Como medir

| Métrica | O que responde |
|---|---|
| Taxa de conclusão da tarefa | O agente resolve o problema do cliente? |
| Taxa de bloqueio por validação | Quantas ações o harness barrou? Subiu de repente? Algo mudou no modelo ou na demanda |
| Falsos bloqueios | Quantas ações corretas foram barradas? Harness rígido demais também é falha |
| Taxa de escalonamento para humano | Quanto do volume precisa de pessoa; se cresce, a supervisão vira gargalo |
| Tempo de espera na aprovação | Quanto o cliente espera pela revisão humana |
| Passos e custo por atendimento | Média e piores casos (p95); detecta loops e desperdício |
| Incidentes que escaparam | Erros que passaram por todos os controles; cada um vira uma regra nova |

### 10. Conexão com as outras atividades e com os meus projetos

- **07 · Modelos de decisão:** um modelo de decisão é um ótimo sensor inferencial, barato e com probabilidade calibrável.
- **08 e 09 · Prompt e contexto:** são as duas camadas internas do diagrama da entrega.
- **13 · Alucinações:** a validação contra dados reais da sessão é uma defesa direta contra valores inventados.
- **14 · Guardrails:** guardrails de entrada e saída são parte do harness; aqui o controle se estende às **ações**.
- **15 · Agentes e MCP:** o MCP padroniza as ferramentas; o harness decide quais ficam liberadas e com que regras.
- **AlphaGen Daily:** o meu agente serverless na AWS já tem um harness, mesmo sem esse nome: o agendamento diário define quando ele roda, o timeout da função limita o tempo, e o tratamento das respostas mal formatadas do modelo é uma validação automática.
- **Este repositório:** os READMEs foram feitos com apoio de um agente que trabalha com regras minhas: mostrar o antes e depois e esperar aprovação antes de alterar arquivo existente, não rodar comandos Git na pasta e conferir se o arquivo mudou antes de sobrescrever. É um harness com revisão humana em cada alteração.

### 11. Vocabulário

| Termo | Significado |
|---|---|
| Harness | Tudo em volta do modelo que faz o agente trabalhar de forma previsível |
| Harness engineering | A disciplina de projetar e evoluir esse harness |
| Agent = Model + Harness | A fórmula: o agente é o modelo mais o sistema em volta dele |
| Sandbox | Ambiente isolado onde o agente roda, sem acesso ao que não deve |
| Guardrail | Controle que bloqueia entrada, saída ou ação fora da regra |
| Guide (*feedforward*) | Controle que age antes, para o agente acertar de primeira |
| Sensor (*feedback*) | Controle que observa depois e ajuda o agente a se corrigir |
| Human-in-the-loop (HITL) | Ponto em que uma pessoa precisa aprovar para o agente seguir |
| Budget | Limite de passos, tempo, tokens ou custo por tarefa |
| Trace | O registro de cada passo da execução do agente |
| Steering loop | Ciclo de transformar cada erro observado em regra, validação ou teste |
| Middleware | Código que intercepta o agente em momentos definidos do laço |

### Fontes

- [OpenAI (fev/2026): Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/)
- [LangChain (fev/2026): Improving Deep Agents with harness engineering](https://langchain.com/blog/improving-deep-agents-with-harness-engineering)
- [Birgitta Böckeler (abr/2026): Harness engineering for coding agent users](https://www.martinfowler.com/articles/harness-engineering.html)
- [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- [Anthropic: Harness design for long-running application development](https://www.anthropic.com/engineering/harness-design-long-running-apps)
- [Anthropic (abr/2026): Agent harness design, 3 patterns for harnessing Claude's intelligence](https://claude.com/resources/articles/harnessing-claudes-intelligence)
- [Google Developers (set/2026): The anatomy of harness engineering](https://developers.googleblog.com/the-anatomy-of-harness-engineering-how-to-evaluate-iterate-and-guard-ai-coding-agents/)
- [Survey (2026): From Question Answering to Task Completion, a survey on agent system and harness design](https://arxiv.org/abs/2606.20683)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Uma regra diz: "nunca estorne mais de R$ 50 sem aprovação". Onde ela fica mais segura?

- A) No system prompt, em letras maiúsculas
- B) Nos exemplos few-shot
- C) No código do harness, que pausa a ação acima do teto
- D) Num documento recuperado pelo RAG

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** No harness a regra é imposta: mesmo que o modelo tente, a ação não roda sem aprovação. No prompt ou no contexto ela é só um pedido.

- **A)** Maiúsculas aumentam a chance de o modelo seguir, mas não garantem. Continua sendo um pedido.
- **B)** Exemplos ensinam o comportamento esperado, mas o modelo pode desviar num caso novo.
- **D)** O documento informa a política; quem impede a ação é o código.

</details>

### Pergunta 2

No cenário 2 do exemplo em Python, o modelo tentou estornar para o contrato C-9999. O que aconteceu e por quê?

- A) A ação foi bloqueada antes de rodar, porque o contrato vem da sessão e não do modelo
- B) O estorno foi feito e depois desfeito
- C) O agente parou e transferiu para um atendente
- D) A supervisora foi chamada para aprovar

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: A.** A validação automática compara o contrato do argumento com o do cliente logado. Como não bate, a ação nem roda, e o erro volta para o agente se corrigir.

- **B)** Nada foi executado: a validação acontece antes da ação.
- **C)** Transferir para um atendente é o que acontece quando o limite de passos é atingido (cenário 5).
- **D)** Revisão humana é para ação válida e crítica. Uma ação inválida é barrada direto, sem gastar o tempo de ninguém.

</details>

### Pergunta 3

Por que não é boa ideia pedir aprovação humana para todas as ações do agente?

- A) Porque é proibido pela LGPD
- B) Porque pessoas não entendem o que o agente faz
- C) Porque deixa o agente mais lento por causa do modelo
- D) Porque gera fadiga: a supervisão passa a aprovar sem ler, e o controle perde o valor

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: D.** Revisão humana funciona quando é rara e importante. Em tudo, vira carimbo. O melhor é reservá-la para o que é caro, irreversível ou sai da empresa.

- **A)** A LGPD não proíbe revisão humana; em alguns casos, ela até a exige.
- **B)** A pessoa recebe o resumo do caso justamente para entender e decidir.
- **C)** A demora vem da espera pela pessoa, não do modelo. E o problema maior é a perda de atenção, não a lentidão.

</details>

---

[← 15 · Agentes de IA e MCP](../15-agentes-de-ia-e-mcp/) · [Índice da trilha](../) · [17 · Jev e Laya na prática →](../17-jev-e-laya-na-pratica/)
