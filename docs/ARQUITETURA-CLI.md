# Arquitetura do CLI Universal `snowball` e Matriz de Instalação

## Por que abandonamos o comando gigante de Python como entrada principal
Copiar uma linha longa com `python -I -c "import hashlib..."` transfere complexidade técnica para o usuário e falha para quem não tem Python 3.9+ ou prefere iniciar no celular/chat.

## Comparação técnica de tecnologias para o CLI (§12)

| Tecnologia | Dependências no PC | Tamanho típico | Portabilidade | Papel no Kanex Snowball | Estado real de teste |
|---|---|---|---|---|---|
| **Go (`cli/go/`)** | **Zero** (binário estático único) | ~5–8 MB | Windows/Linux/macOS (x64 e ARM64) | Executável nativo independente (CI cross-compile em 6 alvos com SHA-256) | Workflow pronto em `.github/workflows/release-cli.yml` (Go não instalado na máquina local Windows) |
| **Rust** | Zero | ~3–6 MB | Windows/Linux/macOS | Alternativa futura; descartada agora por tempo de compilação e curva maior para contribuidores | Avaliado documentalmente |
| **Node.js ESM (`cli/snowball.mjs`)** | Node 18+ (zero `npm install`) | ~12 KB | Windows/Linux/macOS/WSL/Termux | **CLI universal imediato sem Python e sem Git**, funcionando hoje | **Testado localmente** em Node v24.20.0 |
| **Python (`snowball_cli/`, `pyproject.toml`)** | Python 3.9+ (`uvx`/`pipx`/`pip`) | Leve | Windows/Linux/macOS | Paridade completa com scripts internos (`piloto_gate.py`, `ambiente.py`, `scanner.py`) | **Testado localmente e na CI** (Python 3.9–3.14) |
| **Protocolo Chat (`ATIVAR.md`)** | **Zero** (só navegador/app) | Texto | Celular, tablet, qualquer SO | Início sem pasta e sem terminal | Testado em fluxo documental |

## Matriz real de suporte por ambiente (§14)

| Ambiente | Entrada recomendada | Precisa Git? | Precisa Python? | Precisa Admin/sudo? |
|---|---|---|---|---|
| **Celular / Chat sem terminal** | Protocolo `ATIVAR SNOWBALL` em linguagem natural | Não | Não | Não |
| **Windows (x64 / ARM64)** | `irm https://kanexxxxx.github.io/Kanex-Snowball/instalar.ps1 -OutFile instalar-snowball.ps1; powershell -ExecutionPolicy Bypass -File .\instalar-snowball.ps1` | Não | Não (usa Node se houver; ou Python) | Não (`%LOCALAPPDATA%`) |
| **macOS / Linux / WSL / Termux** | `curl -fsSLO https://kanexxxxx.github.io/Kanex-Snowball/instalar.sh && sh ./instalar.sh` | Não | Não (usa Node se houver; ou Python) | Não (`~/.local/bin`) |
| **Com `uv` instalado** | `uvx --from git+https://github.com/Kanexxxxx/Kanex-Snowball snowball` | Sim (`uv`) | Gerenciado pelo `uv` | Não |
| **Pasta existente** | `snowball init . --existente` (preserva arquivos existentes) | Não | Não | Não |
| **Nuvem / Container** | `instalar.sh` ou `node cli/snowball.mjs` | Não | Não | Não |
