---
name: pipeline-de-assets-3d
description: Passar um modelo 3D entre criação e motor.
---

# Levar um modelo 3D da criação até o motor do jogo

Modelo que entra no motor com escala errada, de lado ou sem colisão dá retrabalho. Esta skill define as regras
e testa com **um objeto de prova** antes de exportar tudo.

## Quando usar

- Ao começar a criar modelos para um jogo (Blender → Godot, Unity, Unreal).

## Passos

| Defina | Exemplo |
|---|---|
| Escala | 1 unidade = 1 metro |
| Orientação | qual eixo é "para cima" e "para frente" |
| Pivô | no chão, no centro da base |
| Formato | glTF (.glb) quando possível |
| Nomes | `prop_caixa_01`, sem espaços |

Exporte um objeto de teste e confira no motor: importação, colisão, luz e memória.

## Se… então

| Se… | Então |
|---|---|
| o objeto chega deitado | ajuste a orientação na exportação, não no motor |
| chega gigante ou minúsculo | ajuste a escala da cena de origem |
| usa texturas de terceiros | registre a licença |

## Entrega

Um objeto original que entra no motor sem ajuste manual, com as regras registradas.

## Não faça

- exportar 50 modelos antes de testar um;
- corrigir à mão no motor cada importação;
- usar modelos de lojas sem guardar a licença.
