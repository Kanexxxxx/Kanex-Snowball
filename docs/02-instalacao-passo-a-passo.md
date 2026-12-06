# Instalação e diagnóstico

No Windows abra o PowerShell dentro da pasta extraída e siga [o primeiro dia](../COMECE-AQUI.md). Se faltar winget, instale o **Instalador de Aplicativo** da Microsoft Store. Consulte `winget show --id Anthropic.ClaudeCode` antes da instalação. Reabra o terminal e execute `claude --version`, `python --version`, `ffmpeg -version` e `ffprobe -version`.

**macOS e Linux.** Instale Claude Code pelo guia oficial do seu sistema. Instale Python 3.9+ e FFmpeg pelo gerenciador da sua distribuição, mediante autorização. Na pasta do kit, execute `python3 ferramentas/ambiente.py`, depois `claude`. Para criar o canal use `python3 ferramentas/novo_projeto.py ../MeuCanal --pacote essencial`. Entre no diretório criado com `cd ../MeuCanal` e execute `claude`. No Windows, use `python`.

**Diagnóstico.** A detecção local informa sistema, arquitetura, RAM, CPUs lógicas, GPU quando disponível, espaço livre e executáveis. Se a GPU vier indeterminada, use o caminho CPU e ofereça um teste curto antes de baixar modelos. Registre apenas os dados relevantes ao render. [Instalação oficial](https://code.claude.com/docs/en/quickstart)

Para a bancada avançada de quadrinhos, use um ambiente virtual dentro do projeto e instale Pillow, NumPy e OpenCV somente quando o script escolhido precisar deles. Blender usa seu Python interno. A rota de montagem básica usa apenas a biblioteca padrão Python e os executáveis FFmpeg e ffprobe.
