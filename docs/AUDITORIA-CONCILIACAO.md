# Conciliação das Auditorias e Matriz de Correções — Kanex Snowball

Este documento concilia as duas auditorias anteriores (**Auditoria aprofundada do Agente — ChatGPT** e **Análise técnica independente — Outro Agente**) com a revisão atual do repositório `Kanexxxxx/Kanex-Snowball` (`ad12d44` → branch de reconstrução), evitando corrigir cegamente itens já resolvidos e documentando evidências reais e pendências honestas.

## 1. Conciliação do Inventário (Resolvendo a divergência 105 vs 37)

| Recurso | Contagem anterior citada nas auditorias | Contagem real reconciliada agora | Explicação verificada |
|---|---:|---:|---|
| Skills instaláveis em `skills/` | 105 | **105** (100% com `LICENSE` + `SKILL.md`) | **68** skills autorais do Kanex Snowball + **37** skills de terceiros/acervo conciliadas com `curadoria.json` |
| Agentes especialistas em `recursos/agentes/` | 33 | **40** (+7 novos sem duplicação) | Adicionados `avaliador-de-contribuicoes`, `auditor-de-seguranca-comunitaria`, `curador-de-conhecimento-coletivo`, `auditor-de-dependencias`, `recuperador-de-projetos`, `gestor-de-orcamento`, `psicologia-do-publico` |
| Pacotes em `pacotes/` | 42 (11 sem agentes) | **43** (100% com agentes mapeados) | Incluído `governanca-snowball.txt`; `projeto-geral.txt` expandido de 2 para 7 skills |
| Ferramentas/serviços em `recursos/indice.json` | 43 | **43** (+ níveis de maturidade 0–4) | Reconciliado por `ferramentas/conciliar_inventario.py` |
| Modelos técnicos em `models/catalogo.json` | 0 (inexistente) | **14** fichas técnicas completas | Inclui código vs pesos vs uso comercial, VRAM/RAM, limitações e data |
| Referências brutas em `recursos/curadoria.json` | 2.283 | **2.283** (37 distribuídas + 2.246 referências N0) | Separadas claramente de recursos instaláveis |
| Conhecimento Geração 1 (`knowledge/indice.json`) | 0 | **7** padrões fundacionais sanitizados | Extraídos da investigação real local/Drives/GitHub/históricos (relatório privado fora do repo) |

---

## 2. Matriz de Problemas, Correções e Evidências

| Problema identificado | Origem | Componente | Estado anterior (`ad12d44`) | Correção implementada | Evidência / Teste | Pendências reais |
|---|---|---|---|---|---|---|
| Evidências falsas aceitas (`.txt` renomeado para `.png`/`.wav`) | Auditoria 1 & 2 | `ferramentas/piloto_gate.py` | **Vulnerável** | Validação binária de PNG/JPEG/WebP/WAV/MP3/FLAC/OGG/MP4 + vínculo SHA-256 (`hashes_revisados`) + 3 camadas | `tests/test_piloto.py` (testes negativos passando) | Não substitui revisão visual/auditiva humana (Camada 3) |
| Dependência estrutural de `.claude/` (incompatível com Antigravity/Codex) | Auditoria 1 & 2 | `adapters/`, `novo_projeto.py`, `ativacao.py`, `recursos.py` | **Parcial** (só `.claude/`) | Adaptadores canônicos gerando `.claude/`, `.agents/`, `GEMINI.md`, `AGENTS.md`, `CLAUDE.md` | `tests/test_adaptadores_e_busca.py` | Validar descoberta nativa ao vivo em cada versão futura de cliente externo |
| Pacotes sem agentes quebravam `ativacao.py` | Auditoria 1 | `ferramentas/ativacao.py`, `pacotes/agentes.json` | **Falhava** | `ativacao.py` tolera pacote só-skill e todos os 43 pacotes receberam agentes coerentes | `tests/test_adaptadores_e_busca.py` | — |
| Busca superficial apenas por palavras exatas | Auditoria 1 & 2 | `setup/biblioteca.py`, `ferramentas/recursos.py` | **Rasa** | Busca híbrida ponderada com sinônimos PT-BR/EN, filtro por categoria e bônus de maturidade | `tests/test_adaptadores_e_busca.py` | Embeddings locais opcionais só quando busca leve não bastar |
| Diagnóstico de hardware raso (sem VRAM numérica, local vs nuvem, estratégia) | Auditoria 1 | `ferramentas/ambiente.py` | **Superficial** | Detecção de RAM total/livre, VRAM total/livre, CUDA/ROCm/DirectML/Metal, ambiente remoto/nuvem e `recomendar_estrategia()` | `tests/test_adaptadores_e_busca.py` | Execução nativa em macOS/Linux via CI GitHub Actions |
| Ausência de núcleo verificável de estados e memória | Prompt Mestre §10 | `core/diretor.py`, `core/memoria.py` | **Inexistente** | Máquina de estados de 13 etapas com pré-condições, aprovação humana explícita e isolamento Camadas A–E | `tests/test_core_diretor.py` | — |
| Skills próprias muito curtas (~400 chars) | Auditoria 2 | `skills/*/SKILL.md` | **Superficiais** | 12 skills críticas aprofundadas com procedimento, árvore de decisão, QA e erros frequentes | `ferramentas/gerar_catalogo.py` | Continuar aprofundamento incremental das demais skills próprias |
| Governança Snowball apenas documental (sem automação/quarentena/scanner) | Prompt Snowball §10–§30 | `security/`, `schemas/`, `ferramentas/contribuir.py`, `avaliar_contribuicao.py`, `.github/workflows/` | **Só docs** | Quarentena lógica 15 estados, scanner anti-segredos/prompt-injection/licenças, backup/restauração SHA-256, CI seguro | `tests/contributions/test_governanca_snowball.py` (16 cenários) | Revisão jurídica da `PROPOSTA-LICENCA.md` e decisão DCO/CLA pelo fundador |
| Portal oficial apenas planejado | Turns 11–12 | `site/`, `ferramentas/gerar_site_dados.py`, `.github/workflows/pages-portal.yml` | **Só spec** | Portal estático completo (Find Skill UX + instalação + métricas honestas + apoie) | Teste local HTTP + geração determinística de `site/data/catalogo.json` | Ativação do GitHub Pages nas configurações pelo fundador |
| Testes de aceitação de 12 perfis reais | Auditoria 1 / Prompt Mestre §27 | `tests/test_aceitacao_perfis.py` | **0 / 12** | 12 cenários automatizados de ponta a ponta (hardware, orçamento, idiomas, nuvem, retomada, ideia fora do catálogo) | `tests/test_aceitacao_perfis.py` (12 / 12 passando) | Validação complementar com usuários reais externos |
