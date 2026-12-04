# 22 · Otimização de tokens com Headroom

A mesma tarefa executada numa pasta local deste projeto, com e sem o Headroom, com o consumo de tokens registrado nos dois casos, mais uma lista de cinco boas práticas de economia de tokens para o dia a dia. Abaixo da entrega, um material de estudo sobre de onde vêm os tokens de um agente e como gastar menos sem perder qualidade.

---

## Entrega

**Ambiente:** GitHub Copilot no VS Code, modo Agent, **Claude Sonnet 5.5** com esforço **Medium** em todas as rodadas, cada uma num chat novo. Headroom instalado com `pip install "headroom-ai[all]"`, ligado com `headroom copilot-auth login` e `headroom wrap vscode`, e medido com `headroom dashboard`.

**Tarefa:** a mesma em todas as rodadas, sobre os dados da [atividade 17](../17-jev-e-laya-na-pratica/):

```text
Leia os arquivos 17-jev-e-laya-na-pratica/resultados.json e 17-jev-e-laya-na-pratica/duvidas.json. Para cada dúvida, diga a categoria que o Laya escolheu, a confiança e o caminho decidido. No fim, liste as dúvidas marcadas como incertas e explique em uma frase por que cada uma foi marcada. Não altere nenhum arquivo.
```

O gabarito para conferir a qualidade: as dúvidas incertas são as 7 com o motivo "incerto com risco" (1, 3, 4, 6, 7, 8 e 10), e a 9 vai para "perguntar" por ser curta demais.

### 1. O resultado

![O experimento em números](experimento-em-numeros.png)

| Rodada | Sessão | Headroom no caminho? | Entrada | Créditos | Tempo | Qualidade |
|---|---|---|---|---|---|---|
| **A** | Copilot | Não | 153K (112K em cache) | 12.9 | 17 s | ✅ 7 incertas certas |
| **Controle** | Copilot, a mesma tarefa repetida | Não | 189K (169K em cache) | 8.4 | 17 s | ✅ |
| **B** | Local | **Sim** | painel: 96,5k → 95,6k | 11.1 | 33 s | ✅ |
| **Teste** | Copilot, com o `wrap` ligado | Não | 152K (112K em cache) | 12.9 | 16 s | ✅ |

**O Headroom economizou 897 tokens, 0,9% da entrada da rodada B, sem perder qualidade, ao custo de 5,3 s de overhead médio por requisição.** Nesta tarefa, a troca não compensou.

### 2. Sem o Headroom

O consumo aparece passando o mouse sobre os créditos da resposta, em **Response details**:

<table>
<tr>
<td align="center" width="50%"><img src="print-rodada-a.png" width="290" alt="Rodada A: 153K tokens de entrada, 112K em cache, 2K de saída"><br><sub><b>Rodada A:</b> 153K de entrada, 112K em cache, 2K de saída, 12.9 créditos.</sub></td>
<td align="center" width="50%"><img src="print-controle.png" width="290" alt="Rodada de controle: 189K de entrada, 169K em cache"><br><sub><b>Controle:</b> a mesma tarefa logo em seguida. Mais tokens no total, mas 169K em cache, e os créditos caíram para 8.4.</sub></td>
</tr>
</table>

### 3. Com o Headroom

O painel de economia do Headroom (`headroom dashboard`), depois da rodada B:

![Painel do Headroom depois da rodada B](painel-rodada-b.png)

| No painel | Valor |
|---|---|
| Tokens antes da compressão | 96,5k |
| Tokens enviados | 95,6k |
| **Economizados** | **897 (0,9%)** |
| Compressor usado | `compressor:tabular` (JSON) |
| Overhead médio | 5.314 ms |
| Economia em dinheiro | US$ 0,0027 |

<p align="center"><img src="print-rodada-b.png" width="300" alt="Resposta da rodada B na sessão Local, com as 7 incertas certas"><br><sub><b>Rodada B</b>, na sessão Local: mesma qualidade, 11.1 créditos, 33 s.</sub></p>

### 4. O que deu errado no caminho, e o que isso ensina

**A primeira tentativa "com Headroom" não tinha Headroom.** A entrada subiu em vez de cair, e o painel não tinha registrado nada. O proxy só começou a contar depois. A queda de créditos daquela rodada (de 12.9 para 8.4) veio do **cache do provedor**, que reaproveitou quase tudo da rodada anterior. Ela virou a rodada de controle.

