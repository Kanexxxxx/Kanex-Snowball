# Interface (Control)

- Interface fica num `CanvasLayer` (não se mexe com a câmera) com nós `Control`.
- Use **contêineres** em vez de posicionar à mão: `VBoxContainer`, `HBoxContainer`, `MarginContainer`,
  `GridContainer`. Eles se ajustam a qualquer tela.
- Âncoras: o menu "Layout" no topo do editor (`Full Rect`, `Center`, `Top Wide`…) prende o nó às bordas.
- Tela que funciona em celular e PC: Projeto → Configurações → Janela → Stretch mode `canvas_items`,
  aspect `expand`. Teste girando a janela.
- Tema: crie um `Theme` (fonte, cores, estilo de botão) e aplique na raiz da interface. Fonte com licença aberta.
- Placar ligado ao jogo por sinal, nunca lendo o jogador todo quadro:
  ```gdscript
  func _ready() -> void:
      Jogo.pontos_mudaram.connect(func(t): $Placar.text = "Moedas: %d" % t)
  ```
- Pausa: `get_tree().paused = true`; no menu de pausa, `process_mode = PROCESS_MODE_WHEN_PAUSED`.
- Acessibilidade mínima: texto grande o bastante para celular, contraste alto, botões navegáveis por teclado
  e controle (`focus_neighbor_*`, `grab_focus()` no primeiro botão).
