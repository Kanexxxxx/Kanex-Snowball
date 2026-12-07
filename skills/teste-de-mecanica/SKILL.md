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
