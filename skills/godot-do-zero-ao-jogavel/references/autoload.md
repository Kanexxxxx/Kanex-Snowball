# Autoload (singletons)

Autoload é um script ou cena carregado antes de tudo e que vive o jogo inteiro. Projeto → Configurações → Globais.

**Use para:** pontuação e vidas entre fases, configurações (volume, idioma), troca de cena com transição,
um barramento de eventos (`Eventos.gd` só com sinais), save/load.

**Não use para:** estado de um inimigo ou da fase atual. Autoload demais vira variável global e esconde bugs.

```gdscript
# jogo.gd, registrado como "Jogo"
extends Node
signal pontos_mudaram(total: int)
var pontos := 0:
    set(v):
        pontos = v
        pontos_mudaram.emit(pontos)
func reiniciar() -> void:
    pontos = 0
    get_tree().reload_current_scene()
```

- De qualquer lugar: `Jogo.pontos += 1`.
- Barramento de eventos: `Eventos.jogador_morreu.emit()` em um lugar, `Eventos.jogador_morreu.connect(...)` em outro.
  Ótimo para avisar a interface sem caminho de nó; ruim se tudo passar por ali — fica impossível rastrear.
- Save simples: `FileAccess.open("user://save.json", FileAccess.WRITE)` + `JSON.stringify(dados)`.
  `user://` é a pasta certa em todas as plataformas; nunca grave em `res://` no jogo exportado.
