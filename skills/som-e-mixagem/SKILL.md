---
name: som-e-mixagem
description: Misturar narração e efeito local.
---

# Misturar narração e efeito local

Um efeito sonoro bem colocado faz a ação "acontecer" na tela; mal colocado, cobre a fala. Esta skill coloca **um
efeito autorizado, no tempo certo**, sem estragar a narração original.

## Quando usar

- Quando uma ação visível pede som (porta, queda, clique, notificação).
- Depois da narração aprovada.

## Passos

1. Escolha um efeito com licença clara e registre a origem (veja `licenca-por-insumo`).
2. Meça o segundo exato da ação no vídeo.
3. Misture sem mexer no original:
   `python3 ferramentas/sfx.py --segundo <s> --ganho <dB> <voz.wav> <efeito.wav> <saida-v2.wav>`
4. Ouça o trecho: o efeito cobre alguma sílaba? Se sim, ajuste o segundo ou baixe o ganho.
5. Compare no volume de celular.
6. Rode `python3 ferramentas/midia.py verificar` no resultado e anote pico e volume integrado.

## Se… então

| Se… | Então |
|---|---|
| o efeito cobre a fala | baixe o ganho em 3 dB ou desloque meio segundo |
| a ação é rápida e o efeito longo | corte o efeito antes de misturar |
| há muitos efeitos no mesmo trecho | fique com o mais importante |
| ninguém ouviu ainda | registre a revisão humana como pendente |

## Entrega

Faixa mixada com nome versionado, créditos do efeito e revisão humana registrada. Salve o caminho na passagem do episódio.

## Não faça

- sobrescrever a narração original;
- usar efeito sem origem;
- colocar efeito em toda ação só porque dá.
