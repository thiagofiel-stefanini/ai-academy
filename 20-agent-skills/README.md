# 20 · Agent Skills

Uma skill simples criada neste repositório (o padrão de mensagens de commit) e a demonstração do Copilot aplicando essa skill, com e sem ela, para mostrar a diferença. Abaixo da entrega, um material de estudo mais aprofundado sobre o tema.

---

## Entrega

**Ferramenta:** GitHub Copilot no VS Code, modo **Agent**, modelo **Claude Sonnet 5.5**. Cada rodada do experimento foi feita em um chat novo, para uma não influenciar a outra.

### 1. A skill

**Onde está:** [`.github/skills/padrao-de-commit/SKILL.md`](../.github/skills/padrao-de-commit/SKILL.md), o lugar onde o Copilot procura as skills de um repositório.

**O que ensina:** o padrão de commit que este repositório já usa. Não inventei um padrão. Extraí as regras dos commits existentes:

```text
docs: adiciona entrega da atividade 19 - copilot no modo agente
docs: liga a atividade 16 ao indice, ao mapa da trilha e a navegacao
```

- Formato `<tipo>: <descrição>`, uma linha, até 72 caracteres, **sem escopo**.
- Tipo em inglês (Conventional Commits): `docs`, `feat`, `fix`, `chore`, `test`.
- Descrição em português, em minúsculas, **sem acentos nem cedilha**, com verbo no presente (`adiciona`, `corrige`) e sem ponto final.
- Formato fixo para entrega de atividade: `docs: adiciona entrega da atividade NN - titulo`.
- Uma regra de segurança: o agente propõe a mensagem e os comandos, mas **não roda `git commit` nem `git push`**.

O cabeçalho é a parte mais importante, porque é por ele que o agente decide quando carregar a skill:

```yaml
---
name: padrao-de-commit
description: Padrão de mensagens de commit deste repositório (Conventional Commits em português, minúsculas e sem acentos). Use quando o usuário pedir uma mensagem de commit, quiser commitar alterações, preparar um commit ou revisar mensagens de commit existentes.
---
```

Depois de commitada, a skill aparece na lista do Copilot como skill de **projeto**:

<p align="center"><img src="print-skills-list.png" width="340" alt="Lista de skills do Copilot com padrao-de-commit na seção project"></p>

### 2. A demonstração

![O experimento: a mesma pergunta, com e sem a skill](o-experimento.png)

**Sem a skill, o agente erra a regra do time.** Com a skill fora do repositório e sem poder consultar o histórico do git, pedi uma mensagem para uma alteração com palavras acentuadas:

<table>
<tr>
<td align="center" width="50%"><img src="print-sem-skill.png" width="300" alt="Sem a skill: mensagem com acentos e escopo"><br><sub><b>Sem a skill:</b> <code>docs(readme): atualiza seção de configuração e corrige navegação</code></sub></td>
<td align="center" width="50%"><img src="print-com-skill.png" width="300" alt="Com a skill: Read skill padrao-de-commit e mensagem sem acentos"><br><sub><b>Com a skill:</b> o chat mostra <b>Read skill padrao-de-commit</b>, e a mensagem sai sem acentos e sem escopo.</sub></td>
</tr>
</table>

| Regra do padrão | Sem a skill | Com a skill |
|---|---|---|
| Tipo do Conventional Commits | ✅ `docs` | ✅ `docs` |
| Português, verbo no presente | ✅ | ✅ |
| Sem acentos nem cedilha | ❌ `seção`, `configuração`, `navegação` | ✅ `secao`, `configuracao`, `navegacao` |
| Sem escopo | ❌ `docs(readme)` | ✅ `docs:` |

Ele acertou o que é Conventional Commits genérico, que já sabia, e errou justamente o que é **regra deste time**. Essa é a função de uma skill.

**Com a skill, ele aplica também o resto do procedimento.** Perguntando sobre as alterações pendentes, a resposta usou o formato fixo de entrega, explicou a escolha do tipo em uma linha, mostrou os comandos a partir da raiz e não commitou:

<p align="center"><img src="print-com-skill-pendentes.png" width="320" alt="Com a skill: mensagem no formato de entrega de atividade e comandos"><br><sub><code>docs: adiciona entrega da atividade 20 - agent skills</code></sub></p>

