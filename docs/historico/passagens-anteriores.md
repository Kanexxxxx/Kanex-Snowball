# Histórico da passagem

Trechos antigos de `PASSAGEM.md`, guardados aqui para a nota principal caber em 40 linhas.

## 9 de dezembro de 2026, 21h: v2.1.1 publicada e portal no ar (`main` em `b609218`)

- **PR #16 mesclado** pelo fundador. A `main` tem o portal com a bola de neve, a proposta de marca Rastro, os instaladores sem a API do GitHub, as CLIs que retomam uma conexão parada e o guia de máquina nova.
- **Release `v2.1.1` publicada** e marcada como a mais recente, pelo workflow `release-cli.yml` na `main`. Os testes Go, os quatro builds e os testes nativos sem Node, Python ou Git passaram.
- **Linha de instalação conferida.** O `install.ps1` publicado é idêntico ao `setup/instalar.ps1` da `main`, e o `SHA256SUMS.txt` confere `install.ps1` e `install.sh`. Rodado com a API do GitHub apontada para um endereço morto, o instalador achou a `v2.1.1`, conferiu o SHA-256 e instalou o binário; `snowball version` mostra `2.1.1` e `snowball doctor` responde.
- **Portal republicado.** O Pages passou no teste pós-publicação (HTTP 200). A raiz serve a abertura `bola-de-neve`, e `direcoes.html` mostra a proposta Rastro.
- **Testes locais.** `python -m unittest discover -s tests` passa os 79, e `python -I setup/empacotar_cli_python.py --conferir` confere o pacote.
- **Decisão do fundador ainda aberta:** escolher entre Dobra (em uso) e Rastro e, se aprovar, enviar `assets/brand/banner-rastro.jpg` em Settings → Social preview. (Resolvida às 22h: Rastro.)

## 9 de dezembro de 2026, noite: release publicada e retomada em máquina nova (branch `claude/portal-rastro`, PR #16 aberto)

- **Release `v2.1.0` publicada** com autorização do fundador. O Pages serve `9099508`.
- **Falha achada no instalador publicado.** O `install.ps1` e o `install.sh` da `v2.1.0` dependem da API do GitHub para achar a release e conferir o script. Quando a API limita (403 ou 429), a instalação falha.
- **Correção no PR #16** (commit `caea738`). Os instaladores acham a release pelo redirecionamento de `releases/latest` e a revisão pelo Git. Com a API fora, baixam pelo raw com limite de tamanho e continuam exigindo o SHA-256 informado.
- **CLIs mais resistentes.** Go, Python e Node desistem de uma conexão parada em 25 s (`SNOWBALL_HTTP_IDLE_MS`) e tentam o codeload mais uma vez.
- **Teste pós-publicação do Pages** agora pede a raiz com barra (`e43783b`).
- **Máquina nova.** O guia [RETOMAR-EM-PC-NOVO.md](../tecnico/desenvolver-em-pc-novo.md) e as entradas da `v2.1.0` e da `v2.1.1` no `CHANGELOG.md`.
- **Decisões que ficaram com o fundador:** merge do PR #16, release `v2.1.1`, Pages, Dobra ou Rastro e o banner. As três primeiras foram feitas na mesma noite.

## 9 de dezembro de 2026, tarde: portal e proposta de marca (branch `claude/portal-rastro`, PR #16 em rascunho)

- **PR #15 integrado** pelo fundador (merge `9099508`), com a CI da main verde. Ainda não existe release, e o Pages continua servindo `b4ea7b5`.
- **Abertura do portal.** `site/index.html` usa a animação da bola de neve: `site/media/bola-de-neve.{webm,mp4,webp}`. O `.gitignore` ignora `*.mp4`, por isso o MP4 entrou com `git add -f`. A `ponte` continua guardada.
- **Proposta Rastro.** Bola de neve no fim de um rastro dourado: `assets/brand/rastro{,-claro,-transparente}.svg`, exibida em `site/direcoes.html#proposta-rastro`. Banner 1280×640 em `assets/brand/banner-rastro.jpg`, regenerado com `python -I ferramentas/gerar_banner_rastro.py`. A Dobra e `logo-fundador-slot.svg` não mudaram.
- **Testes.** 75 passando, e o pacote da CLI Python confere. O teste do portal agora cobre as mídias novas e a Rastro.
- **Decisões do fundador:** merge do PR #16, criar a release `v2.1.0` (workflow `release-cli.yml` na main ou push da tag), reexecutar o Pages, escolher entre Dobra e Rastro e, se aprovar, enviar o banner em Settings → Social preview.
- **Próximo passo.** Depois da release, testar as duas linhas de instalação num PC limpo e conferir o portal publicado.

## 9 de dezembro de 2026: instalação de uma linha e nova abertura (branch `claude/instalacao-curta`, PR #15 integrado)

