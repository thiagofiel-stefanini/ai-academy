# 19 · Agents no Copilot (modo agente)

Um prompt para uma tarefa pequena executada pelo Copilot no modo agente (criar uma função com teste), com o relato do que foi pedido, do que o agente fez e do que precisou ser corrigido. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

**Ferramenta:** GitHub Copilot no VS Code, modo **Agent**, modelo **Claude Sonnet 5.5**, com **permissões manuais** (cada comando no terminal esperou a minha aprovação).

**Tarefa escolhida:** refazer, do jeito certo, a análise que falhou na [atividade 18](../18-github-copilot-vs-code/). Lá, a sugestão do Copilot quebrava com `ZeroDivisionError` porque supôs o formato errado do `resultados.json`. Aqui pedi uma função com testes, e o próprio agente teve que criar, rodar e corrigir.

### 1. O que foi pedido

```text
Crie a pasta 19-copilot-modo-agente com o módulo analise_caminhos.py, contendo a função contar_caminhos(caminho_arquivo).

A função lê um resultados.json no mesmo formato de 17-jev-e-laya-na-pratica/resultados.json (leia esse arquivo antes, para entender a estrutura) e devolve, para cada caminho (pessoa, agente_llm, perguntar, automatico), a quantidade e a fração de dúvidas. Caminhos sem nenhuma dúvida devem aparecer com 0.

Regras:
- Use pathlib e abra o arquivo com encoding utf-8.
- Se o arquivo não tiver dúvidas, devolva tudo zerado, sem dividir por zero.
- Não use bibliotecas externas, exceto o pytest nos testes.

Crie também test_analise_caminhos.py com pytest, usando tmp_path com um JSON pequeno de exemplo, sem depender do arquivo real. Cubra três casos: o normal, um arquivo sem dúvidas e uma dúvida com um caminho desconhecido.

Rode os testes e corrija até todos passarem. Não altere nenhum arquivo fora da pasta 19.
```

Cada linha tem um papel: objetivo, contexto para ler antes, critério de aceite, limites e uma forma de o agente conferir o próprio trabalho. A seção 4 do material destrincha isso.

### 2. O que o agente fez

<table>
<tr>
<td align="center" width="50%"><img src="print-prompt-e-aprovacao.png" width="300" alt="Prompt enviado no modo Agent e o primeiro pedido de aprovação de comando no terminal"><br><sub><b>Prompt no modo Agent</b> e o primeiro pedido de aprovação: o agente quer ler o arquivo da 17 e checar se o pytest existe.</sub></td>
<td align="center" width="50%"><img src="print-erro-e-recuperacao.png" width="300" alt="Passos do agente mostrando o erro do pytest e a nova tentativa"><br><sub><b>Erro e recuperação:</b> "No module named pytest", duas chamadas falham, e ele muda o plano para criar a pasta e instalar o pytest.</sub></td>
</tr>
</table>

- **Leu o contexto antes de escrever código.** O primeiro comando foi abrir o `resultados.json` da 17, como o prompt pediu.
- **Errou e se corrigiu sozinho.** Ao rodar o pytest, recebeu o erro de módulo inexistente. Leu a saída, mudou o plano e pediu aprovação para instalar. Aprovei depois de ler o comando.
- **Criou e validou.** Escreveu [`analise_caminhos.py`](analise_caminhos.py) e [`test_analise_caminhos.py`](test_analise_caminhos.py) e rodou os testes até passarem (3 de 3), em 8 passos e 57 segundos.
- **Conferiu no arquivo real.** Rodou a função no `resultados.json` da 17 e chegou ao mesmo resultado da versão corrigida da 18: pessoa 7 (70%), agente_llm 2 (20%), perguntar 1 (10%), automatico 0.
- **Respeitou o limite.** Nenhum arquivo fora da pasta 19 foi alterado (conferido com `git status`).
- **Avisou uma decisão própria.** O prompt não dizia o que fazer com um caminho desconhecido, então ele resolveu incluí-lo no resultado com o próprio nome, e deixou isso escrito no resumo.

