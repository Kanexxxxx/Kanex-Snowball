# Diário de Reconstrução Crítica — Portal, CLI Universal e README (Piloto 1)

**Data:** 2026-12-07 · **Branch:** `feat/cli-universal-readme-cards-animados`

Este documento registra, com rastreabilidade concreta (§3 e §24–§25), como o **próprio Kanex Snowball foi usado para reconstruir o Kanex Snowball** após a reprovação visual e de experiência do PR #8 pelo fundador.

---

## 1. Skills do próprio Snowball carregadas e influência concreta

| Skill lida no catálogo | O que ela mudou concretamente no resultado |
| :--- | :--- |
| `skills/frontend-design/SKILL.md` | Quebrou a página única estática e genérica do PR #8 em um **portal multi-página de 15 páginas dedicadas** com identidade autoral (**Aurora Glacial**), tipografia deliberada (`Space Grotesk` + `Inter` + `JetBrains Mono`), 5 arquétipos coloridos para especialistas, gaveta lateral de detalhes em `skills.html`, comparador de hardware em `modelos.html` e **3 direções visuais genuinamente distintas** em `direcoes.html` para avaliação do fundador. |
| `skills/rossark-motion-skill/SKILL.md` | Aplicada na animação do **Núcleo Snowball** (`#snowball-nucleus` em `site/app.js`) com fases determinísticas (`seeded(i)`), movimento calmo sem jitter, pausa automática fora da tela (`IntersectionObserver` + `visibilitychange`), transições `cubic-bezier(0.23, 1, 0.32, 1)`, cards SVG animados com brilho especular diagonal (`assets/brand/`) e desligamento total quando `prefers-reduced-motion: reduce` está ativo. |
| `skills/webapp-testing/SKILL.md` | Aplicada em verificação real via navegador (`http://127.0.0.1:8765/`) em desktop (`1440×900`) e mobile (`390×844`), temas claro e escuro, busca por intenção (`"animar 3d"` -> 33 skills), abertura/fechamento da gaveta lateral, filtro de VRAM `0 GB` + custo zero (`1 modelo`), e detecção de 3 defeitos visuais reais que foram corrigidos e revalidados. |

---

## 2. Antes (PR #8 reprovado) vs. Depois (esta reconstrução)

| Superfície | Estado no PR #8 (reprovado) | Estado após reconstrução |
| :--- | :--- | :--- |
| **README.md** | Enxugado demais (~52 linhas), sem emojis, sem cards animados, com comando inline longo em Python. | Guia completo e navegável com hero animado desktop/mobile, 4 pills SVG animadas, 3 cards de fluxo + 4 cards de domínio (`width="416"` estilo glassmorphic), emojis moderados, tabela de requisitos obrigatórios vs opcionais, benchmark real de contexto, FAQ, roadmap e transparência legal. |
| **Portal (`site/`)** | 1 única página simples com estética genérica e poucos controles. | **15 páginas dedicadas** (`index`, `skills`, `agentes`, `modelos`, `pacotes`, `ferramentas`, `conhecimento`, `instalar`, `documentacao`, `seguranca`, `licencas`, `comunidade`, `atualizacoes`, `apoie`, `direcoes`), 100% alimentadas por JSONs reais gerados do catálogo. |
| **Instalação** | Linha gigante `python -I -c "import hashlib..."` exigindo Python 3.9+ no terminal. | **5 modos universais:** Chat/Celular sem pasta (zero requisitos), instaladores limpos e auditáveis `instalar.ps1`/`instalar.sh` (sem remote-pipe inseguro), CLI universal Node.js 18+ (`cli/snowball.mjs`, zero dependências, sem Python/Git), Python/`uvx` (`snowball_cli/`), projeto `--existente` e código-fonte Go + CI de release (`cli/go/`, `release-cli.yml`). |
| **Governança & Qualidade** | `--responsavel humano` podia ser preenchido textualmente sem comprovante criptográfico do artefato. | `core/diretor.py` exige `--comprovante-humano <json>` com nome real (rejeita bots/agentes) e hash `SHA-256` exato do artefato; `core/avaliacao.py` implementa avaliação em 8 dimensões com 8 bloqueadores absolutos e portão visual do fundador. |
| **Eficiência de Contexto** | Sem medição empírica publicada. | `ferramentas/medir_contexto.py` mediu **81,41% de redução real de bytes** (195 arquivos / 639.805 bytes vs. 4 arquivos / 118.918 bytes em 3,84 ms). |

---

## 3. Defeitos reais encontrados pela verificação no navegador e corrigidos

1. **Barra superior desktop (`1440px`):** inicialmente 2 links (`Status` e um link hoje removido) quebravam para uma segunda linha e o botão `Menu` aparecia no desktop por cascata CSS (`.btn` sobrescrevendo `.nav-toggle`). **Corrigido e revalidado:** todos os 11 links na mesma linha (`y=12`) e `menuBtnVisible: false`.
2. **Botão `Copiar` no comando Windows:** inicialmente o botão posicionado absolutamente sobrepunha o final do comando longo. **Corrigido e revalidado:** espaçamento superior dedicado com folga vertical de `5,03 px` e zero sobreposição.
3. **Menu mobile aberto (`390px`):** inicialmente `.topbar-inner` não quebrava linha, empurrando `<nav class="nav open">` para fora da borda direita. **Corrigido e revalidado:** `flex-wrap: wrap` + `flex-basis: 100%`, abrindo em largura total (`352,5 px`) sem recorte nem overflow horizontal (`body.width = 375 px`).
4. **Higiene de segurança (`security/scanner.py`):** o próprio scanner do Snowball bloqueou o padrão de execução remota via pipe (`execucao-remota-pipe`). Substituímos em todos os arquivos pelo padrão seguro **baixar-e-executar sem pipe**, zerando achados críticos e altos em todas as pastas (`knowledge`, `models`, `site`, `cli`, `core`, `setup`, `snowball_cli`, `docs`).

---

## 4. Verificações executadas e limitações honestas

- **Suíte automatizada:** `python -m unittest discover -s tests -v` -> **50/50 testes aprovados**.
- **Scanner de segurança:** `0` achados críticos e `0` altos nas 8 pastas auditadas.
- **Prova 3D real (Blender 5.2.2 LTS):** execução headless de `modelos/projetos/blender_prova_de_movimento.py` gerou `prova.blend` + 3 quadros PNG (`quadro-01.png`, `quadro-13.png`, `quadro-25.png`), inspecionados visualmente.
- **Limitações honestas mantidas explícitas:**
  - Os binários nativos em Go (`cli/go/main.go`) não foram compilados localmente por ausência de `go` nesta máquina Windows; o workflow `.github/workflows/release-cli.yml` fará a compilação cruzada de 6 alvos quando o fundador criar a primeira tag oficial.
  - O servidor externo `blender-mcp` continua incompatível com Blender 5.2 (documentado em [`docs/guias/blender.md`](../guias/blender.md)).
  - A aprovação visual definitiva do portal e a escolha entre as 3 direções em `site/direcoes.html` permanecem exclusivamente com o fundador (`@Kanexxxxx`).
