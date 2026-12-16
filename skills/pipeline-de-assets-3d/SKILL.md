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

## Exemplo

Blender para Godot 4, num jogo de fazenda.

1. Objeto de prova: `prop_cerca_01`, uma cerca de 2 m de largura por 1 m de altura.
2. No Blender, a escala da cena fica em metros, o pivô no centro da base e as transformações aplicadas
   (Ctrl+A, "All Transforms").
3. Exportação em glTF binário (`.glb`), com +Y para cima e "Apply Modifiers" ligado.
4. No Godot, a cerca entrou deitada. A causa era a rotação não aplicada no Blender: corrigida na origem, nunca no
   motor.
5. A colisão foi gerada pelo sufixo `-col` no nome da malha simples, e o personagem para na cerca.
6. Memória: 1.240 triângulos e uma textura de 1024 px, dentro do orçamento de 2 mil triângulos por objeto pequeno.

## Como conferir

- [ ] O objeto de prova entra no motor com escala, rotação e colisão certas, sem nenhum ajuste manual.
- [ ] As regras estão escritas num arquivo que acompanha o projeto.
- [ ] Os nomes seguem o padrão e não têm espaços nem acentos.
- [ ] Cada textura ou modelo de terceiros tem a licença registrada.

## Não faça

- exportar 50 modelos antes de testar um;
- corrigir à mão no motor cada importação;
- usar modelos de lojas sem guardar a licença.