**O chat Copilot não passa pelo Headroom.** Com o `wrap` ligado, o `headroom wrap vscode` só interceptou a sessão **Local**. Um chat Copilot aberto ao mesmo tempo deu números praticamente idênticos aos da rodada A (152K e 112K em cache, 12.9 créditos, 16 s), sem overhead e sem registro no painel.

<p align="center"><img src="print-copilot-com-wrap.png" width="290" alt="Chat Copilot com o wrap ligado: números iguais aos da rodada sem Headroom"><br><sub>Chat Copilot com o <code>wrap</code> ligado: números iguais aos da rodada A.</sub></p>

**Lição:** não basta instalar uma ferramenta de economia. **É preciso conferir no painel se o tráfego está passando por ela**, e comparar com uma rodada de controle. Duas vezes neste experimento, olhar só os créditos teria levado a uma conclusão errada.

### 5. Rodada extra: uma entrada volumosa

Para ver se o Headroom rende mais quando a entrada é grande, pedi na sessão Local:

```text
Rode no terminal "git log -p -- 17-jev-e-laya-na-pratica" e me diga, em 5 linhas, o que mudou nessa pasta ao longo dos commits. Não altere nenhum arquivo.
```

O comando gera uma saída de cerca de 2.000 linhas (85 KB). O painel acumulado depois da rodada:

![Painel do Headroom depois da rodada extra](painel-rodada-c.png)

- A economia total foi de 897 para **1,8k tokens**: a rodada extra economizou cerca de 900 tokens, **por volta de 0,5%** da entrada dela.
- Apareceram compressores novos: `compressor:diff` (para a saída do git) e `compressor:text`.
- A resposta estava correta: só 2 commits mexeram na pasta, e foi esse o resumo.

**Por que tão pouco?** O agente não despejou as 2.000 linhas no contexto. Ele **salvou a saída num arquivo temporário** (`%TEMP%\log17.txt`) e leu só o que precisava. Ou seja, o próprio agente já fez a otimização mais eficiente, que é não colocar no contexto o que não é necessário.

<p align="center"><img src="print-rodada-c.png" width="300" alt="Resposta da rodada extra, com o arquivo temporário criado fora do repositório"><br><sub>Repare na última linha: ele criou um arquivo fora do repositório sem pedir, porque a sessão Local estava em <b>Default permissions</b>.</sub></p>

Esse detalhe também entra no relato: na sessão Local, as permissões estavam em **Default**, e não em Manual, então o agente criou um arquivo fora do repositório sem pedir aprovação. É inofensivo, mas é a regra 3 da [atividade 21](../21-ia-no-dia-a-dia/) na prática: ao trocar de ambiente, confira as permissões.

**Mais um achado:** em todas as rodadas, o painel registrou requisições ao **gpt-4o-mini** que eu não fiz (10 no total). É o próprio Copilot usando um modelo pequeno em tarefas internas, como gerar o título da conversa. É a escolha de modelo por tarefa da [atividade 06](../06-slm-small-language-models/), feita pela ferramenta.

![Uso por agente e por modelo no painel](painel-agentes.png)

### 6. Cinco boas práticas de economia de tokens

| # | Prática | Por quê, segundo esta medição |
|---|---|---|
| 1 | **Colocar no contexto só o que a tarefa precisa.** Anexar o arquivo certo com `#file`, pedir para filtrar saídas grandes (`grep`, `head`, um resumo) em vez de despejar tudo | Na rodada extra, o agente salvou 2.000 linhas num arquivo e leu só o necessário. Isso economiza mais do que qualquer compressor |
| 2 | **Aproveitar o cache: um assunto por chat, e prefixos estáveis.** Não mudar instruções no meio da conversa; repetir tarefas parecidas em sequência | O cache leu 118,3k tokens com 90% de desconto, contra 1,8k economizados pela compressão. A rodada de controle custou 35% menos só por causa dele |
| 3 | **Prompt específico, com o formato da resposta.** "Em 5 linhas", "só a tabela", "sem explicação" | A saída ficou em 2K tokens em todas as rodadas, e não houve rodada de correção |
| 4 | **O modelo do tamanho da tarefa.** O rápido para perguntas simples, o maior para tarefas com várias etapas | O próprio Copilot usa o gpt-4o-mini para tarefas internas |
| 5 | **Medir antes de otimizar.** Olhar o Response details ou o painel, ter uma rodada de controle e conferir se a ferramenta está mesmo no caminho | Sem isso, eu teria atribuído ao Headroom uma economia que era do cache, e uma rodada sem Headroom teria parecido com Headroom |

---

## Material de estudo

### 1. O problema: tokens são o custo e o limite

