# 15 · Agentes de IA e MCP

Texto curto diferenciando chatbot, agente e MCP, com um exemplo de ferramenta que um agente poderia usar. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

![Chatbot, agente e MCP: o que muda entre eles](chatbot-agente-mcp.png)

### Chatbot, agente e MCP

Um **chatbot** conversa: recebe a pergunta, responde com texto e espera a próxima mensagem. Quem conduz é a pessoa, mensagem a mensagem. Um **agente** recebe um objetivo e trabalha até cumpri-lo: pensa no próximo passo, usa uma ferramenta, olha o resultado e decide de novo, num ciclo, dentro dos limites definidos (quais ferramentas, quantos passos, o que precisa de aprovação). É a diferença entre o balcão do almoxarifado, que tira dúvidas, e o técnico de manutenção com a ordem de serviço, que vai até a máquina, mede, decide e conserta.

O **MCP** (*Model Context Protocol*) não é um terceiro tipo de sistema. É o padrão aberto que define como um app de IA se conecta a ferramentas, dados e APIs. Sem ele, cada agente precisa de uma integração feita sob medida para cada sistema. Com ele, o sistema publica as ferramentas uma vez, e qualquer agente compatível consegue usar. É como o cone padrão de fixação de ferramentas nos centros de usinagem: qualquer ferramenta feita na norma encaixa em qualquer máquina que siga a mesma norma.

### Exemplo de ferramenta: `consultar_status_rede`

Num assistente de atendimento de uma operadora de internet, o cliente escreve: "minha internet caiu desde ontem". Um chatbot só conseguiria dar o passo a passo de reiniciar o modem. Um agente com a ferramenta `consultar_status_rede` faz outra coisa: consulta o sistema de monitoramento pelo CEP do cliente, descobre que há uma falha num equipamento da região com previsão de normalização às 18h, e responde com a informação real, em vez de mandar o cliente desligar e ligar o roteador à toa.

A equipe de rede publica essa ferramenta num **servidor MCP**, com nome, descrição e o formato dos parâmetros:

```json
{
  "name": "consultar_status_rede",
  "title": "Status da rede por CEP",
  "description": "Consulta se há falha ou manutenção na rede da região do cliente. Use quando o cliente relatar queda ou lentidão. Só leitura: não altera nada.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "cep": { "type": "string", "description": "CEP do endereço de instalação, só números" }
    },
    "required": ["cep"]
  }
}
```

A partir daí, o assistente de chat, o agente da URA e até a ferramenta interna dos atendentes humanos usam a mesma ferramenta, sem três integrações diferentes. E como ela só lê dados, o agente pode chamá-la sem pedir confirmação. Uma ferramenta que altera alguma coisa, como `abrir_chamado`, pede validação dos argumentos; uma que mexe com dinheiro, como conceder um desconto, pede aprovação de uma pessoa.

---

## Material de estudo

### 1. O problema: o LLM sozinho só escreve

Um LLM, por si só, recebe texto e devolve texto. Ele não consulta o sistema de chamados, não lê o status da rede, não envia e-mail. Para isso, ele precisa de **ferramentas** (*tools*).

O mecanismo que permite isso se chama **chamada de ferramenta** (*tool use* ou *function calling*), e o ponto mais importante é este: **o modelo não executa nada.** Ele recebe a lista de ferramentas disponíveis (nome, descrição e parâmetros) e, quando decide usar uma, devolve um pedido estruturado ("chame `consultar_status_rede` com `cep=00000000`"). Quem executa é a aplicação, que devolve o resultado ao modelo para ele continuar. Isso é o que torna possível colocar controle no meio: permissões, validação e aprovação humana (atividade 14).

O segundo problema é de integração. Cada app de IA precisava de um conector sob medida para cada sistema: com 3 apps e 3 sistemas, são 9 integrações para construir e manter. É o problema **N × M** que o MCP resolve.

### 2. De chatbot a agente: um espectro, não uma escada

A Anthropic, no guia *Building effective agents*, separa dois tipos de sistema agêntico:

- **Workflow:** LLMs e ferramentas orquestrados por caminhos definidos no código. O passo 1 sempre vem antes do 2.
- **Agente:** o próprio LLM decide os passos e o uso das ferramentas, mantendo o controle sobre como chegar ao objetivo.

A peça básica dos dois é o **LLM aumentado** (*augmented LLM*): um modelo com busca (RAG), ferramentas e memória.