- **Instalação de uma linha.** `irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1 | iex` (Windows) e a linha com `curl` que baixa o `install.sh` (Linux/WSL/Termux; o comando completo está no README). O `instalar.ps1` é ASCII puro: o BOM e os acentos quebravam o `irm | iex` no PowerShell 5.1 e no 7. O workflow de release anexa `install.ps1` e `install.sh` e põe os dois no `SHA256SUMS.txt`. Testado com uma release simulada em PS 5.1 e 7.
- **Busca sem a API do GitHub.** As três CLIs (Go, Python e Node) fazem fallback quando a API responde 403 ou 429. Elas leem a revisão pelo Git por HTTP e extraem o `.tar.gz` da revisão uma vez em `cache/snapshots/<rev>`, com limites de tamanho e recusa de caminhos fora da raiz. Testes: `tests/test_fallback_limite_api.py` (Python e Node) e `go test` na CI.
- **Abertura do README.** Nova animação original em `modelos/projetos/bola_de_neve.py`, com saídas `assets/brand/bola-de-neve.{gif,mp4,jpg}`. A `ponte.gif` antiga continua guardada. Detalhes em `docs/guias/blender.md`.
- **Testes.** `python -m unittest discover -s tests` passa os 75 (o pytest não está instalado).
- **Para as linhas de instalação funcionarem, o fundador precisa:** fazer o merge do PR #15, criar a tag `v2.1.0` (o workflow de release publica tudo) e reexecutar o Pages.
- **Próximos passos.** Conferir a CI do commit `5f1c6e8` no PR #15. Depois da release, testar as duas linhas num PC limpo, revisar a qualidade do portal e decidir a logo.
- **Backup.** A pasta do projeto sincroniza com o Google Drive. Guarde tudo dentro dela e faça commits frequentes.

## Recuperação iniciada a partir da main de 7 de dezembro

A recuperação de 7 e 8 de dezembro de 2026 usa `codex/recuperacao-snowball`, baseada em `40d34ae`, com os PRs #1 a #13 integrados e três regras de proteção ativas. A primeira ativação do próprio Snowball usou a biblioteca fixada nessa revisão. A branch contém a proposta editorial e a animação da ponte, o início simplificado, a distribuição portátil, a seleção por intenção da IA anfitriã e a revisão das aprovações estritas.

- O histórico de Agente preserva o diretor de projetos, a biblioteca por objetivo e a curadoria. A revisão `f240648` devolve a frase de coragem e o lema ao primeiro contato. A sequência de `7ccb10e` e `cde674b` preserva a ativação universal e os adaptadores. As revisões de `c0574a6` a `40d34ae` preservam a CLI portátil, o catálogo, a validação por plataforma e o portal. A recuperação aplica os padrões locais de continuidade e pesquisa, com aprendizados privados mantidos nas fontes autorizadas.
- O portal em revisão foi empacotado e conferido no Chrome em 14 páginas, a 320, 390 e 1280 px. Busca, filtros, foco, cópia de comando e mídia foram exercitados. A publicação de referência continua em `b4ea7b5`. [Portal e publicação](../tecnico/site.md)
- A instalação passou em PowerShell 5.1 e 7 com executável Windows AMD64 sem runtimes, com Node isolado e com Python isolado. A distribuição integrada tem quatro pacotes com SHA-256 conferidos. Os testes no Linux AMD64 da base rodaram na CI e o shell MSYS foi usado para a prova POSIX local. [Instalação](../comecar/instalacao.md)
- O [piloto de agenda](../../exemplos/agenda-oficinas/README.md) tratou uma necessidade fora do catálogo com ferramentas locais, sem custo e com relatório offline. Na comparação, a resposta com Snowball passou em 7 de 7 cenários e a convencional em 5 de 7. A primeira demorou mais e usou mais contexto nesta rodada. O jogo Arquivo da maré passou por vitória, derrota e reinício.
- A fila de vídeo registrou falha por item, validou a saída completa e preservou seu hash na retomada. A prévia narrada de oficinas foi montada e decodificada, com checagem de legendas e quadros. A prova Blender anterior ficou preservada e a animação 3D foi adiada pelo fundador.
- O [inventário de licenças](../legal/licenciamento-multiplo.md) registra os avisos e procedências conferidos, incluindo arquivos auxiliares das 36 skills importadas. A curadoria local da agenda inspecionou o código da proposta e registrou seu SHA. A proposta ficou em revisão e o índice recuperou apenas o aprendizado oficial de continuidade. [Fluxo comunitário](../comunidade/curadoria.md)
- A retomada no cliente Claude retornou limite semanal, e o Antigravity atingiu tempo e depois quota no teste portátil. Os cinco formatos passaram na conferência de arquivos e recibos. [Matriz de compatibilidade](../tecnico/compatibilidade-multi-ia.md)
- A aprovação da identidade, o merge, o acionamento de Pages e a primeira release continuam no fluxo do fundador. Para retomar, verifique primeiro os checks da revisão candidata no PR. A publicação deve servir o SHA escolhido pelo fundador e será conferida pelo workflow.

