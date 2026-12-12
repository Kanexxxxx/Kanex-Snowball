# Exemplo: loop satisfatório em 3D (Bichudário)

O Bichudário organiza cada peça por tema e prepara título e hashtags junto com a exportação. Este exemplo mostra
o processo com material próprio: **uma bolinha passa entre três obstáculos e volta exatamente ao ponto de partida**,
fechando um loop que dá para assistir repetidas vezes.

## Passo a passo

| # | Etapa | Como conferir |
|---|---|---|
| 1 | Modele volumes simples (bolinha, três obstáculos, chão) | a ação se entende sem textura |
| 2 | Anime a passagem e o retorno | o primeiro e o último quadro são iguais |
| 3 | Confira o ponto de repetição | câmera, sombras e velocidade batem no corte |
| 4 | Faça uma prévia curta na máquina detectada | anote o tempo por quadro |
| 5 | Estime o render inteiro com esse tempo | decida resolução e horário |
| 6 | Escolha o som de contato | o som começa no quadro exato da colisão |
| 7 | Entregue o loop e o texto da postagem separados | título e hashtags em arquivo próprio |

## Se… então

| Se… | Então |
|---|---|
| o loop "pula" no corte | compare posição e velocidade no primeiro e no último quadro |
| o render vai demorar horas | reduza amostras ou rode à noite (veja `gpu-em-compartilhamento`) |
| o som está atrasado | veja a skill `ritmo-com-impacto` |

Skills úteis: `blender-previs-local`, `som-e-mixagem`, `titulos-e-creditos`.
