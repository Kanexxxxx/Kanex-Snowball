# Godot 4. Anexe a um Node e conecte as áreas ou eventos da sua fase a registrar().
extends Node
signal progresso(atual: int, alvo: int)
signal concluido
@export_range(1, 10000) var alvo: int = 3
var vistos: Dictionary = {}

func registrar(id_evento: StringName) -> void:
	if id_evento == &"" or vistos.has(id_evento) or vistos.size() >= alvo:
		return
	vistos[id_evento] = true
	progresso.emit(vistos.size(), alvo)
	if vistos.size() == alvo:
		concluido.emit()

func reiniciar() -> void:
	vistos.clear()
	progresso.emit(0, alvo)
