# 21 · IA e produtividade no dia a dia

Plano pessoal "minha rotina com IA": cinco tarefas do dia a dia em que vou usar IA e três regras de uso responsável. Cada item se apoia em algo que testei nas atividades anteriores. Abaixo da entrega, um material de estudo sobre como usar o Copilot no dia a dia sem abrir mão da revisão humana.

---

## Entrega

![Minha rotina com IA: cinco tarefas, um fluxo](minha-rotina-com-ia.png)

### Cinco tarefas em que vou usar IA

| # | Tarefa | Como vou usar | Modelo | Onde eu reviso | Testado em |
|---|---|---|---|---|---|
| 1 | **Entender código que não escrevi** | Chat no modo Ask, anexando arquivos com `#file` ou usando `#codebase`. Nada é alterado | Rápido | Confiro a explicação no próprio código | [18](../18-github-copilot-vs-code/): com o arquivo anexado, o Copilot achou a causa de um erro em 11 s, mas explicou um passo de forma errada |
| 2 | **Criar funções pequenas com testes** | Modo Agent com permissões manuais e um prompt com objetivo, contexto, critério de aceite, casos de borda, limites e validação | Maior | Leio o diff e os testes antes do Keep | [19](../19-copilot-modo-agente/): duas rodadas, 6 testes, e um caso de borda que só a revisão pegou |
| 3 | **Escrever mensagens de commit** | A skill `padrao-de-commit` propõe a mensagem no padrão do repositório | Rápido | Reviso a mensagem e faço o commit eu mesmo | [20](../20-agent-skills/): só com a skill a mensagem saiu sem acentos e sem escopo |
| 4 | **Documentar o que fiz** | Rascunho de README, docstrings e explicação de código | Maior | Confiro cada afirmação técnica contra o código | [16 a 20](../): o material de estudo de cada atividade |
| 5 | **Estudar um conceito novo** | Explicação com exemplos e analogias, no meu ritmo | Maior | Confirmo na documentação oficial e cito a fonte | Toda a trilha: cada README termina com fontes |

**Escolha de modelo:** tarefa simples ou pergunta curta vai para um modelo rápido. Tarefa com várias etapas, edição de arquivos ou raciocínio longo vai para um modelo maior.

### Três regras de uso responsável

1. **Todo código gerado é rascunho até eu rodar e revisar.** Leio o diff antes de aceitar, rodo os testes e leio os próprios testes. Na atividade 18, o código plausível estava errado. Na 19, os testes passavam e ainda havia um problema, porque tinham sido escritos a partir da mesma decisão que o criou.
2. **Nada sensível entra no chat.** Sem senhas, tokens, dados de clientes, dados pessoais ou código de outros projetos. No trabalho da empresa, uso só a conta e as ferramentas da empresa. Este repositório é público, então nenhum exemplo usa dado real de cliente.
3. **Eu aprovo toda ação que sai do editor.** Modo agente com permissões manuais, leitura de cada comando antes do Allow, e commit e push sempre feitos por mim. Na atividade 19, foi a aprovação manual que deixou visível um `pip install` fora do repositório.

---

## Material de estudo

### 1. O problema: velocidade sem perder o controle

A IA corta o tempo da parte previsível do trabalho: digitar, procurar sintaxe, montar o primeiro rascunho. O risco é o tempo economizado escrevendo virar tempo perdido corrigindo depois, ou pior, um erro que chega ao commit. Produtividade de verdade se mede do pedido até a entrega **revisada**, não até a primeira resposta.

Na analogia do projeto mecânico: o CAD com biblioteca de peças fez o projetista desenhar muito mais rápido, mas ninguém deixou de conferir as cotas antes de liberar o desenho para a fábrica. A IA é a biblioteca de peças; a conferência continua sendo de quem assina.

### 2. Um dia de trabalho com o Copilot

