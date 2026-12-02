# 18 · GitHub Copilot no VS Code

Prints de uma sugestão de código aceita e de uma pergunta no chat sobre um repositório de treino, mais os três recursos do Copilot que pretendo usar no dia a dia. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

**Repositório de treino:** este próprio repositório (`ai-academy`), usando os arquivos da atividade 17. O Copilot estava ligado à conta da empresa no VS Code.

### 1. Sugestão de código aceita

Escrevi só o comentário e o `import json`. O Copilot sugeriu o resto (texto em cinza):

![Sugestão do Copilot em cinza, a partir do comentário](print-sugestao.png)

Aceitei com Tab. A sugestão que entrou no arquivo foi esta, salva sem alterações em [`exemplo_copilot.py`](exemplo_copilot.py):

![Sugestão aceita no arquivo](print-sugestao-aceita.png)

**O que aconteceu depois:** o código tem boa cara, mas não funciona. Rodando contra o `resultados.json` da atividade 17, dá `ZeroDivisionError`. O Copilot supôs que o arquivo era uma lista de dúvidas, quando é um dicionário (as dúvidas ficam em `"duvidas"` e o caminho em `"decisao"` → `"caminho"`). Repare também que a sugestão do primeiro print e a aceita no segundo **são diferentes**: o Copilot gerou outra versão entre um momento e outro, porque as sugestões não são determinísticas.

### 2. Pergunta no chat sobre o repositório

No modo **Ask**, anexei o `resultados.json` com `#` e perguntei por que o exemplo dava erro:

![Pergunta no chat do Copilot sobre o erro, com o arquivo anexado](print-chat.png)

**Conferindo a resposta:**

| O que o Copilot disse | Está certo? |
|---|---|
| Nenhuma das 4 chaves é encontrada, o total fica 0 e a divisão quebra | ✅ Correto |
| A solução é ler a lista `"duvidas"` e o campo `"decisao"` → `"caminho"` | ✅ Correto |
| "Primeira iteração: `resultado = {"ambiente": {...}}`" | ❌ Percorrer um dicionário devolve as **chaves** (o texto `"ambiente"`), não um dicionário. O `if c in resultado` testa se "pessoa" aparece dentro da palavra "ambiente" |
| (não mencionou) | ⚠️ O arquivo está na pasta 17; abrindo `"resultados.json"` a partir de outra pasta, o erro seria `FileNotFoundError` antes de tudo |

Com o contexto certo, o Copilot achou o problema em 11 segundos, mas explicou um passo de forma errada com cara de certa. A versão que funciona está em [`exemplo_corrigido.py`](exemplo_corrigido.py) e foi executada:

```text
pessoa       7  70%
agente_llm   2  20%
perguntar    1  10%
automatico   0  0%
```

### 3. Três recursos que pretendo usar no dia a dia

| # | Recurso | Por que no meu dia a dia |
|---|---|---|
| 1 | **Chat no modo Ask com `#file` e `#codebase`** | Entender código que eu não escrevi sem que nada seja alterado. Esta atividade mostrou a diferença que o contexto faz: sem o arquivo, o código veio errado; com ele, o Copilot achou o erro |
| 2 | **Instruções do projeto** (`.github/copilot-instructions.md`) | Escrever uma vez as regras do time (português, Conventional Commits, testes com pytest, nada de dado de cliente nos exemplos) e o Copilot passa a segui-las em todo pedido. É a engenharia de contexto da atividade 09 aplicada ao editor |
| 3 | **Revisão de código do Copilot nos pull requests** | Uma primeira revisão automática antes da revisão humana, para pegar o óbvio e deixar a pessoa focar no que importa. Liga direto com a atividade 02 |

---

## Material de estudo

### 1. O problema que o Copilot resolve

Boa parte do tempo de quem programa vai em código previsível: abrir arquivo, montar laço, tratar erro, escrever teste parecido com o anterior, lembrar a sintaxe de uma biblioteca. O Copilot ataca exatamente essa parte, dentro do editor, sem trocar de janela. O ganho real não está em "escrever por você", e sim em **diminuir o atrito**: você descreve a intenção e revisa, em vez de digitar tudo.

O risco é o mesmo de qualquer LLM (atividades 04 e 13): ele gera o que é **provável**, não o que é **verdadeiro**. A sugestão desta entrega prova isso: provável, bem escrita e errada.

