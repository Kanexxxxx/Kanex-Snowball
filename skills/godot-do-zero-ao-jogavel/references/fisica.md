# Física e colisão

- **Camadas e máscaras** (Inspetor → Collision): *camada* = o que eu sou; *máscara* = o que eu enxergo.
  Nomeie em Projeto → Configurações → Nomes de camadas (1 mundo, 2 jogador, 3 inimigos, 4 coletáveis).
  Moeda: camada 4, máscara 2. Assim ela só reage ao jogador.
- `CharacterBody2D/3D`: você controla. `move_and_slide()` desliza em paredes; `is_on_floor()`, `is_on_wall()`
  e `get_slide_collision(i)` dizem no que bateu.
- `RigidBody`: a física controla. Empurre com `apply_central_impulse()`; não mude `position` direto.
- `Area`: só detecta (`body_entered`, `area_entered`). Para dano, zona de vitória, gatilho de diálogo.
- `RayCast2D/3D`: "tem chão à frente?" para inimigo não cair da plataforma; "tem linha de visão?".
- Coisas rápidas atravessando paredes: ative CCD no `RigidBody` ou use raycast entre a posição anterior e a atual.
- Formas de colisão simples (cápsula, retângulo, caixa) são mais estáveis e rápidas que polígonos detalhados.
- Em 3D, use `CharacterBody3D` com `CapsuleShape3D`; gravidade vem de `physics/3d/default_gravity`.
  O motor Jolt (padrão nas versões recentes do 4.x, ou ativável em Configurações → Física 3D) é mais estável para muitos corpos.
- Pulo gostoso: "coyote time" (aceitar pulo até ~0,1 s depois de sair da borda) e "buffer" (lembrar o botão
  apertado ~0,1 s antes de tocar o chão). Pequeno, mas muda a sensação inteira.
