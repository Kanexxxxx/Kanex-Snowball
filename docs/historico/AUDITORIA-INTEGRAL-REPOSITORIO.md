# Auditoria Integral do Repositório e Plano de Classificação

**Base de referência auditada:** `25baed3fe044633c2aabf9cbbb03d9d693aa0685` (829 arquivos versionados) → estado atual `origin/main` em `9c201e1` (após PR #10).

Esta auditoria classifica cada conjunto funcional e cada arquivo da raiz sem apagar licenças, evidências, políticas de segurança ou compatibilidade com instalações existentes.

---

## 1. Mapa de distribuição por diretório (revisão `25baed3`)

| Diretório / Conjunto | Arquivos | Classificação | Justificativa e ação |
| :--- | :---: | :--- | :--- |
| `skills/` | 444 | **Manter / Melhorar** | Catálogo real de 105 skills curadas (todas com `LICENSE`). Nota: 3 skills (`algorithmic-art`, `webapp-testing`, `frontend-design`) tinham `LICENSE` + `LICENSE.txt` idênticos por compatibilidade de upstream — preservados para não quebrar referências internas das skills. |
| `ferramentas/` | 53 | **Consolidar / Arquivar parcialmente** | 30 scripts de utilidade geral do ecossistema (**Manter**); 23 arquivos em `ferramentas/xinka/` são específicos do pacote `quadrinhos-dublados` (**Manter isolados** sob `ferramentas/xinka/` porque `setup/biblioteca.py` e `novo_projeto.py` referenciam explicitamente esse caminho). |
| `recursos/` | 49 | **Manter** | Contém os 40 especialistas (`recursos/agentes/`), `indice.json` e inventário. Links antigos em `README.md` apontavam erroneamente para `agentes/` (corrigido para `recursos/agentes/`). |
| `docs/` | 48 → 52 | **Consolidar via índice canônico** | Concentrava guias sobrepostos sem índice único. Agora centralizados em [`docs/README.md`](../README.md) com 1 fonte canônica por assunto e redirecionamento explícito nos legados (`02-instalacao-passo-a-passo.md`, `COMPATIBILIDADE-IAS.md`). |
| `pacotes/` | 46 | **Manter** | 44 manifestos `.txt` + `agentes.json` + `README.md`, consumidos pela CLI canônica Go/Node/Python e gerador do portal. |
| `site/` | 27 | **Melhorar / Limpar visualmente** | Portal estático multi-página. `site/instalar.ps1` e `site/instalar.sh` eram duplicatas de `setup/` (removidos no PR #11). Refinamento editorial e redução da barra superior tratados em PR dedicado de identidade/portal. |
| `<raiz>` | 25 | **Consolidar / Melhorar** | Ver tabela detalhada abaixo. |
| `modelos/` & `templates/` | 46 | **Manter** | Templates de projetos, scripts de prova Blender (`blender_prova_de_movimento.py`) e receitas executáveis. |
| `assets/brand/` | 17 | **Substituir (cards genéricos)** | Cards SVG de caixa com texto + gradiente reprovados pelo fundador; substituição por banner 3D cinematográfico real + ilustrações originais (Blender + FFmpeg) em PR dedicado de identidade visual. |
| `exemplos/` | 15 | **Manter** | Casos de primeira sessão (`tres-pessoas.md`) e exemplos portáteis. |
| `setup/` | 11 | **Melhorar / Consolidar** | `instalar.ps1` e `instalar.sh` endurecidos (POSIX sh, `%TEMP%`, hashes, sem dependência do Pages) no PR #11; `biblioteca.py` e `snowball.py` preservados por compatibilidade. |
| `.github/` | 10 | **Melhorar** | Workflows auditados (`validacao.yml`, `ci-seguranca.yml`, `pages-portal.yml`, `release-cli.yml`) com `concurrency:`, `smoke-test-publico`, `cache: false` e testes sem runtime em 3 SOs. |
| `tests/` | 10 → 14 | **Melhorar** | Separados em `unitarios`, `integracao`, `seguranca`, `compatibilidade_nativa` (`ferramentas/executar_suites.py`) + verificação automática de links quebrados (`tests/test_links_e_estrutura.py`). |
| `core/`, `knowledge/`, `security/`, `models/`, `schemas/` | 20 | **Manter / Melhorar** | Núcleo funcional: `diretor.py` + `assinatura.py` (SSH/GitHub), `orquestrador.py`, `avaliacao.py`, `scanner.py` e catálogos validados por schema. |
| `cli/` & `snowball_cli/` | 5 → 8 | **Consolidar** | `cli/go/` definido como implementação canônica sem runtimes; `cli/snowball.mjs` e `snowball_cli/` unificados no mesmo contrato e formato de recibos. |

---

## 2. Classificação individual dos 25 arquivos na raiz

| Arquivo na Raiz | Classificação | Papel e Ação |
| :--- | :--- | :--- |
| `README.md` | **Substituir / Redesenhar** | Reduzir de documento enciclopédico para apresentação humana enxuta (PR de identidade/README); corrigidos 3 links quebrados (`agentes/`, `LICENCAS-E-ATRIBUICOES.md`) imediatamente nesta branch. |
| `COMECE-AQUI.md` | **Manter / Melhorar** | Guia canônico de primeiros 5 minutos (chat/celular + CLI segura). |
| `AGENTE.md`, `AGENTS.md`, `ATIVAR.md`, `CLAUDE.md` | **Manter (compatibilidade multi-IA)** | Pontos de entrada lidos automaticamente por diferentes clientes de IA (portátil, Antigravity/Codex, protocolo chat, Claude Code). |
| `CONTRIBUTING.md` | **Manter (canônico)** | Guia oficial de contribuição reconhecido automaticamente pelo GitHub. |
| `CONTRIBUINDO.md` | **Consolidar (ponteiro)** | Mantido por compatibilidade de links PT-BR com aviso claro redirecionando para `CONTRIBUTING.md`. |
| `SECURITY.md`, `PRIVACY.md`, `GOVERNANCE.md`, `CODE_OF_CONDUCT.md`, `MAINTAINERS.md` | **Manter** | Políticas obrigatórias de governança e segurança do repositório. |
| `CHECKLIST-SEGURANCA.md`, `REVISAO-CONTRIBUICOES.md` | **Manter** | Checklists operacionais usados na triagem de PRs e quarentena. |
| `LICENSE`, `LICENCAS.md`, `ACKNOWLEDGMENTS.md` | **Manter** | Licenciamento MIT vigente e atribuições legais (intocáveis sem autorização). |
| `PROPOSTA-LICENCA.md` | **Manter (rascunho)** | Rascunho não vigente; permanece claramente rotulado até revisão jurídica e decisão do fundador. |
| `APOIE.md` | **Removido (12/12/2026)** | O projeto não aceita dinheiro; a contribuição é só conhecimento. |
| `IDENTIDADE.md` | **Melhorar** | Atualizar junto ao PR de identidade visual após decisão expressa do fundador sobre direção e logo. |
| `CHANGELOG.md`, `PASSAGEM.md` | **Manter** | Histórico de versões e continuidade entre sessões. |
| `pyproject.toml`, `.gitignore` | **Manter** | Empacotamento Python (`uvx`/`pipx`) e higiene do Git. |

---

## 3. Problemas concretos corrigidos nesta limpeza estrutural
1. **3 links quebrados em `README.md`:** `agentes/` → `recursos/agentes/` e `LICENCAS-E-ATRIBUICOES.md` (2×) → `LICENCAS.md`.
2. **Documentação fragmentada em 48 arquivos sem índice central:** resolvido com [`docs/README.md`](../README.md).
3. **Sobreposição entre `CONTRIBUINDO.md` e `CONTRIBUTING.md`, e `docs/historico/COMPATIBILIDADE-IAS.md` vs. `docs/tecnico/compatibilidade-multi-ia.md`:** alinhados com referência explícita à fonte canônica.
4. **Proteção permanente contra regressão:** novo teste automatizado [`tests/test_links_e_estrutura.py`](../../tests/test_links_e_estrutura.py) valida todos os links relativos em arquivos Markdown da raiz e de `docs/`.
