# Depuração e desempenho

**Depurar**
- Leia o painel **Depurador → Erros** de cima para baixo; clique no erro para ir à linha.
- `print()` e `print_debug()` (mostra arquivo e linha); `breakpoint` ou clique na margem para pausar ali.
- Aba **Árvore remota** (com o jogo rodando): mostra os nós vivos e seus valores agora.
- Depurar → "Formas de colisão visíveis" e "Navegação visível" resolvem metade dos bugs de física.
- `assert(vida >= 0, "vida negativa")` pega estado impossível cedo (só roda em modo debug).

**Desempenho**
- Meça antes de otimizar: **Depurador → Profiler** (tempo por função) e **Monitores** (FPS, objetos, desenhos).
- Suspeitos comuns: `get_node()` ou busca em grupo dentro de `_process`; instanciar e liberar centenas de
  balas por segundo (reaproveite com um "pool"); muitas luzes com sombra; partículas demais; sprites enormes.
- Lógica que não precisa rodar todo quadro: `Timer`, ou desligue com `set_process(false)` quando longe da câmera
  (`VisibleOnScreenNotifier2D`).
- Em 3D: LOD automático e oclusão (`OccluderInstance3D`) para cenas grandes; texturas comprimidas no import.
- Meta realista: 60 quadros por segundo estáveis no aparelho mais fraco que a pessoa quer atingir.
