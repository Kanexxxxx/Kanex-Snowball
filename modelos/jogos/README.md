# Reaproveitar uma mecânica em jogos diferentes

Este modelo mostra como separar **a regra de progresso** (o que conta como avanço) da apresentação, para usar a
mesma lógica em vários jogos e motores.

## Jogue primeiro

Abra `index.html` no navegador para jogar **Arquivo da maré**, sem internet. Encontre três pares em seis tentativas
para acender o farol. Se a maré cobrir as pistas, use **Recomeçar** para embaralhar o tabuleiro e recuperar as seis
tentativas.

## Como a regra funciona

`estado.js` guarda o progresso separado da tela. Uma partida tem metas, e **cada evento conta uma vez só**.

| Jogo | O que é um evento |
|---|---|
| memória | um par encontrado |
| corrida | um checkpoint, pelo identificador dele |
| exploração | um lugar visitado |

## Em outros motores

**Godot 4.** Anexe `objetivo.gd` a um Node da fase, escolha o alvo no Inspector e chame `registrar` com o
identificador estável de cada item coletado. Conecte o sinal `concluido` à mudança de fase.

**Roblox Studio.** Crie um ModuleScript com `Objetivo.luau`. Num Script do servidor:
`local rodada = require(caminho.Objetivo).novo(3)`. Depois de validar a coleta no servidor, chame
`rodada.registrar("item-1")`. Use o terceiro retorno para encerrar a partida. Crie uma instância por jogador ou por rodada.

## Os quatro testes (em qualquer motor)

| # | Teste | Resultado esperado |
|---|---|---|
| 1 | registrar o mesmo item duas vezes | conta uma vez |
| 2 | cumprir a última meta | a partida termina |
| 3 | registrar um evento depois do fim | é ignorado |
| 4 | reiniciar a rodada | o progresso volta a zero |

Anote o resultado observado, o motor e a versão. Para outro motor, porte as regras e rode os mesmos quatro testes.
