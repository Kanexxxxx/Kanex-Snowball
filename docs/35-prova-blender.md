# Prova de movimento no Blender

Comece com uma ação que pode falhar de modo visível. Este exemplo usa uma peça quadrada com uma marca azul assimétrica. O desenho permite conferir se o giro revela uma face diferente e se o vínculo da marca ao corpo se mantém.

1. Confira que a câmera ativa enquadra a peça e que o destino está livre.
2. Rode no Blender em segundo plano e examine os três quadros antes de pedir uma animação completa.

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 2 --python modelos/projetos/blender_prova_de_movimento.py -- MinhaProva
```

3. Compare a orientação e a legibilidade da marca no início, no meio e no fim. Se a posição cair fora do quadro, corrija câmera ou escala e renderize em outra pasta.
4. Abra `prova.blend`, mova o cursor da linha do tempo e verifique a mesma trajetória. Registre o motor e a versão usados.

O exemplo adapta o procedimento de referência, enquadramento e conferência de fotogramas observado no material atribuído a Finn Ardley. Os objetos e o script são originais. Receitas, ativos, exemplos de criadores, dependências e hooks do pacote de origem exigem confirmação individual de procedência antes de redistribuição. O caminho testável usa Blender local, com o MCP como opção para uma cena descartável após escolher uma versão adequada. [Render pela linha de comando](https://docs.blender.org/manual/en/latest/advanced/command_line/render.html) · [Integração MCP de terceiros](https://github.com/ahujasid/mcp-for-blender)

O ensaio no Blender 5.2.2 LTS produziu um arquivo editável e três quadros PNG de 480 × 480. O servidor MCP local não respondeu e o conector apontou divergência de protocolo com o add-on instalado. A prova usa a CLI e preserva o ambiente do Blender aberto.