### 2. As formas de usar

![As formas de usar o Copilot no VS Code](formas-de-usar-o-copilot.png)

| Forma | Atalho | Melhor uso | Cuidado |
|---|---|---|---|
| Sugestão inline (*ghost text*) | Tab aceita; Ctrl+→ aceita uma palavra | Código que você já sabe escrever | Aceitar sem ler |
| Próxima edição (*next edit suggestions*) | Tab | Mudanças em cadeia no mesmo arquivo | Conferir cada salto |
| Chat inline | Ctrl+I | Uma edição pontual, ali mesmo | Pedido vago gera edição vaga |
| Chat: Ask | Ctrl+Alt+I | Entender, comparar, planejar | Explicação errada com cara de certa |
| Chat: agente | seletor do modo | Tarefas com várias etapas e arquivos | Revisar o diff e os comandos antes de aprovar |

### 3. Contexto: o que o Copilot enxerga

O Copilot só sabe o que está no contexto da chamada (atividades 05 e 09). Por isso o mesmo pedido rende respostas tão diferentes:

| Como dar contexto | O que faz |
|---|---|
| Arquivo aberto e seleção | Entra automaticamente como contexto |
| `#file` (ou o botão **+ Add Context**) | Anexa arquivos específicos |
| `#codebase` | Procura no repositório os trechos relevantes (um RAG sobre o código, como na atividade 11) |
| Instruções do projeto | Regras fixas que entram em todo pedido |
| Servidores MCP | Ferramentas e dados externos (atividade 15) |

Nesta entrega, o mesmo modelo errou quando não viu o arquivo e acertou o diagnóstico quando o arquivo foi anexado.

### 4. O modo agente é um agente de verdade

![O Copilot no modo agente: modelo + harness](copilot-agente-harness.png)

No modo agente, o Copilot é exatamente o que estudamos nas atividades 15 e 16: um **modelo** que escolhe o próximo passo, **ferramentas** (ler e editar arquivos, rodar o terminal, servidores MCP) e um **harness** (aprovação antes de rodar comandos, diff para aceitar ou desfazer, pontos de retorno). O ponto de revisão humana é você.

O seletor de modelo também apareceu no print: esta conversa usou o **Claude Haiku 4.5**. Escolher um modelo menor e mais rápido para perguntas simples, e um maior para tarefas complexas, é a lógica do roteador da atividade 06.

### 5. Instruções do projeto, na prática

Um arquivo `.github/copilot-instructions.md` na raiz do repositório vira contexto fixo para o Copilot. Um exemplo do que eu colocaria (ilustrativo, ainda não criado):

```markdown
# Instruções para o Copilot neste repositório

- Responda e comente o código em português.
- Mensagens de commit no padrão Conventional Commits, em minúsculas.
- Em Python, use pathlib para caminhos e encoding="utf-8" ao abrir arquivos.
- Testes com pytest; todo código novo vem com pelo menos um teste.
- Nunca use nomes de clientes, dados reais ou links internos em exemplos.
```

Repare que a terceira regra teria evitado parte do erro desta entrega: com `pathlib`, o Copilot tenderia a montar o caminho até a pasta 17.

### 6. Armadilhas e boas práticas

- **Aceitar sem rodar.** Código sugerido é rascunho até ser executado. Esta entrega é a prova.
- **Pedir sem contexto.** Anexe o arquivo, cite o formato dos dados, diga o que existe.
- **Acreditar na explicação.** O chat pode errar um detalhe com confiança; confira o que importa.
- **Modo agente com aprovação automática.** Leia os comandos de terminal antes de aprovar; um `rm` ou um `git push` não tem desfazer fácil.
- **Dado sensível no chat.** Não cole credenciais, dados de clientes ou código de outro projeto. Use a conta e a licença da empresa no trabalho da empresa.
- **Esquecer de revisar o diff.** No modo agente, cada arquivo alterado aparece para aceitar ou desfazer: use isso.
- **Confundir velocidade com qualidade.** O tempo economizado escrevendo precisa sobrar para testar.

### 7. Como medir se está ajudando

| Métrica | Pergunta |
|---|---|
| Taxa de aceitação das sugestões | Quantas sugestões eu aceito? Muito baixa = pouco contexto; muito alta = talvez sem revisar |
| Retrabalho depois de aceitar | Quantas aceitas eu tive que corrigir? |
| Tempo até o primeiro teste passando | A tarefa ficou mais rápida do começo ao fim, não só na digitação? |
| Erros encontrados na revisão | O Copilot está trazendo bugs que a revisão pega? |

