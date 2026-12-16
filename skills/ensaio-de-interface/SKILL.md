---
name: ensaio-de-interface
description: Verificar um site com uma tarefa real.
---

# Testar um site com uma tarefa real

A melhor forma de saber se um site funciona é ver **uma pessoa tentando fazer uma tarefa** sem ajuda. Esta skill
conduz esse teste curto.

## Quando usar

- Etapa 3 do caminho (mostrar para alguém) e depois de cada ajuste importante.

## Passos

1. Dê um cenário sem dizer onde clicar ("Você quer encomendar 6 bolos para sábado. Faça isso.").
2. Observe e anote: o primeiro clique, onde a pessoa hesitou e onde terminou.
3. Não ajude durante o teste. Pergunte só no fim: "o que você esperava encontrar?".
4. Mude o elemento responsável pelo problema.
5. Teste de novo o mesmo cenário, também com teclado e tela pequena.

## Se… então

| Se… | Então |
|---|---|
| a pessoa não achou o botão principal | mude posição, texto ou contraste dele |
| a pessoa achou, mas desconfiou | acrescente uma prova (foto real, prazo, contato) |
| só dá para testar com amigos | avise que eles tendem a ser gentis |
| é teste remoto | peça para a pessoa narrar em voz alta enquanto usa |

## Entrega

Registro do teste (cenário, cliques, hesitação, resultado), a mudança feita e o reteste, salvos no arquivo da etapa.

## Exemplo

Site de um pet shop com banho e tosa. Cenário: "Seu cachorro precisa de banho na sexta à tarde. Marque."

| Momento | Observado |
|---|---|
| primeiro clique | "Serviços", em vez de "Agendar" |
| hesitação | 25 s na tabela de preços: não sabia o porte do cachorro ("médio é até quantos quilos?") |
| resultado | marcou, mas para a sexta da semana seguinte, porque o calendário abria no mês |
| pergunta final | "esperava ver logo os horários livres" |

Mudança: um botão "Marcar banho" no topo, que abre direto nos horários livres desta semana. O porte passou a
ser mostrado com o peso ("médio: 10 a 25 kg").

No reteste com outra pessoa, ela marcou em 40 s. Pelo teclado, o foco sumia no calendário; isso foi corrigido
e testado de novo.

## Como conferir

- [ ] O cenário foi dado sem dizer onde clicar.
- [ ] Ninguém ajudou durante o teste.
- [ ] O reteste usou o mesmo cenário depois da mudança.
- [ ] A tarefa foi feita também por teclado e numa tela de 390 px.

## Não faça

- explicar o site antes do teste;
- testar com quem fez o site;
- mudar várias coisas antes de testar de novo.
