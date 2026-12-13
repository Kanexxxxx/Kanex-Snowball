---
name: godot-do-zero-ao-jogavel
description: Fazer um jogo no Godot 4 sair do zero até uma versão jogável com vitória, derrota e reinício — cenas e nós, GDScript, sinais, autoloads, recursos, máquina de estados, física 2D e 3D, animação, áudio, shaders, interface, depuração, desempenho, testes e exportação pela linha de comando. Use quando a pessoa estiver fazendo ou travada num jogo em Godot.
---

# Godot do zero ao jogável

Escrita pelo Kanex Snowball para cobrir, num só lugar, o que várias skills de Godot avulsas faziam
(veja `recursos/acervo-referencias.json`). Vale para **Godot 4.x**; se a pessoa estiver no 3.x, avise
que nomes mudaram (`KinematicBody` virou `CharacterBody`, `yield` virou `await`) e confirme a versão antes.

## Antes de escrever código

1. Pergunte qual é **a mecânica de 10 segundos**: o que o jogador faz repetidamente (pular, mirar, arrastar, desviar).
2. Pergunte **2D ou 3D**. Se a pessoa não souber, recomende 2D para a primeira versão: metade do trabalho.
3. Combine o **fim da primeira prova**: uma fase com um jeito de ganhar, um de perder e um botão de recomeçar.
   Nada de menu, loja, save ou fase 2 antes disso.

## Ordem de construção

| Passo | Entrega que dá para testar | Referência |
|---|---|---|
| 1 | Personagem se mexendo na tela com o teclado ou toque | `references/cenas-e-nos.md`, `references/gdscript.md` |
| 2 | Colisão com chão, paredes e um perigo | `references/fisica.md` |
| 3 | Condição de vitória e de derrota, com reinício | `references/sinais-e-grupos.md`, `references/autoload.md` |
| 4 | Estados do personagem sem `if` espalhado | `references/maquina-de-estados.md` |
| 5 | Animação, som e um efeito visual | `references/animacao.md`, `references/audio.md`, `references/shaders.md` |
| 6 | Placar, vidas e tela de fim | `references/interface.md` |
| 7 | Dados ajustáveis sem mexer em código (velocidade, vida, inimigos) | `references/resources.md` |
| 8 | Rodar liso e sem erro no console | `references/depuracao-e-desempenho.md` |
| 9 | Testes das regras que não podem quebrar | `references/testes.md` |
| 10 | Exportar e mandar para alguém jogar | `references/linha-de-comando.md` |

Para 3D, leia também `references/3d.md` antes do passo 2.

## Regras de trabalho

- Depois de cada passo, rode o jogo (F5 no editor ou `godot --path . ` na linha de comando) e conte à
  pessoa o que ela vai ver. Não diga que funciona sem ter rodado.
- Uma cena por coisa que existe no jogo (jogador, inimigo, moeda, fase). Cena pequena é cena reaproveitável.
- Nomeie em português ou em inglês, mas nunca misture no mesmo projeto.
- Arte provisória com formas simples (`ColorRect`, `Polygon2D`, `MeshInstance3D` com caixa) até a mecânica divertir.
  Arte de terceiros: confira a licença e registre de onde veio.
- Se a pessoa travar duas vezes no mesmo erro, pare, leia o console inteiro com ela e explique a linha que importa.

## Sinais de que o jogo está crescendo demais

- Mais de três tipos de inimigo antes de alguém de fora jogar.
- Sistema de save antes de existir uma fase completa.
- Script com mais de 300 linhas: quebre em componentes (nó filho com script próprio).

Quando alguém de fora jogar até o fim e der uma opinião, a etapa 3 do caminho Kanex terminou.