Cada token de entrada e de saída custa dinheiro, ocupa a janela de contexto (atividade 05) e aumenta o tempo de resposta. Num chat simples, isso quase não aparece. Num agente, aparece muito, porque **o contexto inteiro é reenviado a cada passo**.

Na analogia do projeto mecânico: é como mandar o conjunto completo do equipamento ao fornecedor a cada pergunta sobre uma única peça. Funciona, mas o custo de cada envio está no que não era necessário.

### 2. De onde vêm os 153K tokens de uma tarefa pequena

Os dois JSONs desta tarefa têm cerca de 40 KB, algo como 12 mil tokens. Mesmo assim, a entrada foi de 153K. A diferença vem de três lugares:

| Origem | O que é | Dá para reduzir? |
|---|---|---|
| **Parte fixa do agente** | Instruções de sistema, definição de todas as ferramentas, lista de skills e instruções do projeto | Pouco: desligando ferramentas que não usa e mantendo as instruções curtas |
| **Ciclo do agente** | A cada passo (ler o arquivo 1, ler o arquivo 2, responder), o contexto acumulado é reenviado | Sim: tarefas menores e com menos passos |
| **Conteúdo da tarefa** | Os arquivos lidos e as saídas das ferramentas | Sim: é aqui que o contexto enxuto e o Headroom atuam |

### 3. O cache: a maior economia, e de graça

Os provedores guardam o **prefixo** do contexto, a parte do começo que se repete entre pedidos. Quando o próximo pedido começa igual, essa parte é lida do cache com um grande desconto. No painel do Headroom, o desconto aparece como **90% off** para o Copilot.

![Impacto do cache de prefixo no painel do Headroom](painel-cache.png)

É por isso que a rodada de controle saiu 35% mais barata. O que quebra o cache é mudar o começo do contexto: trocar as instruções, mudar de modelo, editar uma mensagem antiga. Uma boa ferramenta de compressão precisa **não quebrar o cache**, e o painel mostra que o Headroom não quebrou (0 busts).

### 4. Como o Headroom funciona

![Onde o Headroom atua, e onde ele não atua](onde-o-headroom-atua.png)

1. **Proxy local.** O `wrap` faz o tráfego da sessão passar por um servidor na sua máquina antes de ir para o provedor.
2. **Roteamento por tipo de conteúdo.** Um roteador identifica se o trecho é JSON, diff, código ou texto e escolhe o compressor. Nesta entrega apareceram o `tabular`, o `diff` e o `text`.
3. **Compressão reversível.** O original fica guardado localmente, e o modelo pode pedir o trecho completo de volta se precisar. A compressão não é um corte às cegas.
4. **Painel.** Registra tokens antes e depois, custo, cache e overhead.

O fabricante anuncia 60 a 95% de economia para JSON e 15 a 20% para agentes de código. Esses números dependem de o conteúdo comprimível ser a maior parte do contexto. Nesta medição, não era.

### 5. Quando o Headroom compensa

| Situação | Compensa? |
|---|---|
| Logs longos, respostas de API com centenas de registros, saídas grandes de ferramentas entrando inteiras no contexto | Provavelmente sim: é o caso para o qual ele foi feito |
| Sessões longas, com muito histórico acumulado | Provavelmente sim |
| Tarefa curta, arquivos pequenos e com cache quente | Não: ganho de ~1%, com segundos de overhead |
| Quando o agente já filtra a saída antes de ler | Pouco: a economia já foi feita na origem |

A regra geral é a mesma de qualquer otimização: **meça no seu caso** antes de adotar.

### 6. Armadilhas

- **Atribuir economia à ferramenta errada.** O cache pode explicar uma queda de créditos que parece vir da compressão.
- **Ferramenta instalada, mas fora do caminho.** Confira no painel se a requisição apareceu.
- **Ignorar a latência.** 1% de tokens não compensa 5 s a mais por resposta no trabalho do dia a dia.
- **Trocar de ambiente sem conferir as permissões.** A sessão Local estava em Default permissions.
- **Comprimir dado sensível achando que ele "sumiu".** O conteúdo continua indo para o modelo, só que menor, e o original fica guardado na sua máquina.
- **Esquecer de desligar.** No fim, `headroom unwrap copilot`.

### 7. Como medir

| Onde | O que mostra |
|---|---|
| Response details (chat Copilot) | Tokens de entrada, em cache e de saída de uma resposta |
| Rodapé da resposta | Créditos e tempo |
| Painel do Headroom | Antes e depois da compressão, compressor usado, cache, overhead, uso por modelo |
| Rodada de controle | O que mudaria sem a ferramenta, nas mesmas condições |

