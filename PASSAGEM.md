# Passagem do Kanex Snowball

## 9 de dezembro de 2026, tarde: portal e proposta de marca (branch `claude/portal-rastro`, PR #16 em rascunho)

- **PR #15 integrado** pelo fundador (merge `9099508`), com a CI da main verde. Ainda não existe release, e o Pages continua servindo `b4ea7b5`.
- **Abertura do portal.** `site/index.html` usa a animação da bola de neve: `site/media/bola-de-neve.{webm,mp4,webp}`. O `.gitignore` ignora `*.mp4`, por isso o MP4 entrou com `git add -f`. A `ponte` continua guardada.
- **Proposta Rastro.** Bola de neve no fim de um rastro dourado: `assets/brand/rastro{,-claro,-transparente}.svg`, exibida em `site/direcoes.html#proposta-rastro`. Banner 1280×640 em `assets/brand/banner-rastro.jpg`, regenerado com `python -I ferramentas/gerar_banner_rastro.py`. A Dobra e `logo-fundador-slot.svg` não mudaram.
- **Testes.** 75 passando, e o pacote da CLI Python confere. O teste do portal agora cobre as mídias novas e a Rastro.
- **Decisões do fundador:** merge do PR #16, criar a release `v2.1.0` (workflow `release-cli.yml` na main ou push da tag), reexecutar o Pages, escolher entre Dobra e Rastro e, se aprovar, enviar o banner em Settings → Social preview.
- **Próximo passo.** Depois da release, testar as duas linhas de instalação num PC limpo e conferir o portal publicado.

## 9 de dezembro de 2026: instalação de uma linha e nova abertura (branch `claude/instalacao-curta`, PR #15 integrado)

- **Instalação de uma linha.** `irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1 | iex` (Windows) e `curl -fsSL …/install.sh | sh` (Linux/WSL/Termux). O `instalar.ps1` é ASCII puro: o BOM e os acentos quebravam o `irm | iex` no PowerShell 5.1 e no 7. O workflow de release anexa `install.ps1` e `install.sh` e põe os dois no `SHA256SUMS.txt`. Testado com uma release simulada em PS 5.1 e 7.
- **Busca sem a API do GitHub.** As três CLIs (Go, Python e Node) fazem fallback quando a API responde 403 ou 429. Elas leem a revisão pelo Git por HTTP e extraem o `.tar.gz` da revisão uma vez em `cache/snapshots/<rev>`, com limites de tamanho e recusa de caminhos fora da raiz. Testes: `tests/test_fallback_limite_api.py` (Python e Node) e `go test` na CI.
- **Abertura do README.** Nova animação original em `modelos/projetos/bola_de_neve.py`, com saídas `assets/brand/bola-de-neve.{gif,mp4,jpg}`. A `ponte.gif` antiga continua guardada. Detalhes em `docs/35-prova-blender.md`.
- **Testes.** `python -m unittest discover -s tests` passa os 75 (o pytest não está instalado).
- **Para as linhas de instalação funcionarem, o fundador precisa:** fazer o merge do PR #15, criar a tag `v2.1.0` (o workflow de release publica tudo) e reexecutar o Pages.
- **Próximos passos.** Conferir a CI do commit `5f1c6e8` no PR #15. Depois da release, testar as duas linhas num PC limpo, revisar a qualidade do portal e decidir a logo.
- **Backup.** A pasta do projeto sincroniza com o Google Drive. Guarde tudo dentro dela e faça commits frequentes.

## Recuperação iniciada a partir da main de 7 de dezembro

A recuperação de 7 e 8 de dezembro de 2026 usa `codex/recuperacao-snowball`, baseada em `40d34ae`, com os PRs #1 a #13 integrados e três regras de proteção ativas. A primeira ativação do próprio Snowball usou a biblioteca fixada nessa revisão. A branch contém a proposta editorial e a animação da ponte, o início simplificado, a distribuição portátil, a seleção por intenção da IA anfitriã e a revisão das aprovações estritas.

- O histórico de Agente preserva o diretor de projetos, a biblioteca por objetivo e a curadoria. A revisão `f240648` devolve a frase de coragem e o lema ao primeiro contato. A sequência de `7ccb10e` e `cde674b` preserva a ativação universal e os adaptadores. As revisões de `c0574a6` a `40d34ae` preservam a CLI portátil, o catálogo, a validação por plataforma e o portal. A recuperação aplica os padrões locais de continuidade e pesquisa, com aprendizados privados mantidos nas fontes autorizadas.
- O portal em revisão foi empacotado e conferido no Chrome em 14 páginas, a 320, 390 e 1280 px. Busca, filtros, foco, cópia de comando e mídia foram exercitados. A publicação de referência continua em `b4ea7b5`. [Portal e publicação](docs/SITE-OFICIAL.md)
- A instalação passou em PowerShell 5.1 e 7 com executável Windows AMD64 sem runtimes, com Node isolado e com Python isolado. A distribuição integrada tem quatro pacotes com SHA-256 conferidos. Os testes no Linux AMD64 da base rodaram na CI e o shell MSYS foi usado para a prova POSIX local. [Instalação](docs/INSTALACAO-UNIFICADA.md)
- O [piloto de agenda](exemplos/agenda-oficinas/README.md) tratou uma necessidade fora do catálogo com ferramentas locais, sem custo e com relatório offline. Na comparação, a resposta com Snowball passou em 7 de 7 cenários e a convencional em 5 de 7. A primeira demorou mais e usou mais contexto nesta rodada. O jogo Arquivo da maré passou por vitória, derrota e reinício.
- A fila de vídeo registrou falha por item, validou a saída completa e preservou seu hash na retomada. A prévia narrada de oficinas foi montada e decodificada, com checagem de legendas e quadros. A prova Blender anterior ficou preservada e a animação 3D foi adiada pelo fundador.
- O [inventário de licenças](docs/LICENCIAMENTO-MULTIPLO.md) registra os avisos e procedências conferidos, incluindo arquivos auxiliares das 36 skills importadas. A curadoria local da agenda inspecionou o código da proposta e registrou seu SHA. A proposta ficou em revisão e o índice recuperou apenas o aprendizado oficial de continuidade. [Fluxo comunitário](docs/34-curadoria-comunitaria.md)
- A retomada no cliente Claude retornou limite semanal, e o Antigravity atingiu tempo e depois quota no teste portátil. Os cinco formatos passaram na conferência de arquivos e recibos. [Matriz de compatibilidade](docs/38-compatibilidade-multi-ia-real.md)
- A aprovação da identidade, o merge, o acionamento de Pages e a primeira release continuam no fluxo do fundador. Para retomar, verifique primeiro os checks da revisão candidata no PR. A publicação deve servir o SHA escolhido pelo fundador e será conferida pelo workflow.

Registro anterior da auditoria pós-PR #9: [docs/HISTORICO-PASSAGEM.md](docs/HISTORICO-PASSAGEM.md)
