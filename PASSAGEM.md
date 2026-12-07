# Passagem do Kanex Snowball

**7 de dezembro de 2026.** A `main` incorpora os PRs #1–#8 (`b4ea7b5`). A reconstrução crítica do portal multi-página, CLI universal, cards SVG animados, README completo e endurecimento de governança está na branch `feat/cli-universal-readme-cards-animados`, pronta para revisão e decisão exclusiva de `@Kanexxxxx`.

| Área | Evidência verificada e retomada |
|---|---|
| **Instalação Universal & CLI** | Comando inline gigante em Python substituído por 5 caminhos: Chat/Celular sem pasta, instaladores auditáveis sem pipe (`instalar.ps1` e `instalar.sh`), CLI Node.js 18+ sem Python/Git (`cli/snowball.mjs`), pacote Python/`uvx` (`snowball_cli/`, `pyproject.toml`) e código Go + CI de release (`cli/go/`, `.github/workflows/release-cli.yml`). Testado com espaços, acentos e `--existente`. [Arquitetura CLI](docs/ARQUITETURA-CLI.md) · [Instalação](docs/INSTALACAO-UNIFICADA.md) |
| **Portal Multi-Página (Piloto 1)** | Reconstruído em **15 páginas dedicadas** (`site/*.html`) usando `frontend-design`, `rossark-motion-skill` e `webapp-testing`, alimentado por JSONs reais (`105` skills, `40` especialistas, `14` modelos, `44` pacotes, `45` ferramentas, `7` conhecimentos). Inclui `direcoes.html` com 3 direções visuais distintas para decisão do fundador. Verificado em navegador real (1440px e 390px, claro e escuro, 0 erros de console, 3 ajustes visuais corrigidos e revalidados). [Diário](docs/37-diario-reconstrucao-portal.md) |
| **README & Identidade Visual** | `README.md` reconstruído com hero desktop/mobile e 11 cards/pills SVG animados estilo glassmorphic (`assets/brand/`, `ferramentas/gerar_brand_svgs.py`), sumário navegável, requisitos obrigatórios vs opcionais, transparência legal e apoio livre sem paywall. |
| **Governança & Qualidade 8D** | `core/diretor.py` bloqueia aprovação humana simulada e exige `--comprovante-humano <json>` com hash `SHA-256` real do artefato (rejeitando nomes de agentes/bots). `core/avaliacao.py` aplica avaliação em 8 dimensões com 8 bloqueadores obrigatórios. |
| **Eficiência de Contexto** | `ferramentas/medir_contexto.py` mediu **81,41% de redução de bytes** (195 arquivos / 639.805 bytes vs. 4 arquivos / 118.918 bytes em 3,84 ms). |
| **Blender 3D** | Blender 5.2.2 LTS renderizou `prova.blend` + 3 quadros animados (`quadro-01/13/25.png`) via CLI headless, inspecionados visualmente. O servidor externo `blender-mcp` continua com incompatibilidade documentada em [35-prova-blender.md](docs/35-prova-blender.md). |
| **Testes & Segurança** | `python -m unittest discover -s tests -v`: **50/50 testes aprovados**. `security/scanner.py` retornou **0 críticos e 0 altos** em `knowledge`, `models`, `site`, `cli`, `core`, `setup`, `snowball_cli` e `docs`. |

## Organização da biblioteca

- [Pacotes](pacotes/README.md) selecionam skills e agentes. [biblioteca.py](setup/biblioteca.py) e [snowball.mjs](cli/snowball.mjs) materializam recursos; [novo_projeto.py](ferramentas/novo_projeto.py) aplica os adaptadores multi-IA.
- [Modelos de scripts](modelos/README.md) são receitas executáveis; [Modelos de IA](models/README.md) são fichas de hardware, execução e licença consumidas pelo comparador do portal.
- O [índice de conhecimento](knowledge/README.md) liga o catálogo às 5 camadas (A–E) e às evidências curadas.

Use `python -m unittest discover -s tests -v`, `python ferramentas/gerar_site_dados.py`, `python ferramentas/gerar_brand_svgs.py` e `python security/scanner.py site` para revalidar. Integração na `main` e publicação do GitHub Pages seguem a [governança oficial](GOVERNANCE.md) sob aprovação exclusiva do fundador.
