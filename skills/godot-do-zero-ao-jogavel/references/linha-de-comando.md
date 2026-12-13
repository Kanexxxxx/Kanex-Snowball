# Linha de comando e exportação

- Abrir o projeto: `godot --path caminho/do/projeto -e`; rodar direto: `godot --path caminho/do/projeto`.
- Rodar sem janela (CI, servidor, testes): `godot --headless --path . -s res://testes/rodar.gd`
  (para GUT: `godot --headless -s addons/gut/gut_cmdln.gd -gexit`).
- Importar os recursos antes do primeiro build em máquina limpa: `godot --headless --path . --import`.
- **Exportar**:
  1. Editor → Projeto → Exportar → adicione o modelo (Windows, Linux, Web, Android). Baixe os
     "export templates" da mesma versão do editor quando ele pedir.
  2. Pela linha de comando: `godot --headless --path . --export-release "Web" build/web/index.html`.
- **Web** é o jeito mais fácil de mandar para alguém jogar: suba a pasta no itch.io (marque "This file will be
  played in the browser") ou no GitHub Pages. Se o navegador reclamar de SharedArrayBuffer, exporte com a
  opção de thread única (nas versões 4.3+ é o padrão) ou ative os cabeçalhos COOP/COEP no host.
- **Android** precisa do JDK e do Android SDK configurados em Editor → Configurações do Editor → Exportar → Android,
  e de uma chave de assinatura. A chave fica fora do repositório.
- Mantenha o projeto no Git com o `.gitignore` oficial do Godot (ignora `.godot/` e builds).