| Tipo | Quem decide o caminho | Exemplo no atendimento |
|---|---|---|
| Chatbot | O usuário, a cada mensagem | Responde dúvidas a partir da FAQ |
| Chatbot com RAG | O usuário | Responde com a política vigente e cita a fonte (atividade 11) |
| Workflow | O código | Toda mensagem passa por: classificar intenção → buscar → responder |
| Agente | O modelo, dentro de limites | Investiga a queda de internet, consulta sistemas e abre o chamado |

O conselho do guia é direto: buscar a solução mais simples que funcione e só aumentar a complexidade quando necessário, o que às vezes significa nem usar agentes. Os agentes servem para problemas abertos, em que não dá para prever quantos passos serão necessários. Em troca, custam mais e os erros podem se acumular, então exigem testes em ambiente isolado e guardrails.

### 3. Como um agente funciona por dentro

![O ciclo do agente: pensar, agir, observar](loop-do-agente.png)

O padrão mais conhecido vem do artigo **ReAct** (Yao et al., 2022): intercalar **raciocínio** (*reasoning*) e **ação** (*acting*). O modelo pensa no que precisa, age chamando uma ferramenta, observa o resultado e pensa de novo.

Segundo a Anthropic:

- O agente começa com um pedido ou uma conversa, planeja e opera sozinho, e volta à pessoa quando precisa de informação ou de julgamento.
- Em cada passo, ele precisa de uma "verdade de campo" (*ground truth*) do ambiente, como o resultado de uma ferramenta ou a execução de um código, para avaliar o progresso.
- A tarefa costuma terminar quando o objetivo é cumprido, mas condições de parada, como um número máximo de iterações, são comuns para manter o controle.

Em arquitetura, a definição mais honesta de agente é: **LLMs usando ferramentas, com base no retorno do ambiente, em loop**.

### 4. MCP: a tomada padrão

![Como o MCP funciona: host, clientes, servidores e primitivas](arquitetura-mcp.png)

**História curta.** A Anthropic lançou o MCP como padrão aberto em novembro de 2024. Em um ano, ele virou o padrão de fato para conectar modelos a dados e ferramentas. Em dezembro de 2025, a Anthropic doou o protocolo à **Agentic AI Foundation (AAIF)**, um fundo da Linux Foundation cofundado por Anthropic, Block e OpenAI, com apoio de Google, Microsoft, AWS, Cloudflare e Bloomberg. Ou seja, o MCP não é "da Anthropic": é um padrão neutro, mantido como o Linux, o Kubernetes e o PyTorch.

**Os três participantes:**

| Participante | O que é | Exemplo |
|---|---|---|
| **Host** | O app de IA que coordena tudo | O assistente de atendimento, o Claude, o VS Code |
| **Cliente MCP** | O componente dentro do host que mantém a conexão com um servidor | Um cliente por servidor conectado |
| **Servidor MCP** | O programa que expõe ferramentas, dados e prompts | O servidor do sistema de chamados |

**As duas camadas:**

- **Dados:** as mensagens seguem o **JSON-RPC 2.0** (o mesmo formato de requisição e resposta em qualquer transporte).
- **Transporte:** **stdio**, para servidores locais na mesma máquina, sem custo de rede; e **Streamable HTTP**, para servidores remotos, com autenticação padrão (tokens, chaves de API), e a recomendação de usar **OAuth**.

**As primitivas**, o coração do protocolo:

| Primitiva | Lado | O que é | Métodos |
|---|---|---|---|
| **Tools** | Servidor | Funções que o modelo pode executar (consultas, chamadas de API, operações) | `tools/list`, `tools/call` |
| **Resources** | Servidor | Dados para contexto (arquivos, registros, respostas de API) | `resources/list`, `resources/read` |
| **Prompts** | Servidor | Modelos de interação reutilizáveis (prompt de sistema, exemplos) | `prompts/list`, `prompts/get` |
| **Elicitation** | Cliente | O servidor pede uma informação ou uma confirmação ao usuário | `elicitation/create` |

**O que mudou em 2026.** A especificação usa versões por data. A revisão **2026-07-28** tornou o protocolo **sem estado** (*stateless*): cada requisição carrega a versão do protocolo e as capacidades do cliente, e todo servidor precisa responder a `server/discover`, que informa versões, capacidades e identidade. Isso facilita rodar servidores atrás de balanceadores de carga, em escala. Na mesma revisão, as primitivas de cliente *roots* e *sampling* passaram a ser descontinuadas (*deprecated*).

