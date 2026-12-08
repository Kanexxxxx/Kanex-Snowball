# Auditoria Forense de CI/CD, GitHub Actions e Falha HTTP 404 na Instalação

**Auditoria original:** 7 de dezembro de 2026, na revisão `25baed3fe044633c2aabf9cbbb03d9d693aa0685`.

---

## Revisão integrada em 7 de dezembro

Em `40d34ae`, a [validação](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47919168121), o [CodeQL](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47919165013), a [inspeção de segurança](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47919167946) e a [compilação nativa](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47919168245) terminaram com sucesso. O job de publicação foi pulado. A última [publicação do portal](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47888679584) serve a revisão anterior `b4ea7b5`. A reexecução pública do workflow corrigido depende da autorização do fundador.

## Revalidação em 8 de dezembro

- A API do GitHub retornou zero releases. A execução nativa de `40d34ae` compilou os quatro pacotes para Windows e Linux. Os testes do executável sem Node, Python e Git passaram no Windows AMD64 e no Linux AMD64. ARM64 teve compilação e empacotamento, com teste de execução pendente.
- O deployment Pages `8356773117` respondeu como bem-sucedido. O catálogo HTTP 200 retornou `b4ea7b540a3864ca78cd60465a5e08fcc4bd0b2f`. O portal, portanto, ainda expõe a revisão histórica. A raiz e o catálogo deram 200. A página `instalar.html`, os dois caminhos históricos dos instaladores e `media/hero-snowball.mp4` deram 404. [Portal publicado](https://kanexxxxx.github.io/Kanex-Snowball/)
- A consulta restrita ao assunto Kanex Snowball confirmou dez avisos de falha na conta consultada. A API confirmou zero jobs nas duas falhas de inicialização. Na segunda tentativa da publicação `47885847357`, a API listou dois artefatos chamados `github-pages` e a anotação do deploy registrou a duplicação. A correção passou a exportar o nome com o ID da execução e o número da tentativa para o job de deploy. O teste pós-deploy compara a revisão do catálogo servido com o SHA da execução. A validação pública desse workflow depende de um deploy autorizado.
- A falha de mídia em `eb6c5db` pertence a um commit anterior à conciliação e não se repetiu na validação de `40d34ae`. O novo job de build do portal decodifica os arquivos MP4 e WebM antes do envio de artefato.

## 1. Causa raiz da falha real de instalação no PowerShell 5.1 (`C:\WINDOWS\system32`)

O fundador executou o comando então publicado no `README.md`:
`irm https://kanexxxxx.github.io/Kanex-Snowball/instalar.ps1 -OutFile instalar-snowball.ps1; powershell -ExecutionPolicy Bypass -File .\instalar-snowball.ps1`

**Quatro defeitos simultâneos confirmados por evidência:**
1. **Defasagem de deploy do GitHub Pages (HTTP 404 real):** a implantação pública ativa (`deployment 8356773117`) ainda servia o commit `b4ea7b540a38` (PR #8, de `18:16:45Z`), antes de `instalar.ps1` e `instalar.sh` existirem. Resultado comprovado sem autenticação:
   - `https://kanexxxxx.github.io/Kanex-Snowball/instalar.ps1` → **HTTP 404**
   - `https://kanexxxxx.github.io/Kanex-Snowball/instalar.sh` → **HTTP 404**
   - `https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.ps1` → **HTTP 200**
2. **Escrita na pasta atual (`C:\WINDOWS\system32`):** `-OutFile instalar-snowball.ps1` tentava gravar dentro do diretório atual do terminal (`System32`), falhando sem privilégios de administrador.
3. **Execução após falha de download:** no PowerShell 5.1, `;` executa o comando seguinte mesmo após falha HTTP 404 do `irm` quando `$ErrorActionPreference` não está em `Stop`.
4. **Bashismo no instalador Unix:** `setup/instalar.sh` declarava `#!/usr/bin/env bash` e `set -euo pipefail`, mas era invocado com `sh ./instalar.sh` (quebrando em ambientes POSIX `/bin/sh` como Ubuntu `dash`).

**Correções aplicadas nesta branch:**
- Remoção total da dependência do GitHub Pages para distribuição do CLI (`site/instalar.ps1` e `site/instalar.sh` removidos; fonte oficial passa a ser o repositório GitHub / GitHub Releases).
- Novo comando Windows usa `$ErrorActionPreference='Stop'`, grava exclusivamente em `$env:TEMP`, não força `-ExecutionPolicy Bypass` automaticamente e para imediatamente em caso de HTTP 404 ou falha de rede.
- `setup/instalar.sh` reescrito em **POSIX `sh` puro** (`#!/bin/sh`, `set -eu`, validado com `sh -n` na CI) usando `mktemp` em `${TMPDIR:-/tmp}` e `&&` para nunca executar após falha de download.
- `setup/instalar.ps1` e `setup/instalar.sh` validam versões mínimas (`Node >= 18`, `Python >= 3.9`), limites de tamanho, Git blob SHA-1 + SHA-256, symlinks, path traversal e marcador `KANEX-SNOWBALL-MANAGED`.

---

## 2. Investigação forense das execuções do GitHub Actions

| Execução | Evento / SHA | Conclusão | Causa real verificada pela API do GitHub | Ação adotada |
| :--- | :--- | :---: | :--- | :--- |
| **CodeQL** (`47899844083`) | `dynamic` / `25baed3` (`19:16:20Z–19:20:19Z`) | `startup_failure` (0 jobs, 0 check-runs) | Causa não confirmada. Houve correlação temporal na janela `19:16–19:20Z` (no mesmo minuto os jobs `Dependency Graph` ficaram presos em `queued` por >30 min). Na execução seguinte (`47902918006` no PR #10), o mesmo CodeQL rodou e **passou 4/4**. | Nenhuma proteção desativada; CodeQL confirmado operacional. |
| **Validar Kanex Snowball** (`47900055274`) | `push main` / `25baed3` (`19:19:42Z`) | `startup_failure` (0 jobs, 0 check-runs) | Causa não confirmada. Falha anterior ao primeiro job em `19:19Z`: `validacao.yml` não havia sido alterado pelo PR #9 (era idêntico ao run aprovado `47898090190`). | Adicionado `concurrency:` com cancelamento de PRs obsoletos e validação `sh -n setup/instalar.sh`. |
| **Publicar Portal** (`47885847357`) | `workflow_dispatch` / `c0574a6` (`18:02:11Z`) | `failure` | Confirmado via annotation da API: `Multiple artifacts named "github-pages" were unexpectedly found for this workflow run. Artifact count is 2.` | Nome do artefato endurecido para `github-pages-${GITHUB_RUN_ID}-${GITHUB_RUN_ATTEMPT}` + novo job **`smoke-test-publico`** após deploy exigindo HTTP 200 sem autenticação. |
| **Validar** (`47876628451`, `47876878547`) | `pull_request` / `33e59b0`, `ddc7853` | `failure` | Falha histórica de Python 3.9 em `ubuntu-latest` (26.04) e resolução de caminhos no Diretor — já corrigida em `47877975793` fixando `ubuntu-24.04`. | Confirmado sem regressão; `ubuntu-24.04` mantido em todos os workflows. |
| **Release CLI** (`47904145313`) | `pull_request` / PR #10 | `success` | Passou em 11/11 jobs (inclusive binários sem Node/Python/Git em Linux/Windows/macOS), mas emitia 8 warnings de cache `go.sum` ausente. | Adicionado `cache: false` em `setup-go` e `concurrency:`. |

---

## 3. Verificações executadas simulando usuário comum em `C:\WINDOWS\system32`

- **Teste 1 (404 simulado a partir de `C:\WINDOWS\system32`):** com `$ErrorActionPreference='Stop'`, a tentativa contra URL inexistente aborta imediatamente no download, grava `0` arquivos em `System32` e `0` arquivos em `%TEMP%`, e **nunca** tenta executar script inexistente.
- **Teste 2 (200 verificado a partir de `C:\WINDOWS\system32`):** grava apenas em `%TEMP%`, valida tamanho + Git blob SHA-1 + SHA-256, instala em diretório do perfil do usuário sem administrador e limpa os arquivos temporários.
