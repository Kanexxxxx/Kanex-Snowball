# Animação

- `AnimatedSprite2D` + `SpriteFrames`: o jeito mais rápido para sprites quadro a quadro.
- `AnimationPlayer`: anima **qualquer propriedade** (posição, cor, visibilidade, chamada de função) numa linha do tempo.
  Use para portas, plataformas, flash de dano, cutscene curta.
- `AnimationTree`: mistura e transições (andar → correr suave, 8 direções com `BlendSpace2D`). Só quando o
  `AnimationPlayer` puro já não dá conta.
- `Tween` para movimento pontual por código, sem criar animação:
  ```gdscript
  var t := create_tween()
  t.tween_property($Sprite2D, "scale", Vector2(1.3, 1.3), 0.08)
  t.tween_property($Sprite2D, "scale", Vector2.ONE, 0.12)
  ```
- "Suco" barato que deixa o jogo vivo: piscar ao levar dano, pequeno tremor de câmera, partículas ao coletar,
  pausa de 0,05 s no impacto (`Engine.time_scale` por um instante).
- Animação com evento: adicione uma faixa "Call Method" no `AnimationPlayer` para tocar o som do passo
  ou ligar a hitbox do ataque no quadro certo.
- Esperar acabar: `await $Anim.animation_finished`.