<p align="center"><img src="print-rodada-1.png" width="320" alt="Resumo final da primeira rodada do agente"><br><sub><b>Resumo da rodada 1.</b> Repare no item "Caminho desconhecido (decisão minha)".</sub></p>

### 3. O que precisou ser corrigido

**O problema.** Na revisão do código, aquela decisão própria se mostrou um problema: **o formato do resultado mudava conforme os dados**. Testei dois casos fora dos testes do agente:

| Entrada | O que a rodada 1 devolvia |
|---|---|
| Uma dúvida com `"Pessoa"` (P maiúsculo) | Uma chave nova, `Pessoa`, ao lado de `pessoa`, sem nenhum aviso |
| Uma dúvida sem o campo `"decisao"` | `KeyError: 'decisao'`, sem teste cobrindo esse caso |

Quem consome a função (um dashboard, um CSV, outro script) nunca saberia quantas chaves viriam. **Não foi erro de código, foi ambiguidade do meu prompt**, que o agente preencheu sozinho.

**A correção.** Pedi ao próprio agente, no mesmo chat:

```text
Revisei e quero mudar o tratamento de caminho desconhecido. Do jeito atual, o formato do resultado varia conforme os dados (por exemplo, "Pessoa" com P maiúsculo vira uma chave nova) e uma dúvida sem o campo "decisao" gera KeyError.

Ajuste assim:
- O resultado deve ter sempre as mesmas 5 chaves: os 4 caminhos conhecidos mais "desconhecido".
- Qualquer caminho fora dos 4, ou dúvida sem "decisao" ou sem "caminho", conta em "desconhecido".
- As frações continuam somando 1 quando houver dúvidas.

Atualize o teste de caminho desconhecido e adicione um teste para dúvida sem o campo "decisao". Rode os testes até passarem. Continue sem alterar nada fora da pasta 19.
```

<p align="center"><img src="print-rodada-2.png" width="320" alt="Resumo da segunda rodada do agente com 6 testes passando"><br><sub><b>Rodada 2:</b> 3 passos em 40 segundos, 6 testes passando e o diff de 2 arquivos para revisar antes do Keep.</sub></p>

Ele criou uma função auxiliar que decide o caminho de cada dúvida com segurança, e foi um pouco além do pedido: também tratou `decisao` vazia e `decisao` nula. Revisei o diff antes de aceitar e rodei os testes de novo, em um ambiente limpo, do meu lado:

```text
test_caso_normal                               PASSED
test_arquivo_sem_duvidas                       PASSED
test_caminho_desconhecido                      PASSED
test_duvida_sem_decisao[duvida_incompleta0]    PASSED
test_duvida_sem_decisao[duvida_incompleta1]    PASSED
test_duvida_sem_decisao[duvida_incompleta2]    PASSED
6 passed
```

| Entrada | Rodada 1 | Rodada 2 |
|---|---|---|
| `"Pessoa"` com P maiúsculo | Chave nova `Pessoa` | Conta em `desconhecido` |
| Dúvida sem `decisao` | `KeyError` | Conta em `desconhecido` |
| `decisao` como texto, em vez de objeto | `TypeError` | Conta em `desconhecido` |
| Arquivo real da 17 | 7 / 2 / 1 / 0 | 7 / 2 / 1 / 0 / desconhecido 0 |

**Um efeito colateral, registrado.** O pytest foi instalado no ambiente virtual da atividade 17, fora do repositório. O prompt proibia alterar *arquivos* fora da pasta 19, não o *ambiente*, então não houve desobediência. Mas essa mudança só ficou visível porque as permissões estavam no modo manual.

### 4. Aprendizados

- **O agente executa bem uma tarefa bem delimitada:** leu o contexto, se recuperou de um erro e validou o próprio trabalho com testes.
- **O que o prompt não define, o agente decide.** Critérios de aceite e casos de borda precisam estar escritos.
- **Aprovar comandos e revisar o diff continua sendo trabalho meu.** Testes passando só garantem o que os testes cobrem.

---

## Material de estudo

