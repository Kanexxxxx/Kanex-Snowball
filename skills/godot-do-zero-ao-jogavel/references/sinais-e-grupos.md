# Sinais e grupos

**Sinal** é o nó avisando "aconteceu algo" sem saber quem escuta. Deixa as cenas independentes.

```gdscript
# moeda.gd
extends Area2D
signal coletada(valor: int)
func _on_body_entered(corpo: Node2D) -> void:
    if corpo.is_in_group("jogador"):
        coletada.emit(1)
        queue_free()
```
```gdscript
# fase.gd — quem conecta é o "pai" que conhece os dois lados
func _ready() -> void:
    for m in get_tree().get_nodes_in_group("moedas"):
        m.coletada.connect(_somar_pontos)
```

- Conectar pelo editor (aba Nó → Sinais) ou por código com `sinal.connect(funcao)`. Em Godot 4 não use strings.
- Regra prática: **sinal sobe, chamada desce**. O filho emite; o pai chama métodos dos filhos.
- **Grupos** marcam nós por papel: `add_to_group("inimigos")` ou na aba Nó → Grupos.
  - `get_tree().get_nodes_in_group("inimigos")` lista todos;
  - `get_tree().call_group("inimigos", "congelar")` chama um método em todos.
- Vitória e derrota limpas: a fase escuta `jogador.morreu` e `zona_final.body_entered`, e só ela decide trocar de cena.
- Sinal conectado a nó já liberado gera erro: desconecte em `_exit_tree()` se a conexão for para um autoload.
