# Cenas e nós

- Tudo no Godot é um **nó**; nós formam uma árvore; uma árvore salva vira uma **cena** (`.tscn`).
- Uma cena pode ser instanciada dentro de outra. Pense em "prefab": `Jogador.tscn`, `Moeda.tscn`, `Fase1.tscn`.
- Nó raiz por tipo de coisa:
  - personagem 2D controlado: `CharacterBody2D` com `CollisionShape2D` e `Sprite2D`/`AnimatedSprite2D`;
  - objeto que só detecta toque (moeda, espinho, zona de vitória): `Area2D` com `CollisionShape2D`;
  - caixa empurrável pela física: `RigidBody2D`; chão e paredes: `StaticBody2D` ou `TileMapLayer`;
  - em 3D, os mesmos nomes com `3D` no fim.
- Acesse filhos com `$NomeDoFilho` ou `%NomeUnico` (marque "Access as Unique Name" no editor). Evite caminhos longos
  como `get_node("../../UI/Placar")`: quebram quando a árvore muda. Prefira sinais (veja `sinais-e-grupos.md`).
- Instanciar por código:
  ```gdscript
  const MOEDA := preload("res://cenas/moeda.tscn")
  func soltar_moeda(pos: Vector2) -> void:
      var m := MOEDA.instantiate()
      m.global_position = pos
      add_child(m)
  ```
- Remover: `queue_free()` (no fim do quadro), nunca `free()` no meio de um sinal de física.
- Trocar de fase: `get_tree().change_scene_to_file("res://cenas/fase2.tscn")`. Reiniciar: `get_tree().reload_current_scene()`.
- Organização de pastas que aguenta crescer: `cenas/`, `scripts/` (ou script junto da cena), `arte/`, `audio/`, `dados/`.