### 8. Conexão com as outras atividades

- **02 · Code review:** a revisão do Copilot nos pull requests é a primeira camada; a humana continua.
- **05 · Temperatura:** as duas sugestões diferentes para o mesmo comentário são a geração não determinística na prática.
- **09 · Contexto:** `#file`, `#codebase` e as instruções do projeto.
- **13 · Alucinações:** o código plausível e errado, e o detalhe errado na explicação.
- **15 e 16 · Agentes e harness:** o modo agente, com ferramentas, MCP e aprovações.
- **17 · Laya:** os dados reais usados como repositório de treino.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| Ghost text | A sugestão em cinza que aparece enquanto você digita |
| Next edit suggestions | Sugestões da próxima mudança, onde quer que ela seja no arquivo |
| Inline chat | Chat aberto dentro do editor, para uma edição pontual |
| Ask / Agent | Modos do chat: só responder, ou agir no projeto com ferramentas |
| Context | O que o Copilot enxerga em cada pedido |
| `#file` / `#codebase` | Formas de anexar arquivos ou procurar no repositório |
| Custom instructions | Regras do projeto que entram em todo pedido |
| Diff | A comparação do antes e depois de cada arquivo alterado |
| BYOK | Usar a sua própria chave de API de um provedor de modelos |

### Fontes

- [VS Code: visão geral do Copilot](https://code.visualstudio.com/docs/copilot/overview)
- [VS Code: configurar o GitHub Copilot e trocar de conta](https://code.visualstudio.com/docs/setup/copilot)
- [GitHub Docs: recursos do GitHub Copilot](https://docs.github.com/en/copilot/get-started/features)
- [GitHub Docs: matriz de recursos por IDE](https://docs.github.com/en/copilot/reference/copilot-feature-matrix)
- [Microsoft: extensão GitHub Copilot Chat para VS Code](https://github.com/microsoft/vscode-copilot-chat)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

O código aceito nesta entrega deu `ZeroDivisionError`. Qual foi a causa principal?

- A) O Copilot não entende Python
- B) O Copilot não viu o arquivo e supôs um formato que não era o real
- C) A temperatura estava alta demais
- D) O VS Code estava desatualizado

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** Sem o `resultados.json` no contexto, ele chutou que era uma lista. O código era plausível para o formato imaginado, e errado para o real.

- **A)** O código estava correto como Python; o erro foi de suposição sobre os dados.
- **C)** A variação explica sugestões diferentes, não o erro de formato.
- **D)** A versão do editor não influencia o que o modelo supõe sobre um arquivo.

</details>

### Pergunta 2

Você quer entender um código de outro squad sem risco de alterar nada. Qual é o melhor caminho?

- A) Modo agente com aprovação automática
- B) Chat no modo Ask, anexando os arquivos com `#file` ou usando `#codebase`
- C) Aceitar sugestões inline até entender
- D) Copiar o código para um chatbot externo

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** O modo Ask só responde, e o contexto anexado faz a resposta se basear no código real.

- **A)** O agente pode editar arquivos e rodar comandos; com aprovação automática, sem você ver.
- **C)** Sugestões completam código; não explicam o que já existe.
- **D)** Levar código da empresa para fora das ferramentas oficiais é risco de confidencialidade.

</details>

### Pergunta 3

Para que serve o arquivo `.github/copilot-instructions.md`?

- A) Para instalar o Copilot no repositório
- B) Para dar ao Copilot regras fixas do projeto, que entram em todo pedido
- C) Para treinar o modelo com o código da empresa
- D) Para bloquear o Copilot em arquivos sensíveis

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** É contexto permanente: idioma, padrões de commit, bibliotecas preferidas e cuidados do time.

- **A)** A instalação é pela extensão e pela conta, não por um arquivo do repositório.
- **C)** As instruções não alteram o modelo; elas só entram no contexto (atividade 12 explica a diferença).
- **D)** Bloqueio de arquivos é feito por políticas e configurações de exclusão, não pelas instruções.

</details>

---

[← 17 · Jev e Laya na prática](../17-jev-e-laya-na-pratica/) · [Índice da trilha](../) · [19 · Agents no Copilot →](../19-copilot-modo-agente/)