**A skill fica de fora quando não é relevante.** Uma pergunta sobre o código da atividade 19 foi respondida com uma busca no código, sem ler a skill:

<p align="center"><img src="print-sem-relacao.png" width="320" alt="Pergunta sobre contar_caminhos respondida sem carregar a skill"></p>

### 3. O que deu errado no caminho, e o que isso ensina

O experimento precisou de três ajustes, e cada um deixou uma lição.

| Rodada | O que aconteceu | Lição |
|---|---|---|
| **1 · Contaminada** | A skill estava numa pasta comum, mas era a única alteração pendente. Para sugerir a mensagem, o agente leu o arquivo, e com ele as regras | Para o modelo, não importa como o texto entrou no contexto. Se entrou, ele segue |
| **2 · Com histórico** | Com a skill fora do repositório, ele rodou `git log`, viu 13 commits iguais e imitou | Um histórico consistente é um padrão **implícito**. Funciona, mas só copia o que já existe |
| **2b · Sem histórico** | Sem o histórico, errou acentos e escopo | A skill é o padrão **explícito**: vale num repositório novo, em palavras e tipos que nunca apareceram |

<table>
<tr>
<td align="center" width="50%"><img src="print-rodada-contaminada.png" width="280" alt="Rodada contaminada: read SKILL.md como alteração pendente"><br><sub><b>Rodada 1:</b> "read SKILL.md", mas como arquivo pendente, não como skill.</sub></td>
<td align="center" width="50%"><img src="print-sem-skill-com-historico.png" width="280" alt="Sem skill, seguindo o padrão dos commits anteriores"><br><sub><b>Rodada 2:</b> "seguindo o padrão dos commits anteriores".</sub></td>
</tr>
</table>

Para o teste com a skill ficar limpo, ela foi **commitada antes** das perguntas. Assim, quando apareceu "Read skill", foi pelo mecanismo de skills, e não porque ele leu um arquivo pendente.

---

## Material de estudo

### 1. O problema que as skills resolvem

Todo time tem procedimentos que não estão em lugar nenhum do código: como escrever um commit, como abrir um pull request, como publicar uma versão, que checklist seguir numa revisão. Uma pessoa nova aprende isso perguntando, ou errando. Um agente erra sem perguntar.

Daria para colocar tudo nas instruções do projeto (`.github/copilot-instructions.md`, da atividade 18). O problema é que as instruções entram em **todo** pedido. Com dez procedimentos detalhados ali, cada pergunta simples carrega páginas de texto irrelevante, que custam tokens e disputam a atenção do modelo (atividades 05 e 09).

A skill resolve isso: o procedimento fica guardado e só entra quando a tarefa pede. Na analogia do projeto mecânico, as instruções do projeto são a norma geral de desenho, que vale para toda folha. A skill é o procedimento de solda, que fica na pasta e só é aberto quando alguém vai soldar.

### 2. Como a skill é carregada

![Como uma skill entra no contexto do agente](como-a-skill-e-carregada.png)

1. **Descoberta.** O agente encontra as skills nas pastas conhecidas e guarda só o `name` e a `description` de cada uma.
2. **Decisão.** A cada pedido, ele compara a tarefa com as descrições.
3. **Carga.** Se combinar, o corpo do `SKILL.md` entra no contexto. No VS Code, isso aparece no chat como **Read skill**.
4. **Recursos.** Se o `SKILL.md` citar outros arquivos da pasta (um modelo, um script, um checklist), ele os lê quando precisar.

Isso tem um nome em inglês: *progressive disclosure*, revelar aos poucos. Dá para ter dezenas de skills instaladas, e o custo fixo é só o das descrições.

### 3. Anatomia de um SKILL.md

```text
.github/skills/
└── padrao-de-commit/          ← nome da pasta: minúsculas e hífens
    ├── SKILL.md               ← obrigatório
    └── (opcional) modelos, scripts, exemplos
```

