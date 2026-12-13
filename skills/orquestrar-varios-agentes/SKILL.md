---
name: orquestrar-varios-agentes
description: Dividir uma tarefa de programação grande entre vários agentes de IA trabalhando em paralelo, cada um num worktree isolado — planejar as partes, despachar, acompanhar o progresso, ler relatórios estruturados e juntar os resultados sem conflito. Use quando uma tarefa tem partes independentes que podem andar ao mesmo tempo.
---

# Orquestrar vários agentes

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que uma skill de orquestração multiagente de origem
não confirmada fazia, em três idiomas (veja `recursos/acervo-referencias.json`).

## 1. Vale a pena?

Só divida quando as partes forem **realmente independentes** (arquivos diferentes, contrato definido entre elas).
Tarefas acopladas ficam mais lentas em paralelo: cada agente refaz o contexto e os conflitos aparecem no fim.
Para duas ou três partes pequenas, faça em sequência.

## 2. Planejar

- Escreva o objetivo geral em uma frase e o critério de pronto (testes que precisam passar).
- Quebre em partes com: escopo (quais arquivos pode tocar), entrada (o que recebe pronto), saída (o que entrega),
  e o comando de verificação.
- Defina antes os **contratos** entre partes (tipos, rotas de API, formato de dados) e coloque-os num arquivo que todos leem.

## 3. Isolar

- Um **git worktree** por agente (`git worktree add ../tarefa-a -b tarefa-a`), cada um no seu branch.
- Nenhum agente mexe nos arquivos de outro. Arquivo compartilhado (rotas, índice) é responsabilidade de um só.

## 4. Despachar

Cada agente recebe um pedido autocontido: objetivo da parte, arquivos permitidos, contratos, comando de teste,
e o **formato do relatório** de volta:
```
status: pronto | bloqueado | parcial
mudancas: lista de arquivos
testes: comando e resultado
pendencias: o que ficou faltando e por quê
```

## 5. Acompanhar e juntar

- Leia cada relatório e **confira** (rode os testes você mesmo); relatório não é prova.
- Junte um branch por vez no branch de integração, rodando a suíte inteira a cada merge.
- Conflito entre partes indica contrato mal definido: corrija o contrato antes de remendar o código.
- No fim, remova os worktrees (`git worktree remove`) e registre em `PASSAGEM.md` o que foi feito.

## Custos

Cada agente consome tokens próprios. Diga à pessoa quantos agentes pretende usar e por quê antes de começar.