## Registro histórico da auditoria posterior ao PR #9

**7 de dezembro de 2026.** A `main` incorpora até o PR #9 (`25baed3`). As correções obrigatórias da auditoria independente pós-PR #9 estão na branch `fix/auditoria-pos-pr9`, vinculadas ao commit exato deste PR e pendentes de revisão/merge exclusivo de `@Kanexxxxx`.

| Item da Auditoria | Implementação Verificada & Limites Honestos |
|---|---|
| **1. CLI Universal Canônica (Go + Node + Python)** | Paridade completa entre `cli/go/` (canônica independente de runtimes), `cli/snowball.mjs` e `snowball_cli/`: `init`, `install` (skills multi-arquivo com `LICENSE`/`references`/`scripts`, especialistas adaptados e pacotes completos), `remove`, `revert`, `update`, `verify` (SHA-256 de cada arquivo de recibo), `search`, `info`, `list`, `cache`, `status`, `resume`, `doctor`. Interoperabilidade Node↔Python verificada com `rossark-motion-skill` (18 arquivos) e pacote `motion` (53+ arquivos). [ARQUITETURA-CLI.md](../tecnico/arquitetura-cli.md) |
| **2. Releases & Testes sem Runtimes** | `.github/workflows/release-cli.yml` corrigido: `go vet` + `go test` (Ubuntu/Windows), build + empacotamento `.zip`/`.tar.gz` + `.sha256` em 6 alvos, job `test-runtime-free` rodando os binários reais em Linux/Windows/macOS com `PATH` isolado **sem Node, Python ou Git**, e `publish-release` com `SHA256SUMS.txt` estritamente bloqueado a tag oficial `v*.*.*` ou `workflow_dispatch` de `@Kanexxxxx`. Nenhuma release oficial criada sem autorização. |
| **3. Segurança dos Instaladores** | `setup/instalar.ps1` e `setup/instalar.sh` (espelhados em `site/`) validam versão mínima de runtime (`Node >= 18`, `Python >= 3.9`), preferem Release oficial + `SHA256SUMS.txt`, aplicam limite de tamanho, staging atômico com limpeza em `finally`/`trap`, verificação Git blob SHA-1 + SHA-256, bloqueio de symlinks/path traversal e recusa de sobrescrever arquivo sem marcador `KANEX-SNOWBALL-MANAGED`. Testados contra servidor HTTP local com adulteração, hash errado e proteção de sobrescrita. |
| **4. Aprovação Humana Verdadeira** | `core/assinatura.py` + `core/diretor.py`: verificação criptográfica real via OpenSSH `ssh-keygen -Y verify` (com verificação de separação de permissões do `allowed_signers`) e confirmação externa via GitHub PR Review (`OWNER`/`MEMBER`/`COLLABORATOR`). Campo falso `"assinatura_externa"` em JSON local é ignorado e classificado honestamente como `aprovacao_declarada_nao_autenticada` (bloqueado em `--exigir-autenticacao`). |
| **5. Autonomia Operacional** | `core/orquestrador.py` liga planejamento, materialização real de recursos, execução concreta, diagnóstico e recuperação limitada de falhas (testado com injeção real de `SyntaxError` JS detectado por `node --check` e recuperado na tentativa 2), validação independente (recibos SHA-256 + `security/scanner.py`) e parada honesta antes de `aprovacao-humana`. |
| **6. Compatibilidade Multi-IA Real** | [38-compatibilidade-multi-ia-real.md](../tecnico/compatibilidade-multi-ia.md) + `ferramentas/testar_compatibilidade_ia.py`: Antigravity comprovado em sessão viva (descoberta, aplicação de `briefing-de-site` + `arquiteto-de-site`, `snowball verify` e continuidade em `PASSAGEM.md`); Claude Code `2.1.334` acionado de verdade e honestamente reportado como bloqueado pela cota semanal da conta; Codex e Gemini reportados como não instalados no host Windows (não marcados como verificados nativamente). |
| **7. Qualidade Visual & Logo** | Preservadas as 3 direções em `site/direcoes.html`, adicionado manifesto algorítmico (`docs/essencia/filosofia-da-bola-de-neve.md` via `algorithmic-art`), demonstrador generativo *Crystallization Accretion* ao vivo, banners originais atualizados em `assets/brand/` e slot `assets/brand/logo-fundador-slot.svg` pronto para substituição 1-por-1 pela logo oficial. Experiência visual marcada explicitamente como **aguardando avaliação expressa do fundador**. |
| **8. Testes Independentes Separados** | `ferramentas/executar_suites.py` separa `unitarios` (24), `integracao` (9), `seguranca` (18), `compatibilidade_nativa` (1) e [39-checklist-aceitacao-humana.md](39-checklist-aceitacao-humana.md) (não automatizável). Scanner de segurança: 0 críticos / 0 altos em todas as 8 pastas. |