### 1. O problema que o modo agente resolve

Na atividade 18, o Copilot **sugeria** e eu fazia o resto: rodar, ver o erro, voltar, ajustar. Cada volta desse ciclo passava por mim. O modo agente tira o vai e vem de você: ele mesmo **planeja, edita, roda e lê o resultado**, e repete até a tarefa estar pronta. Você entra nos pontos de decisão (aprovar um comando, aceitar o diff).

A analogia de projeto mecânico: na 18, o Copilot era o desenhista que completa uma cota quando você começa a traçar. Aqui ele é o projetista a quem você entrega uma especificação: ele faz a peça, roda a simulação, corrige a interferência e te devolve para aprovação. A qualidade da peça depende da qualidade da especificação, e a aprovação final continua sendo sua.

### 2. Chat ou agente: quanto deixar ele fazer sozinho

![Níveis de autonomia do agente](niveis-de-autonomia.png)

| Situação | Melhor escolha | Por quê |
|---|---|---|
| Entender um código ou planejar | Ask | Não altera nada |
| Uma edição pontual em um arquivo | Chat inline (Ctrl+I) | Rápido e localizado |
| Tarefa com várias etapas: criar arquivos, rodar testes, corrigir | **Agent** | Ele fecha o ciclo sozinho |
| Rotina repetida com comandos conhecidos | Agent com alguns comandos aprovados automaticamente | Menos cliques, risco conhecido |
| Tarefa longa e sem supervisão | Sem aprovações, **só em ambiente isolado** | Ninguém está vendo os comandos |

No VS Code, essas escolhas aparecem no seletor de permissões do chat. Esta tarefa usou **Manual permissions**, e foi isso que deixou visível o `pip install`.

### 3. O ciclo do agente, na prática

![O que aconteceu nesta tarefa, passo a passo](o-que-aconteceu.png)

É o ciclo da [atividade 16](../16-engenharia-de-harness/) rodando de verdade: **planejar → agir → observar → corrigir**. O passo 2 (o pytest falhando) mostra o "observar" funcionando: o agente leu a saída do terminal e mudou o plano. O passo 5 mostra o limite: ele não tinha como saber qual regra eu queria para o caminho desconhecido, então escolheu uma. A camada que pegou isso foi a **revisão humana**, não os testes, porque os testes foram escritos pelo próprio agente seguindo a própria decisão.

### 4. Como escrever um prompt de tarefa

![Anatomia de um prompt de tarefa para o agente](anatomia-do-prompt.png)

| Parte | Pergunta que responde | Se faltar |
|---|---|---|
| Objetivo | O que criar e onde? | Ele cria no lugar errado ou com outro nome |
| Contexto | O que ler antes? | Ele supõe o formato, como na atividade 18 |
| Critérios de aceite | Como é o resultado certo? | "Funciona" vira "roda sem erro" |
| Casos de borda | O que fazer no inesperado? | **Ele decide sozinho** (esta entrega) |
| Limites | O que não pode fazer? | Ele mexe em arquivos ou ambiente que você não queria |
| Validação | Como ele confere? | Ele para quando acha que terminou, não quando está certo |

Um bom teste para o prompt: se você entregasse esse texto a uma pessoa que chegou hoje no time, ela conseguiria fazer a tarefa sem perguntar nada? Toda pergunta que ela faria é uma decisão que o agente vai tomar por você.

### 5. O código final

O módulo que o agente entregou, depois da rodada 2:

```python
import json
from pathlib import Path

CAMINHOS = ("pessoa", "agente_llm", "perguntar", "automatico")
DESCONHECIDO = "desconhecido"


def _caminho_da_duvida(duvida):
    decisao = duvida.get("decisao") if isinstance(duvida, dict) else None
    caminho = decisao.get("caminho") if isinstance(decisao, dict) else None
    return caminho if caminho in CAMINHOS else DESCONHECIDO


def contar_caminhos(caminho_arquivo):
    dados = json.loads(Path(caminho_arquivo).read_text(encoding="utf-8"))
    duvidas = dados.get("duvidas", [])

    quantidades = {caminho: 0 for caminho in (*CAMINHOS, DESCONHECIDO)}
    for duvida in duvidas:
        quantidades[_caminho_da_duvida(duvida)] += 1

    total = len(duvidas)
    return {
        caminho: {
            "quantidade": quantidade,
            "fracao": quantidade / total if total else 0.0,
        }
        for caminho, quantidade in quantidades.items()
    }
```