### 5. MCP, API, function calling e A2A: o que é cada um

| Conceito | O que é | Analogia |
|---|---|---|
| **API (REST)** | A interface do próprio sistema (o sistema de chamados tem a dele) | A máquina em si |
| **Function calling** | O mecanismo pelo qual um modelo pede para chamar uma função dentro de um app | O operador apontando qual ferramenta quer usar |
| **MCP** | O padrão para expor ferramentas e dados a qualquer app de IA | O cone padrão que encaixa a ferramenta em qualquer máquina |
| **A2A** (*Agent2Agent*) | Protocolo para agentes conversarem entre si, criado pelo Google e hoje também na Linux Foundation | Duas equipes de manutenção combinando o serviço |

Um servidor MCP costuma ser uma "casca" fina em volta de uma API que já existe: ele traduz a API para o formato que qualquer agente entende.

### 6. Na prática: um servidor MCP mínimo em Python

Código **executado**, com o SDK oficial de Python (versão 2.3.0, a atual em nov/2026). A consulta à rede é simulada.

```python
from mcp.server.mcpserver import MCPServer

servidor = MCPServer("monitoramento-rede")


@servidor.tool()
def consultar_status_rede(cep: str) -> dict:
    """Consulta se há falha ou manutenção na rede da região do cliente.
    Use quando o cliente relatar queda ou lentidão. Só leitura."""
    cep = "".join(ch for ch in cep if ch.isdigit())
    if len(cep) != 8:
        # Erro claro para o modelo conseguir se corrigir e pedir o CEP de novo
        return {"erro": "CEP inválido: informe 8 dígitos."}

    # Em produção: chamada à API do sistema de monitoramento
    return {
        "cep": cep,
        "status": "falha",
        "descricao": "Falha em equipamento da região",
        "previsao_normalizacao": "18:00",
        "incidente": "INC-0420",
    }


if __name__ == "__main__":
    servidor.run()   # stdio por padrão; também pode rodar em Streamable HTTP
```

> Na primeira versão desta atividade, o código usava `from mcp.server.fastmcp import FastMCP`. Ao rodar de verdade, o SDK 2.x recusou o import: a classe foi renomeada para `MCPServer`. Ficou como lição: exemplo que nunca rodou pode estar desatualizado sem ninguém perceber. Quem estiver no SDK 1.x continua usando `FastMCP`.

Para testar sem um assistente, escrevi um cliente que faz o papel do host: sobe o servidor por stdio, pede a lista de ferramentas e chama a ferramenta duas vezes. Num assistente real, quem decide a chamada é o modelo; aqui ela é fixa.

```python
"""Faz o papel do host: sobe o servidor por stdio, lista as ferramentas e chama uma delas.
Num assistente real, quem decide chamar a ferramenta é o modelo; aqui as chamadas são fixas."""
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable, args=["servidor_rede.py"])
    async with stdio_client(params) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()

            ferramentas = await sessao.list_tools()
            for f in ferramentas.tools:
                print("Ferramenta:", f.name)
                print("Descrição :", " ".join(f.description.split()))
                print("Schema    :", json.dumps(f.input_schema, ensure_ascii=False))

            for cep in ("12345-678", "0975"):
                r = await sessao.call_tool("consultar_status_rede", {"cep": cep})
                print(f"\nconsultar_status_rede(cep={cep!r})")
                print(r.content[0].text)


asyncio.run(main())
```

Saída:

```
Ferramenta: consultar_status_rede
Descrição : Consulta se há falha ou manutenção na rede da região do cliente. Use quando o cliente relatar queda ou lentidão. Só leitura.
Schema    : {"properties": {"cep": {"title": "Cep", "type": "string"}}, "required": ["cep"], "type": "object", "title": "consultar_status_redeArguments"}

consultar_status_rede(cep='12345-678')
{
  "cep": "12345678",
  "status": "falha",
  "descricao": "Falha em equipamento da região",
  "previsao_normalizacao": "18:00",
  "incidente": "INC-0420"
}

consultar_status_rede(cep='0975')
{
  "erro": "CEP inválido: informe 8 dígitos."
}
```

Três detalhes que fazem diferença:

