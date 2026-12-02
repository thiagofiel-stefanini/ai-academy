---
name: padrao-de-commit
description: Padrão de mensagens de commit deste repositório (Conventional Commits em português, minúsculas e sem acentos). Use quando o usuário pedir uma mensagem de commit, quiser commitar alterações, preparar um commit ou revisar mensagens de commit existentes.
---

# Padrão de mensagens de commit

Este repositório guarda as entregas da trilha AI Academy. Todas as mensagens de commit seguem o mesmo padrão, para o histórico ser lido como um índice do que foi feito.

## Formato

```
<tipo>: <descrição>
```

- Uma linha só, sem corpo, com no máximo 72 caracteres.
- **Tipo** em inglês, do Conventional Commits.
- **Descrição** em português, toda em minúsculas e **sem acentos nem cedilha** (`navegacao`, não `navegação`).
- A descrição começa com um verbo no presente, na terceira pessoa: `adiciona`, `atualiza`, `corrige`, `remove`, `liga`, `destaca`, `executa`.
- Sem ponto final.

## Tipos

| Tipo | Quando usar |
|---|---|
| `docs` | READMEs, material de estudo, diagramas, prints e entregas de atividade |
| `feat` | Código novo que faz algo novo (scripts, exemplos executáveis) |
| `fix` | Correção de código ou de um erro em material já publicado |
| `chore` | Configuração do repositório: `.gitignore`, `.github/`, skills, ferramentas |
| `test` | Só testes, sem mudar o código testado |

Se a mudança mistura tipos, use o tipo da parte principal. Uma entrega de atividade com código de exemplo continua sendo `docs`.

## Entrega de atividade

Para a entrega de uma atividade nova, use sempre:

```
docs: adiciona entrega da atividade <NN> - <titulo da atividade>
```

## Exemplos reais deste repositório

```
docs: adiciona entrega da atividade 19 - copilot no modo agente
docs: liga a atividade 16 ao indice, ao mapa da trilha e a navegacao
docs: destaca o teste de entendimento no final de cada atividade
docs: executa exemplos das atividades 14 e 15 e atualiza servidor mcp para o sdk 2.x
```

## Exemplos errados, e por quê

| Mensagem | Problema |
|---|---|
| `Add activity 20` | Descrição em inglês e com maiúscula |
| `docs: adiciona navegação` | Tem acento |
| `docs: Adicionada a entrega.` | Maiúscula, verbo no particípio e ponto final |
| `update files` | Sem tipo e sem dizer o que mudou |

## Como agir

1. Veja o que está pendente com `git status` e, se precisar, `git diff --stat`.
2. Proponha **uma** mensagem no padrão acima e explique em uma linha a escolha do tipo.
3. Mostre os comandos para o usuário rodar a partir da raiz do repositório: `git add` com os caminhos pendentes, `git commit -m "<mensagem>"` e `git push`.
4. **Não execute `git commit` nem `git push`.** Quem commita é o usuário, depois de revisar.