### 8. Conexão com as outras atividades

- **05 · Tokens e janela de contexto:** o que é um token e por que a janela tem limite.
- **06 · SLM:** o modelo menor quando basta, inclusive o que o Copilot faz sozinho.
- **09 · Engenharia de contexto:** o contexto enxuto é a prática número 1.
- **16 · Harness:** o ciclo do agente que reenvia o contexto a cada passo.
- **20 · Agent Skills:** carregar instruções só quando a tarefa pede também é economia de tokens.
- **21 · IA no dia a dia:** a regra de conferir as permissões ao trocar de ambiente.

### 9. Vocabulário

| Termo | Significado |
|---|---|
| Input / output tokens | Tokens enviados ao modelo e gerados por ele |
| Cached input tokens | Tokens de entrada lidos do cache, cobrados com desconto |
| Prefix cache | Cache do começo do contexto, reaproveitado entre pedidos |
| Cache bust | Quando uma mudança no começo do contexto invalida o cache |
| Context compression | Reduzir o conteúdo antes de enviá-lo ao modelo |
| Proxy | Servidor no meio do caminho entre o cliente e a API |
| Overhead | Tempo extra que a ferramenta acrescenta |
| Control run | Rodada nas mesmas condições, sem a mudança testada |

### Fontes

- [Headroom: repositório e documentação](https://github.com/headroomlabs-ai/headroom)
- [Headroom no PyPI](https://pypi.org/project/headroom-ai/)
- [VS Code: entender os modelos de linguagem (qualidade, velocidade e custo)](https://code.visualstudio.com/docs/copilot/concepts/language-models)
- [VS Code: escolher o modelo no chat](https://code.visualstudio.com/docs/copilot/customization/language-models)
- [GitHub Docs: boas práticas para usar o Copilot](https://docs.github.com/en/copilot/get-started/best-practices)

---

## Teste seu entendimento

> [!TIP]
> Três perguntas para conferir o que ficou da atividade. Tente responder antes de abrir a resposta: cada explicação mostra por que a alternativa certa está certa e por que cada uma das outras falha.

### Pergunta 1

A segunda rodada sem Headroom custou 8.4 créditos, contra 12.9 da primeira. O que explica a queda?

- A) A compressão do Headroom
- B) O cache do provedor, que reaproveitou o começo do contexto da rodada anterior
- C) O modelo respondeu com menos tokens de saída
- D) Os arquivos JSON ficaram menores

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: B.** O total de entrada até subiu (189K), mas 169K vieram do cache, com desconto. O que é cobrado cheio caiu pela metade.

- **A)** O Headroom não estava no caminho nessa rodada; o painel ainda nem registrava requisições.
- **C)** A saída ficou em 2K tokens nas duas rodadas.
- **D)** Os arquivos eram os mesmos.

</details>

### Pergunta 2

Com o `headroom wrap vscode` ligado, um chat Copilot deu os mesmos números da rodada sem Headroom. Qual é a conclusão certa?

- A) O Headroom não funciona
- B) O Headroom comprime, mas o Copilot desfaz a compressão
- C) Aquela sessão não passou pelo proxy; é preciso conferir no painel se a requisição foi registrada
- D) O modelo escolhido não é compatível

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** Na sessão Local, o painel registrou e comprimiu. No chat Copilot, nada foi registrado e não houve overhead: o tráfego foi direto para a API.

- **A)** Ele funcionou na sessão Local, com 897 tokens economizados.
- **B)** Não há "descompressão" do lado do Copilot; a requisição simplesmente não passou por ele.
- **D)** O mesmo modelo foi usado nas duas sessões.

</details>

### Pergunta 3

Qual prática economizou mais tokens nesta entrega?

- A) A compressão do Headroom
- B) Trocar para um modelo maior
- C) Não colocar no contexto o que não é necessário, como o agente fez ao salvar o `git log` num arquivo e ler só o que precisava
- D) Desligar o cache

<details>
<summary><b>Ver resposta</b></summary>

**Resposta: C.** As 2.000 linhas do `git log -p` nunca entraram inteiras no contexto. A compressão só tem o que fazer com o que entra.

- **A)** A compressão economizou cerca de 1% nas rodadas medidas.
- **B)** Um modelo maior não reduz tokens; normalmente custa mais por token.
- **D)** O cache foi a maior fonte de economia em dinheiro; desligá-lo aumentaria o custo.

</details>

---

[← 21 · IA e produtividade no dia a dia](../21-ia-no-dia-a-dia/) · [Índice da trilha](../)