| Parte | Para que serve | Dica |
|---|---|---|
| `name` | Identificador único | Igual ao nome da pasta, em minúsculas e com hífens |
| `description` | **É o gatilho.** O agente decide por ela se carrega a skill | Diga *o que faz* e *quando usar*, com as palavras que o usuário usaria ("mensagem de commit", "commitar") |
| Corpo em Markdown | O procedimento em si | Regras curtas, exemplos certos **e errados**, e um passo a passo do que fazer |
| Arquivos extras | Modelos, scripts, listas grandes | Cite no corpo quando usar cada um; eles só são lidos se citados |

A descrição é onde a maioria das skills falha. "Regras de commit" é vaga. "Use quando o usuário pedir uma mensagem de commit, quiser commitar alterações..." dá ao agente as palavras exatas para reconhecer a tarefa.

### 4. Instruções do projeto, skill ou prompt?

| Mecanismo | Quando entra no contexto | Use para | Exemplo |
|---|---|---|---|
| Instruções do projeto | Em todo pedido | Regras curtas que valem para quase tudo | "Responda em português", "use pathlib" |
| **Skill** | Quando a tarefa combina com a descrição | Procedimentos detalhados de uma tarefa específica | Padrão de commit, checklist de release |
| Prompt do momento | Só naquele pedido | O que é desta tarefa e de nenhuma outra | O prompt da atividade 19 |
| Servidor MCP | Quando o agente chama a ferramenta | Acesso a sistemas e dados externos | Consultar o Jira, ler um banco de dados |

Uma forma rápida de decidir: se a regra vale para quase qualquer pedido, vai nas instruções. Se é um "como fazer X", vai numa skill. Se só vale hoje, vai no prompt.

### 5. Onde as skills podem ficar

| Onde | Para quem vale | Vai para o Git? |
|---|---|---|
| `.github/skills/` no repositório | Todo mundo que abrir o projeto | Sim: é como o padrão do time se espalha |
| Pasta de skills pessoais (no seu usuário) | Só você, em todos os projetos | Não |
| Extensões e plugins | Quem tiver a extensão instalada | Não, vem com a extensão |

O print da lista mostra as três origens: `project` (a skill deste repositório), `sdk` e `plugin`.

Agent Skills é um **padrão aberto**. A mesma pasta funciona no Copilot do VS Code, no Copilot CLI e no agente do GitHub, e em outros agentes que seguem o padrão.

### 6. Armadilhas e boas práticas

- **Descrição vaga.** Se o agente não reconhece a tarefa, a skill nunca é carregada. Teste com o pedido do jeito que alguém do time falaria.
- **Skill que faz demais.** Uma skill por procedimento. "Padrão de commit" e "como abrir PR" são duas skills.
- **Esquecer os exemplos errados.** O modelo aprende muito com o "não é assim, porque...". Neste caso, foi o que garantiu o "sem acentos".
- **Dar permissão demais.** Uma skill de commit que manda rodar `git push` transforma uma sugestão em uma ação irreversível. A regra "não execute commit nem push" mantém você no controle.
- **Testar no lugar errado.** Como a rodada 1 mostrou, se o arquivo da skill está no contexto por outro caminho, o teste não prova nada.
- **Confiar sem conferir.** A skill aumenta a chance de acerto, não garante. A mensagem continua passando pela sua revisão antes do commit.
- **Colocar segredo numa skill.** A pasta vai para o Git e, num repositório público, para a internet.

### 7. Como medir se a skill está funcionando

| Métrica | Pergunta | Neste experimento |
|---|---|---|
| Ativação certa | Ela carrega quando a tarefa pede? | Sim: "Read skill" nas perguntas de commit |
| Silêncio certo | Ela fica de fora quando não tem nada a ver? | Sim: não carregou na pergunta sobre código |
| Aderência | A saída segue as regras? | Sim: sem acentos e sem escopo, contra dois erros sem a skill |
| Comparação | A saída é melhor do que sem a skill? | Sim, no caso que o histórico não cobria |

### 8. Conexão com as outras atividades

