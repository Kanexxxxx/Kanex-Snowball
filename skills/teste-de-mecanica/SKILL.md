---
name: teste-de-mecanica
description: Validar o núcleo jogável de um jogo (objetivo, controles, feedback, vitória, derrota e reinício) antes de investir em arte extensa ou compras.
---

# Teste de mecânica central de jogo

## Quando usar
- Na primeira prova jogável de qualquer jogo (Web, Godot, Roblox ou outro motor), antes de expandir mapas, skins ou comprar assets.

## Procedimento
1. **Regra do loop mínimo verificável:** o protótipo deve permitir que outra pessoa entenda em segundos qual é o objetivo, execute a ação principal com resposta imediata (feedback visual/sonoro), consiga **vencer**, consiga **falhar** e consiga **reiniciar limpo** sem recarregar manualmente ou corromper estado.
2. **Controle de escopo e orçamento:** congele compras de assets/plugins e ferramentas pagas até a mecânica central provar diversão e estabilidade técnica.
3. **Registro de progresso real:** acompanhe sistemas em `docs/ESTADO.md` e decisões em `docs/decisoes.md`, distinguindo "pasta criada" de "mecânica testada no motor real".
4. **Casos negativos:** teste colisão nos limites, clique/tecla repetida, pausa/retomada e reinício após game over (verificando se placar, vidas, timers e entidades resetam sem vazamento).

## Critério de aprovação
- Partida completa executada do início ao reinício com evidência registrada e lista priorizada de ajustes.

## Exemplo

Jogo de navegador: um peixe que come bolhas e foge de anzóis.

1. **Loop mínimo:** mover, comer bolha (+1), encostar no anzol (perde), reiniciar.
2. **Teste com 3 pessoas que nunca jogaram:**

| Pessoa | Entendeu o objetivo em | Partida até o fim? | Observação |
|---|---|---|---|
| A | 4 s | sim, 38 pontos | quis jogar de novo |
| B | 15 s | sim | achou que as bolhas machucavam |
| C | 6 s | não | o anzol ficava invisível sobre o fundo escuro |

3. **Casos negativos:**
   - nadar contra a borda da tela: o peixe saía da tela (bug);
   - tecla segurada: velocidade normal;
   - pausar no meio de um salto: ok;
   - reiniciar depois de perder: o placar voltava ao valor da partida anterior (bug).
4. **Lista priorizada:**
   1. placar não zera;
   2. peixe sai da tela;
   3. anzol pouco visível;
   4. bolha confundida com perigo.

## Se… então

| Se… | Então |
|---|---|
| ninguém entende o objetivo em 10 s | mude a primeira tela, não o tutorial |
| todos perdem no mesmo ponto | é o desenho do nível, não a habilidade |
| a pessoa para e não quer outra partida | a mecânica ainda não diverte; mude a regra antes da arte |
| há vontade de comprar assets | só depois de a lista acima estar vazia |

## Como conferir

- [ ] Pelo menos duas pessoas de fora jogaram uma partida completa.
- [ ] Reiniciar zera placar, vidas, tempo e inimigos.
- [ ] Os bugs estão anotados com o passo a passo para repetir.
- [ ] `docs/ESTADO.md` diferencia "feito" de "testado".

## Não faça

- polir arte antes de alguém jogar;
- contar como teste a sua própria partida;
- acrescentar fases para compensar uma mecânica que não diverte.