Três escolhas boas para observar:

- **Formato fixo de saída.** As 5 chaves sempre existem. Quem consome não precisa tratar chave ausente.
- **Dado ruim vira contagem, não exceção.** Em um relatório, uma dúvida mal formada não deveria derrubar o resultado inteiro; ela aparece em `desconhecido`, e um número alto ali é um sinal de problema na origem.
- **Divisão protegida.** `quantidade / total if total else 0.0` é exatamente o que faltou na sugestão da atividade 18.

Para rodar os testes, da raiz do repositório:

```bash
python -m pip install pytest
python -m pytest 19-copilot-modo-agente -v
```

### 6. Armadilhas e boas práticas

- **Aprovar sem ler.** O `Allow` é o seu único ponto de controle antes do comando rodar. Leia o comando inteiro, principalmente com `;` ou `|` encadeando várias coisas.
- **Achar que "testes passando" é "certo".** Se o agente escreveu os testes, eles testam o que ele entendeu, não o que você quis. Leia os testes também.
- **Prompt sem casos de borda.** Toda lacuna vira uma decisão do agente. Às vezes ele avisa, como aqui; nem sempre.
- **Esquecer os efeitos fora do projeto.** Instalar pacote, mudar o ambiente, fazer push, chamar uma API: checkpoints e Undo não desfazem isso.
- **Clicar em Keep sem abrir o diff.** "2 files changed" pode esconder um terceiro arquivo que você não pediu. Abra a lista.
- **Tarefa grande demais em um prompt só.** Quanto maior a tarefa, mais decisões ele toma sem você. Prefira várias tarefas pequenas, revisando entre elas.
- **Workspace errado.** Se a pasta aberta não for a raiz do projeto, ele não enxerga os arquivos que você citou, ou cria tudo no lugar errado.

### 7. Como medir se o agente está ajudando

| Métrica | Nesta tarefa |
|---|---|
| Rodadas até a versão aceita | 2 |
| Tempo do agente | 57 s + 40 s |
| Comandos aprovados / recusados | Todos aprovados depois de lidos; nenhum recusado |
| Regras do prompt cumpridas | Todas |
| Problemas encontrados só na revisão humana | 1 (formato variável do resultado) |
| Efeitos fora do repositório | 1 (pytest instalado no venv) |

A métrica que mais importa é a penúltima: **o que só a revisão humana pegou**. Se ela fica sempre em zero, ou o agente está muito bem orientado, ou a revisão está passando batido.

### 8. Conexão com as outras atividades

- **08 · Engenharia de prompt:** o prompt de tarefa é um prompt com critério de aceite e formato de saída.
- **09 · Engenharia de contexto:** "leia esse arquivo antes" é dar contexto ao agente.
- **13 · Alucinações:** na 18, o código plausível e errado; aqui, o agente leu o arquivo e não precisou supor.
- **15 · Agentes e MCP:** o modo agente é um agente com ferramentas (ler, editar, terminal).
- **16 · Engenharia de harness:** limite antes, validação automática e revisão humana, os três aparecendo nesta entrega.
- **17 · Laya:** os dados analisados.
- **18 · Copilot no VS Code:** o mesmo problema, resolvido aqui com um agente em vez de uma sugestão.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| Agent mode | Modo em que o Copilot planeja e executa uma tarefa com ferramentas |
| Tool call | Cada ação do agente: ler arquivo, editar, rodar um comando |
| Approval / Allow | A sua autorização antes de um comando rodar |
| Permission level | Quanto o agente pode fazer sem pedir: manual, automático ou sem aprovações |
| Diff | O antes e depois de cada arquivo alterado |
| Keep / Undo | Aceitar ou desfazer as alterações do agente |
| Checkpoint | Ponto da conversa ao qual você pode voltar, restaurando os arquivos do projeto |
| Acceptance criteria | Como é o resultado certo, escrito antes |
| Edge case | O caso inesperado ou nos limites dos dados |
| Sandbox | Ambiente isolado em que o agente pode errar sem consequência |
| Side effect | Efeito fora do que foi pedido, como instalar um pacote |

