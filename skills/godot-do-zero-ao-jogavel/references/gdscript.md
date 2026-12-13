# GDScript (Godot 4)

- Use **tipos**: `var vida: int = 3`, `func dano(qtd: int) -> void:`. O editor avisa erros antes de rodar
  e o código fica mais rápido. `:=` infere o tipo (`var vel := Vector2.ZERO`).
- Ciclo de vida:
  - `_ready()`: uma vez, quando o nó entra na árvore com os filhos prontos;
  - `_process(delta)`: todo quadro (lógica visual);
  - `_physics_process(delta)`: passo fixo de física (movimento e colisão);
  - `_unhandled_input(event)`: entrada que a interface não consumiu.
- Variáveis ajustáveis no editor: `@export var velocidade := 200.0`; agrupar com `@export_group("Movimento")`.
- Referências a filhos prontas no início: `@onready var sprite: Sprite2D = $Sprite2D`.
- Entrada: crie ações em Projeto → Configurações → Mapa de entrada (`pular`, `esquerda`…). No código,
  `Input.get_axis("esquerda", "direita")` e `Input.is_action_just_pressed("pular")`. Nunca teste tecla fixa.
- Movimento de plataforma mínimo:
  ```gdscript
  extends CharacterBody2D
  @export var velocidade := 220.0
  @export var pulo := -420.0
  var gravidade: float = ProjectSettings.get_setting("physics/2d/default_gravity")
  func _physics_process(delta: float) -> void:
      if not is_on_floor():
          velocity.y += gravidade * delta
      if Input.is_action_just_pressed("pular") and is_on_floor():
          velocity.y = pulo
      velocity.x = Input.get_axis("esquerda", "direita") * velocidade
      move_and_slide()
  ```
- Esperar: `await get_tree().create_timer(0.5).timeout`; esperar um sinal: `await animacao.animation_finished`.
- `class_name Inimigo` registra o tipo globalmente (dá para usar `if corpo is Inimigo`).
- Enum para estados e tipos: `enum Estado { PARADO, ANDANDO, PULANDO }`.
- Erro comum: mexer em `position` de um `CharacterBody2D` em vez de usar `velocity` + `move_and_slide()` — atravessa paredes.