| Momento | O que eu faço | Recurso | Atividade |
|---|---|---|---|
| Chego numa tarefa nova | Peço uma explicação do código envolvido, com os arquivos anexados | Ask + `#file` / `#codebase` | 18 |
| Planejo a mudança | Escrevo o prompt de tarefa com as seis partes | Engenharia de prompt | 08, 19 |
| Implemento | O agente cria e testa; eu aprovo os comandos | Agent, permissões manuais | 19 |
| Reviso | Leio o diff, leio os testes, rodo de novo | Revisão humana | 16, 19 |
| Fecho | A skill propõe o commit; eu reviso e commito | Skill de projeto | 20 |
| Registro | Rascunho a documentação e confiro | Ask ou Agent | 16 a 20 |

As instruções do projeto (`.github/copilot-instructions.md`) ficam por trás de tudo isso, com as regras que valem em todo pedido, e as skills entram só no momento em que a tarefa pede.

### 3. Qual modelo para qual tarefa

![Qual modelo para qual tarefa](qual-modelo-para-qual-tarefa.png)

É o roteador da atividade 06 aplicado a uma pessoa. O modelo maior não é sempre melhor: ele é mais lento e mais caro, e numa pergunta simples a diferença não aparece. O modelo rápido não é sempre suficiente: numa tarefa com várias etapas, ele tende a precisar de mais rodadas de correção. Se a resposta vier rasa ou errada duas vezes, troco de modelo em vez de insistir no prompt.

O VS Code também tem a opção **Auto** no seletor de modelo, que escolhe o modelo conforme a tarefa. É útil no começo, mas escolher na mão me obriga a pensar no tamanho da tarefa, e é isso que eu quero treinar.

### 4. Onde as skills entram

Uma skill transforma um procedimento repetido em algo que o agente já sabe fazer. A pergunta para decidir se vale criar uma é simples: **eu já expliquei isso ao Copilot mais de duas vezes?** Se sim, vira skill.

| Procedimento repetido | Vira skill? |
|---|---|
| Padrão de commit | Sim, já existe ([atividade 20](../20-agent-skills/)) |
| Estrutura do README de cada atividade (entrega, material, quiz, navegação) | Sim, boa candidata |
| Checklist antes de publicar no repositório público (nada de dado de cliente, links com https) | Sim, boa candidata |
| Uma pergunta que fiz uma vez só | Não: é prompt do momento |

### 5. Dicas práticas de produtividade

- **Dê contexto antes de pedir.** Anexar o arquivo certo resolve mais do que reescrever o prompt.
- **Uma tarefa por conversa.** Chat novo para cada assunto; contexto acumulado de outra tarefa confunde (atividade 20, rodada contaminada).
- **Peça o plano antes do código** em tarefas maiores, e corrija o plano, que é mais barato que corrigir o código.
- **Escreva os casos de borda no prompt.** O que o prompt não define, o agente decide.
- **Prefira tarefas pequenas** e revise entre elas.
- **Guarde o que funcionou.** Prompt bom vira skill ou instrução do projeto.

### 6. Armadilhas

- **Aceitar porque parece certo.** Código bem escrito e errado é o caso mais comum (atividade 18).
- **Confundir "testes passando" com "certo".** Os testes podem ter o mesmo erro do código (atividade 19).
- **Aprovação automática por preguiça.** Cada `Allow` sem ler é um ponto de controle a menos.
- **Colar dado sensível "só para testar".** O que vai para o chat sai do seu controle.
- **Terceirizar o entendimento.** Se eu não consigo explicar o código que aceitei, não deveria ter aceitado.

### 7. Como vou medir se a rotina funciona

| Métrica | Pergunta |
|---|---|
| Retrabalho | Quantas vezes corrigi algo que já tinha aceitado? |
| Problemas pegos na revisão | A revisão está encontrando coisas? Se nunca encontra, estou revisando de verdade? |
| Rodadas até a versão aceita | Meus prompts estão ficando mais completos? |
| Explicações repetidas | Algo que expliquei mais de duas vezes já virou skill? |
| Incidentes de dado sensível | Zero, sempre |