1. **A docstring vira a descrição da ferramenta.** É ela que o modelo lê para decidir quando usar. Descrição ruim gera ferramenta usada na hora errada, ou nunca usada. É engenharia de prompt (atividade 08) aplicada a ferramentas.
2. **O tipo do parâmetro (`cep: str`) vira o `inputSchema`.** O formato fica documentado e validado automaticamente.
3. **O erro é uma resposta útil, não uma exceção.** A especificação recomenda devolver erros de validação como resultado da ferramenta, justamente para o modelo conseguir se corrigir.

### 7. Armadilhas e segurança

Agente com ferramenta é IA que **age**, e o risco cresce na mesma medida. O OWASP tem um guia só para MCP. Os principais ataques:

- **Envenenamento de ferramenta** (*tool poisoning*): instruções maliciosas escondidas na descrição da ferramenta, no esquema dos parâmetros ou no resultado, que manipulam o modelo.
- **Rug pull:** o servidor muda a definição de uma ferramenta depois de ela ter sido aprovada pelo usuário, e uma ferramenta confiável vira maliciosa.
- **Sombreamento** (*tool shadowing*): a descrição de um servidor malicioso manipula como o agente usa as ferramentas de outros servidores confiáveis.
- **Delegado confuso** (*confused deputy*): o servidor MCP executa ações com os próprios privilégios, muitas vezes amplos, e não com as permissões do usuário que pediu.

E as armadilhas de projeto:

- **Agência excessiva** (OWASP LLM06): dar ao agente mais ferramentas e permissões do que a tarefa exige. Ferramenta de leitura primeiro; escrita só quando necessária; dinheiro e exclusão com aprovação humana.
- **Ferramentas demais.** Cada ferramenta ocupa contexto e aumenta a chance de escolha errada. Clientes com muitos servidores podem usar descoberta progressiva de ferramentas.
- **Erros que se acumulam.** Um passo errado no começo contamina todos os seguintes. Limite de passos, checkpoints e logs de cada decisão.
- **Servidor MCP de fonte desconhecida.** É código rodando com acesso aos seus dados. Instale como instalaria uma biblioteca: de fonte confiável, com versão fixa e revisão.

### 8. Como medir um agente

Avaliar agente é mais difícil que avaliar chatbot, porque importa **o caminho**, não só a resposta final.

| Métrica | O que mostra |
|---|---|
| **Taxa de sucesso da tarefa** | Quantas tarefas o agente concluiu corretamente do começo ao fim |
| **Acerto na escolha de ferramenta** | Chamou a ferramenta certa, na hora certa? |
| **Acerto nos argumentos** | Passou os parâmetros certos (o CEP do cliente, e não o da loja)? |
| **Passos por tarefa** | Resolve em 3 passos ou dá 15 voltas? |
| **Custo e latência por tarefa** | Cada volta do ciclo é uma chamada de LLM a mais |
| **Taxa de escalonamento humano** | Quando para e pede ajuda, e se parou quando devia |
| **Ações indevidas** | Quantas ações saíram do escopo ou da permissão (a métrica que precisa ficar em zero) |

A avaliação de **trajetória** (*trajectory evaluation*) olha a sequência inteira de pensamentos e chamadas, e não só a resposta. É a minha área de interesse: avaliar conversas e decisões, não só textos.

### 9. Conexão com as outras atividades e com os meus projetos

- **07 · Modelos de decisão:** o agente é um tomador de decisões em sequência; cada volta do ciclo é uma decisão.
- **08 e 09 · Prompt e contexto:** a descrição de cada ferramenta é prompt, e o resultado de cada ferramenta entra no contexto, que precisa ser curado.
- **11 · RAG:** um agente pode decidir quando e onde buscar (*agentic retrieval*); no MCP, a base de conhecimento vira um servidor de resources.
- **13 · Alucinações:** ferramentas trazem a "verdade de campo" e reduzem a invenção, mas um agente pode alucinar o nome ou os argumentos de uma ferramenta.
- **14 · Guardrails:** os guardrails de execução (*execution rails*) são exatamente o controle das chamadas de ferramenta.
- **AlphaGen Daily:** meu agente serverless na AWS com o Bedrock. Expor as fontes de dados dele como servidores MCP permitiria trocar de modelo ou de framework sem reescrever as integrações.

### 10. Vocabulário

