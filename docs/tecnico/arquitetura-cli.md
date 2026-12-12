# Arquitetura da CLI Universal `snowball` v2.1 (Paridade Go, Node.js e Python)

## Decisão canônica
O **binário nativo em Go (`cli/go/`)** é a implementação canônica independente de runtimes externos (zero Python, zero Node.js, zero Git). As implementações **Node.js 18+ (`cli/snowball.mjs`)** e **Python 3.9+ (`snowball_cli/`)** implementam o **mesmo contrato de comandos, formato de recibos SHA-256, adaptadores multi-IA e regras de integridade**, garantindo interoperabilidade real entre elas.

## Contrato unificado de comandos (100% presente em Go, Node.js e Python)

| Comando | O que executa de verdade |
| :--- | :--- |
| `init [pasta] [--pack P] [--ambiente A] [--existente] [--fonte-local D] [--simular]` | Materializa documentos base, **todos os arquivos** das skills do pacote (incluindo `LICENSE`, `references/`, `scripts/`), especialistas adaptados (`claude`/`codex .toml`/`antigravity`/`gemini`/`portatil`), `projeto.json`, `ativacao.json` e recibo SHA-256 atômico. |
| `install <skill\|agent\|pack> <nome> [--projeto D] [--simular]` | Materializa skill multi-arquivo completa (exigindo `SKILL.md` e `LICENSE`), especialista adaptado ou pacote completo com verificação Git blob SHA-1, limite de 2,5 MB/arquivo, bloqueio de symlinks/path traversal e recibo SHA-256. |
| `remove <skill\|agent> <nome> [--projeto D] [--forcar] [--simular]` | Remove recurso conferindo SHA-256 contra o recibo; preserva recursos modificados localmente (código de saída 2) a menos que `--forcar` seja passado. |
| `revert <recibo_32hex> [--projeto D] [--simular]` | Reverte atomicamente os recursos intactos de um recibo preservando arquivos alterados pelo usuário. |
| `update [--projeto D] [--aplicar] [--simular]` | Atualiza índice em cache e compara cada recurso instalado com a origem; com `--aplicar`, atualiza recursos intactos e preserva modificações locais. |
| `verify [pasta]` | Re-calcula o SHA-256 de **cada arquivo** listado em `.agente-local/instalacoes/*.json` e bloqueia links simbólicos ou caminhos fora dos diretórios permitidos. |
| `search` / `info` / `list` / `status` / `resume` / `doctor` / `cache <status\|clear>` / `contribute` / `version` | Busca semântica PT-BR (stopwords + sinônimos), inspeção, diagnóstico e cache verificado por blob SHA-1 (`--offline` suportado). |

## Pipeline de Releases (`.github/workflows/release-cli.yml`)
1. `test-go`: `go vet ./...` e `go test -v ./...` em Ubuntu e Windows.
2. `build-and-package`: compilação estática (`CGO_ENABLED=0`) + empacotamento `.zip`/`.tar.gz` + `.sha256` para Windows e Linux em amd64 e arm64.
3. `test-runtime-free`: executa o binário real em Linux e Windows amd64 com **`PATH` isolado sem `node`, `python`, `python3` nem `git`**.
O teste de compatibilidade futura do macOS continua disponível por execução manual.

4. `publish-release`: publica a Release oficial + `SHA256SUMS.txt` **somente** para o fundador, por tag oficial (`v*.*.*`) ou execução manual na main. A tag aponta para a revisão compilada.

## Segurança dos instaladores (`setup/instalar.ps1` e `setup/instalar.sh`)
- Preferem o binário nativo da Release oficial validado contra `SHA256SUMS.txt` quando publicado.
- No modo script, validam versão mínima de runtime (`Node.js >= 18` ou `Python >= 3.9`), baixam em staging temporário com limpeza em `finally`/`trap`, limitam tamanho máximo, verificam **Git blob SHA-1 + SHA-256** (e `--sha256` opcional), rejeitam symlinks/path traversal e recusam sobrescrever um `snowball` que não contenha o marcador `KANEX-SNOWBALL-MANAGED` sem `--forcar`.
- Declaram explicitamente que HTTPS + SHA Git não equivalem a assinatura PGP/SSH offline.
