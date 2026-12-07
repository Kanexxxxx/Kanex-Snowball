# Referência da Instalação Universal

O Kanex Snowball abandonou o comando inline longo em Python como porta de entrada principal. Hoje existem **quatro caminhos limpos e auditáveis**, para funcionar tanto no celular (sem pasta) quanto em qualquer computador — com Node.js **ou** Python, com **ou** sem Git.

---

## 1. Instaladores oficiais auditáveis (Windows, macOS e Linux)

Todos os pontos de entrada (`README.md`, `COMECE-AQUI.md`, `site/index.html` e `site/instalar.html`) usam os mesmos dois comandos oficiais, verificados pela suíte de testes:

- **Windows (PowerShell, sem administrador):**
  ```powershell
  $ErrorActionPreference='Stop'; $f=Join-Path $env:TEMP 'snowball-instalar.ps1'; Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.ps1' -OutFile $f; & $f
  ```
- **macOS / Linux (POSIX, sem `sudo`):**
  ```sh
  f="$(mktemp "${TMPDIR:-/tmp}/snowball-instalar.XXXXXX")" && curl -fsSL "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.sh" -o "$f" && sh "$f"; rm -f "$f"
  ```

Os scripts originais vivem em [`setup/instalar.ps1`](../setup/instalar.ps1) e [`setup/instalar.sh`](../setup/instalar.sh) e são espelhados em `site/` durante a geração do portal (`ferramentas/gerar_site_dados.py`).

### Garantias de segurança dos instaladores
- Mostram o destino e o runtime detectado (Node.js 18+ ou Python 3.9+) e **pedem confirmação explícita** antes de baixar ou gravar arquivos.
- Não exigem privilégios de administrador (instalam no perfil do usuário: `%LOCALAPPDATA%\KanexSnowball` no Windows ou `~/.local/bin/snowball` em macOS/Linux).
- Não sobrescrevem projetos existentes sem `--existente`.

---

## 2. CLI Universal `snowball`

| Runtime | Requisitos | Comando direto |
| :--- | :--- | :--- |
| **Node.js 18+** | Apenas Node (sem Python, sem Git, zero `npm install`) | `node cli/snowball.mjs <subcomando>` |
| **Python 3.9+ / uvx** | Python 3.9+ ou `uv` | `python -m snowball_cli.cli <subcomando>` ou `uvx --from git+https://github.com/Kanexxxxx/Kanex-Snowball snowball <subcomando>` |
| **Go nativo** | Nenhum runtime após compilação | Código em `cli/go/main.go` + CI de release em `.github/workflows/release-cli.yml` |

### Subcomandos disponíveis
- `snowball doctor` — diagnostica runtimes e ferramentas opcionais (Node, Python, Git, FFmpeg, Blender)
- `snowball search "<intenção>"` — busca semântica com sinônimos PT-BR e filtro de stopwords
- `snowball info <recurso>` — exibe ficha completa de uma skill, agente ou pacote
- `snowball list [skills|agents|packs|models]` — lista recursos do catálogo
- `snowball init "<ideia>" [--pasta DIR] [--existente]` — inicializa projeto novo ou integra pasta existente
- `snowball status` / `snowball verify` / `snowball resume` / `snowball contribute` / `snowball update`

---

## 3. Modo Chat / Celular (Zero instalação)

Para quem está no celular ou ainda não criou uma pasta no computador, basta usar o prompt padrão em [`COMECE-AQUI.md`](../COMECE-AQUI.md) ou enviar [`ATIVAR.md`](../ATIVAR.md) no chat. O assistente faz até 5 perguntas rápidas, recomenda o pacote ideal e só depois sugere criar a pasta.

---

## 4. Bootstrap Python legado (uso avançado / fallback offline)

O script [`setup/snowball.py`](../setup/snowball.py) e o gerenciador [`setup/biblioteca.py`](../setup/biblioteca.py) continuam mantidos e testados como camada interna de materialização com verificação de identidade Git e suporte a simulação/reversão:

```sh
python setup/snowball.py MeuProjeto --simular
python setup/biblioteca.py buscar "voz local"
python setup/biblioteca.py instalar . ia-local --simular
python setup/biblioteca.py reverter . RECIBO --simular
```

---

## 5. Dependências opcionais por domínio

- **FFmpeg / ffprobe:** somente para projetos de áudio e vídeo.
- **Blender 4.x / 5.x:** somente para projetos 3D (já inclui seu próprio Python).
- **GPU (VRAM):** somente para modelos de IA pesados executados localmente. Consulte o [Comparador de Modelos](../site/modelos.html).

Consulte também [`docs/ARQUITETURA-CLI.md`](ARQUITETURA-CLI.md) e [`docs/29-compatibilidade.md`](29-compatibilidade.md).