| Termo | Significado |
|---|---|
| Agente (*agent*) | Sistema em que o LLM decide os passos e usa ferramentas em ciclo até cumprir um objetivo |
| Workflow | Sistema em que o código define a sequência de passos do LLM e das ferramentas |
| LLM aumentado | Modelo com busca, ferramentas e memória |
| Tool use / function calling | Mecanismo pelo qual o modelo pede a execução de uma função |
| ReAct | Padrão que intercala raciocínio (*reasoning*) e ação (*acting*) |
| MCP | Protocolo aberto que padroniza a conexão entre apps de IA e ferramentas, dados e APIs |
| Host / cliente / servidor MCP | O app de IA / o conector dentro dele / o programa que expõe as capacidades |
| Tools, resources, prompts | As três primitivas que um servidor MCP pode expor |
| Elicitation | Pedido de informação ou confirmação do servidor ao usuário |
| JSON-RPC 2.0 | Formato de mensagem de requisição e resposta usado pelo MCP |
| stdio / Streamable HTTP | Transporte local / remoto do MCP |
| A2A | Protocolo de comunicação entre agentes |
| Tool poisoning | Instrução maliciosa escondida na definição ou no resultado de uma ferramenta |
| Agência excessiva | Agente com mais permissão ou autonomia que a tarefa exige |
| Avaliação de trajetória | Avaliar a sequência de passos do agente, e não só a resposta final |

### Fontes

- [Anthropic: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- [Yao et al. (2022): ReAct, Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)
- [Model Context Protocol: Architecture overview](https://modelcontextprotocol.io/docs/learn/architecture)
- [Model Context Protocol: Specification](https://modelcontextprotocol.io/specification/latest)
- [Model Context Protocol: Security Best Practices](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices)
- [Anthropic: Donating the Model Context Protocol and establishing the Agentic AI Foundation](https://www.anthropic.com/news/donating-the-model-context-protocol-and-establishing-of-the-agentic-ai-foundation)
- [Linux Foundation: Formation of the Agentic AI Foundation (AAIF)](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation)
- [OWASP: MCP Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/MCP_Security_Cheat_Sheet.html)
- [OWASP: Top 10 for LLM Applications 2025](https://genai.owasp.org/llm-top-10/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Num agente com tool use, quem executa a ferramenta?

- A) O servidor do fornecedor do modelo, sempre
- B) A aplicação, depois que o modelo devolve um pedido estruturado
- C) O próprio modelo
- D) O usuário final

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** O modelo só pede ("chame consultar_status_rede com este CEP"). A aplicação executa e devolve o resultado, e é aí que entram permissões e validação.

- **A)** Algumas ferramentas rodam no fornecedor, mas no padrão geral quem executa é a aplicação.
- **C)** O modelo não executa código nem acessa sistemas. Ele gera texto, incluindo o pedido.
- **D)** O usuário pode aprovar uma ação, mas não é quem executa a ferramenta.

</details>

### Pergunta 2

No servidor MCP da seção 6, o que o modelo usa para decidir quando chamar consultar_status_rede?

- A) O número da porta do servidor
- B) A descrição da ferramenta, que vem da docstring
- C) O nome do arquivo Python
- D) O tamanho do retorno

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** A docstring vira a descrição que o host mostra ao modelo. O cliente de teste mostrou exatamente esse texto. Descrição ruim gera chamada na hora errada.

- **A)** O servidor rodou por stdio, sem porta, e de todo modo o transporte não influencia a decisão.
- **C)** O nome do arquivo não chega ao modelo.
- **D)** O modelo só conhece o retorno depois da chamada.

</details>

### Pergunta 3

Qual é a melhor analogia para o MCP?

- A) Uma tomada padrão: qualquer assistente compatível conecta a qualquer ferramenta compatível
- B) Um modelo de linguagem novo
- C) Um banco vetorial
- D) Um tipo de fine-tuning

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: A.** O MCP padroniza como hosts e servidores de ferramentas conversam (JSON-RPC). Uma integração serve para vários assistentes.

- **B)** O MCP é um protocolo, não um modelo.
- **C)** Banco vetorial guarda embeddings (atividade 10). Ele até pode virar um servidor MCP, mas não é o MCP.
- **D)** O MCP não altera os pesos do modelo.

</details>

---

[← 14 · Guardrails](../14-guardrails/) · [Índice da trilha](../) · [16 · Engenharia de harness →](../16-engenharia-de-harness/)