- **01 · Git e GitHub:** o padrão de commit é a base de um histórico legível.
- **08 · Engenharia de prompt:** os exemplos certos e errados da skill são *few-shot*.
- **09 · Engenharia de contexto:** a skill é contexto sob demanda, e a rodada contaminada mostrou que o caminho de entrada não importa.
- **15 · Agentes e MCP:** MCP dá ferramentas ao agente; a skill ensina como usá-las.
- **16 · Engenharia de harness:** a regra "não execute commit nem push" é um limite antes da ação.
- **18 e 19 · Copilot:** as instruções do projeto, o modo agente e agora as skills, as três formas de personalizar o Copilot.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| Agent Skill | Pasta com um `SKILL.md` que ensina um procedimento ao agente |
| SKILL.md | O arquivo da skill: cabeçalho YAML e instruções em Markdown |
| Frontmatter | O cabeçalho YAML entre `---`, com `name` e `description` |
| Progressive disclosure | Carregar aos poucos: primeiro a descrição, depois o corpo, depois os recursos |
| Project skill | Skill guardada no repositório e compartilhada com o time |
| Personal skill | Skill guardada no seu usuário, válida em todos os projetos |
| Custom instructions | Regras que entram em todo pedido |
| Conventional Commits | Padrão de mensagens de commit com tipo e descrição |
| Few-shot | Ensinar com exemplos dentro do texto |

### Fontes

- [VS Code: usar Agent Skills](https://code.visualstudio.com/docs/copilot/customization/agent-skills)
- [GitHub Docs: sobre Agent Skills](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)
- [GitHub Docs: criar skills](https://docs.github.com/en/copilot/how-tos/use-copilot-agents/cloud-agent/create-skills)
- [Agent Skills: o padrão aberto](https://agentskills.io)
- [Microsoft: Agent Skills no Visual Studio](https://devblogs.microsoft.com/visualstudio/agent-skills-in-visual-studio/)
- [Awesome GitHub Copilot: boas práticas para skills](https://awesome-copilot.github.com/instruction/agent-skills/)
- [Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Qual parte do `SKILL.md` o agente usa para decidir se carrega a skill?

- A) O nome da pasta
- B) O primeiro exemplo do corpo
- C) O campo `description` do cabeçalho
- D) A data do último commit do arquivo

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** Antes de carregar, o agente só conhece o `name` e a `description`. É a descrição que diz o que a skill faz e quando usar.

- **A)** O nome identifica a skill, mas não explica quando ela é útil.
- **B)** O corpo só é lido **depois** que a skill é carregada.
- **D)** O histórico do arquivo não entra na decisão.

</details>

### Pergunta 2

Na rodada 1, a skill estava fora de `.github/skills`, mesmo assim o agente seguiu as regras. Por quê?

- A) O Copilot procura skills em qualquer pasta do repositório
- B) A skill era a alteração pendente, e ele leu o arquivo para propor a mensagem
- C) As regras já estavam nas instruções do projeto
- D) O modelo foi treinado com o padrão deste repositório

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** O texto entrou no contexto como arquivo, e não como skill. Para o modelo, o efeito é o mesmo.

- **A)** O Copilot só descobre skills nas pastas conhecidas, como `.github/skills`, e a pasta da atividade não é uma delas.
- **C)** Este repositório não tem `.github/copilot-instructions.md`.
- **D)** Ele não foi treinado com este repositório; o que ele sabe daqui vem do contexto.

</details>

### Pergunta 3

O time quer que todo pedido ao Copilot seja respondido em português, e também tem um checklist de 40 itens para publicar uma versão. Onde colocar cada um?

- A) Os dois nas instruções do projeto
- B) Os dois em skills
- C) O idioma nas instruções do projeto; o checklist numa skill
- D) O idioma numa skill; o checklist nas instruções do projeto

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** O idioma vale para todo pedido, então vai no que está sempre no contexto. O checklist é longo e só serve na hora de publicar, então vai numa skill, carregada só nessa hora.

- **A)** Os 40 itens entrariam em toda pergunta, gastando contexto à toa.
- **B)** Uma skill de idioma só carregaria quando a descrição combinasse, e o idioma precisa valer sempre.
- **D)** É exatamente o contrário: o que vale sempre ficaria de fora, e o que raramente importa entraria sempre.

</details>

---

[← 19 · Agents no Copilot](../19-copilot-modo-agente/) · [Índice da trilha](../) · [21 · IA no dia a dia →](../21-ia-no-dia-a-dia/)