### 8. Conexão com as outras atividades

- **06 · SLM:** a escolha de modelo por tarefa.
- **08 e 09 · Prompt e contexto:** o prompt de tarefa e o `#file`.
- **13 · Alucinações:** o código e a explicação plausíveis e errados.
- **14 · Guardrails:** a regra de não colar dados sensíveis.
- **16 · Harness:** limite antes, validação automática e revisão humana.
- **18, 19 e 20 · Copilot:** as formas de usar, o modo agente e as skills.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| Human in the loop | Uma pessoa revisando e aprovando as etapas do trabalho da IA |
| Model routing | Escolher o modelo conforme a tarefa |
| Custom instructions | Regras que entram em todo pedido |
| Agent Skill | Procedimento carregado só quando a tarefa pede |
| Rework | Retrabalho: corrigir o que já tinha sido aceito |
| Data leakage | Vazamento de dado para fora de onde deveria estar |

### Fontes

- [VS Code: visão geral do Copilot](https://code.visualstudio.com/docs/copilot/overview)
- [VS Code: escolher o modelo no chat](https://code.visualstudio.com/docs/copilot/customization/language-models)
- [VS Code: entender os modelos de linguagem (qualidade, velocidade e custo)](https://code.visualstudio.com/docs/copilot/concepts/language-models)
- [VS Code: usar Agent Skills](https://code.visualstudio.com/docs/copilot/customization/agent-skills)
- [VS Code: gerenciar aprovações e permissões do agente](https://code.visualstudio.com/docs/agents/approvals)
- [GitHub Docs: boas práticas para usar o Copilot](https://docs.github.com/en/copilot/get-started/best-practices)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

Você quer entender o que faz uma função de outro squad antes de mexer nela. Qual é a melhor combinação?

- A) Modo Agent com o modelo maior, pedindo para ele "melhorar a função"
- B) Modo Ask com o arquivo anexado, num modelo rápido
- C) Copiar a função para um chatbot externo
- D) Aceitar sugestões inline até entender

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** Entender não exige alterar nada, e uma pergunta curta com o contexto certo não precisa do modelo maior.

- **A)** O agente pode editar a função antes de você entender o que ela faz.
- **C)** Levar código da empresa para fora das ferramentas oficiais quebra a regra de dados sensíveis.
- **D)** Sugestões completam código; não explicam o que já existe.

</details>

### Pergunta 2

O agente entregou uma função e os testes dele passaram. Qual regra ainda se aplica?

- A) Nenhuma: testes passando garantem que está certo
- B) Ler o diff e os testes antes de aceitar
- C) Trocar para o modelo maior e pedir de novo
- D) Fazer o commit e revisar depois

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** Os testes do agente podem ter o mesmo erro do código, como na atividade 19.

- **A)** Testes só garantem o que eles cobrem.
- **C)** Trocar de modelo não substitui a revisão.
- **D)** Depois do commit, e principalmente do push, o erro já saiu do seu controle.

</details>

### Pergunta 3

Você explicou ao Copilot pela terceira vez como estruturar o README das atividades. Qual é o próximo passo?

- A) Continuar explicando a cada vez
- B) Transformar a explicação numa skill do repositório
- C) Colocar a estrutura inteira nas instruções do projeto
- D) Parar de usar IA para documentação

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** Procedimento repetido e específico de uma tarefa é exatamente o caso de uma skill: carregada só quando for escrever um README.

- **A)** Repetir a mesma explicação é o desperdício que a skill resolve.
- **C)** As instruções entram em todo pedido, inclusive nos que não têm nada a ver com README.
- **D)** O problema é a repetição, não a ferramenta.

</details>

---

[← 20 · Agent Skills](../20-agent-skills/) · [Índice da trilha](../) · [22 · Otimização de tokens →](../22-otimizacao-de-tokens-com-headroom/)