### Fontes

- [VS Code: usar o chat e o modo agente](https://code.visualstudio.com/docs/copilot/chat/chat-agent-mode)
- [VS Code: gerenciar aprovações e permissões do agente](https://code.visualstudio.com/docs/agents/approvals)
- [VS Code: usar ferramentas com agentes](https://code.visualstudio.com/docs/agents/run/tools)
- [VS Code: segurança de IA no editor](https://code.visualstudio.com/docs/agents/run/security)
- [VS Code: confiança e segurança para agentes](https://code.visualstudio.com/docs/agents/concepts/trust-and-safety)
- [VS Code: apresentação do modo agente do Copilot](https://code.visualstudio.com/blogs/2025/02/24/Introducing-copilot-agent-mode)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Na rodada 1, o agente incluiu caminhos desconhecidos no resultado com o próprio nome. Qual foi a causa principal?

- A) O modelo escolhido era fraco demais para a tarefa
- B) O agente desobedeceu uma regra do prompt
- C) O prompt pedia um teste para o caso, mas não dizia o que fazer nele
- D) O pytest não estava instalado

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** O prompt mandava testar "uma dúvida com um caminho desconhecido", mas não definia o comportamento esperado. O agente precisou decidir, e decidiu (e avisou).

- **A)** O modelo cumpriu todas as regras escritas; a falha estava no que não foi escrito.
- **B)** Nenhuma regra foi quebrada. Conferido com `git status` e lendo o código.
- **D)** A falta do pytest foi um erro de ambiente que o próprio agente resolveu, sem relação com a regra de negócio.

</details>

### Pergunta 2

Os 3 testes da rodada 1 passaram, mas o código tinha um problema. Por que os testes não pegaram?

- A) Testes com `tmp_path` não funcionam no Windows
- B) Os testes foram escritos pelo próprio agente, a partir da mesma decisão que gerou o problema
- C) Faltou rodar os testes com `-v`
- D) O arquivo real da 17 não foi usado nos testes

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** O teste de caminho desconhecido conferia exatamente o comportamento que o agente escolheu. Teste e código concordavam entre si, e os dois discordavam do que eu queria.

- **A)** Os testes rodaram e passaram no Windows e no Linux.
- **C)** `-v` só mostra mais detalhes da saída; não muda o que é testado.
- **D)** Não usar o arquivo real foi um pedido do prompt, e está certo: com ele, os testes dependeriam de dados que podem mudar.

</details>

### Pergunta 3

O agente pede para rodar `cd pasta; python -m pip install -q pytest 2>&1 | Select -Last 2`. Qual é a atitude certa?

- A) Aprovar sempre, porque o agente sabe o que está fazendo
- B) Recusar sempre: agentes nunca devem instalar nada
- C) Ler o comando inteiro, entender cada parte e aprovar se estiver dentro da tarefa
- D) Trocar para o nível sem aprovações, para não precisar ler

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** Instalar o pytest faz parte da tarefa pedida, mas o comando encadeia várias coisas com `;` e `|`, e cada uma precisa fazer sentido. A aprovação é o seu ponto de controle.

- **A)** Aprovar sem ler transforma o controle manual em automático, sem as proteções do automático.
- **B)** Às vezes a instalação é necessária para cumprir a tarefa; recusar sempre só trava o trabalho.
- **D)** Sem aprovações, ninguém vê os comandos. Isso só faz sentido em ambiente isolado.

</details>

---

[← 18 · GitHub Copilot no VS Code](../18-github-copilot-vs-code/) · [Índice da trilha](../) · [20 · Agent Skills →](../20-agent-skills/)
