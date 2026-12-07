# Histórico de versões — Kanex Snowball

## Reconstrução do Núcleo Universal, Governança Snowball e Portal Oficial (2026-12-07)

- **Núcleo verificável (`core/`):** máquina de estados de 13 etapas (`core/diretor.py`) com dependências por código, separação entre preferências declaradas e hipóteses inferidas, controle de orçamento, retomada e bloqueio de aprovação humana falsa; isolamento arquitetural das 5 camadas de conhecimento A–E (`core/memoria.py`).
- **Adaptadores multi-IA (`adapters/`):** materialização canônica para Claude Code (`.claude/`), Google Antigravity (`.agents/` + `GEMINI.md`), OpenAI Codex (`.agents/` + `AGENTS.md`), Gemini CLI e modo portátil, sem duplicar fontes no repositório e distinguindo presença de arquivos de validação nativa real.
- **QA Audiovisual em 3 camadas (`ferramentas/piloto_gate.py`):** validação binária real de imagens (PNG/JPEG/WebP/BMP) e áudio (WAV/MP3/FLAC/OGG/M4A), rejeição de arquivos de texto renomeados, vínculo criptográfico SHA-256 (`hashes_revisados`) e separação explícita entre validação técnica, revisão especializada e aprovação humana.
- **Diagnóstico avançado de hardware (`ferramentas/ambiente.py`):** RAM total/livre, VRAM total/livre, detecção de backends (CUDA/ROCm/DirectML/Metal), distinção local vs nuvem/remoto e recomendação honesta de estratégia por orçamento e uso simultâneo com jogos/trabalho.
- **Busca híbrida e conciliação de inventário:** sinônimos PT-BR/EN e pesos em `setup/biblioteca.py` e `ferramentas/recursos.py`; `ferramentas/conciliar_inventario.py` conciliando 105 skills (68 autorais + 37 de origem externa), 40 agentes especialistas (+7 novos), 43 pacotes e níveis de maturidade N0–N4.
- **Catálogo técnico de modelos de IA (`models/catalogo.json`):** 14 fichas técnicas diferenciando licença de código, licença dos pesos, uso comercial, requisitos de RAM/VRAM, limitações e data de verificação.
- **Sistema funcional de governança Snowball (`security/`, `schemas/`, `knowledge/`, `ferramentas/contribuir.py`, `ferramentas/avaliar_contribuicao.py`):** quarentena lógica (15 estados), scanner estático anti-segredos/PII/prompt-injection/licenças/arquivos críticos, revogação rastreável, backup/restauração verificável com SHA-256, Geração 1 sanitizada do conhecimento coletivo, documentos `CODE_OF_CONDUCT.md`, `PRIVACY.md`, `MAINTAINERS.md`, `ACKNOWLEDGMENTS.md` e CI seguro em `.github/workflows/`.
- **Portal oficial estático (`site/`):** interface responsiva e acessível para GitHub Pages com descoberta pesquisável gerada dos manifestos reais (`ferramentas/gerar_site_dados.py`), abas de instalação copiáveis, métricas honestas via GitHub API, segurança/licenças e apoio voluntário.
- **Testes reais:** suíte cobrindo testes negativos de QA, núcleo/memória, adaptadores multi-IA, busca híbrida, 14+ testes obrigatórios de governança/segurança Snowball e os 12 perfis de aceitação.

## Reconstrução Kanex Snowball

- Identidade e URLs do repositório atualizadas. `ATIVAR AGENTE`, `AGENTE.md` e a configuração de cache existente continuam disponíveis.
- Ativação por ambiente, relatório de disponibilidade e diário local com evidências vinculadas à revisão.
- Pilotos com decodificação efetiva, conferência de legendas e hashes dos arquivos avaliados.
- Busca unificada, prova local de voz e transcrição, regras de curadoria voluntária e documentação da cobertura dos testes.

## Biblioteca consultada pelo agente

- Ativação obrigatória antes da entrevista e da análise da referência em pedidos iniciados pelo protocolo.
- Piloto editorial com evidências pré-render, teste de voz, relatório visual e verificação de entrega. Acrescentada uma retrospectiva dos dois pilotos que motivaram os testes.
- Entrada portátil em AGENTE.md, com início no navegador ou em uma IA com terminal.
- Busca pública por revisão do GitHub e instalação por pacote ou por recurso. Recibos registram instalações e permitem desfazer arquivos intactos.
- Vistoria local por manifesto, com agrupamento por nome e hash de conteúdo.
- Perfis locais de usuário, projeto, direção criativa e orçamento.
- Novos pacotes de direção, pós-produção, plugins, interface, Vue, testes, documentação, jogos e comércio.

## Biblioteca por projeto

- Pacotes para conteúdo, plataformas, IA local e em nuvem, QA, sites, APIs, jogos e automações.
- Instalação seletiva no Windows, modelos de legenda, execução local e checkout de teste.

## Versão inicial

- Agentes de produção, scripts audiovisuais, exemplos de jogos e catálogos de skills.
