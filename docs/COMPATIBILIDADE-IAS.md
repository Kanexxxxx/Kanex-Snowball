# Compatibilidade Real entre Inteligências Artificiais — Kanex Snowball

O Kanex Snowball mantém uma **única fonte canônica** (`skills/` e `recursos/agentes/`) e utiliza `adapters/plataformas.py` para materializar os caminhos esperados em cada ambiente no momento da criação do projeto (`ferramentas/novo_projeto.py --plataformas todas`).

## Matriz honesta de compatibilidade

| Plataforma | Arquivos materializados pelo adaptador | O que o código comprova | Limitações reais (sem promessas falsas) |
|---|---|---|---|
| **Claude Code** | `CLAUDE.md`, `.claude/skills/`, `.claude/agents/`, `.claude/hooks/` | Presença, integridade e recibo SHA-256 | Hooks exigem ativação explícita nas configurações locais do usuário |
| **Google Antigravity** | `GEMINI.md`, `AGENTS.md`, `.agents/skills/`, `.agents/agents/` | Presença no padrão nativo `.agents/` | Descoberta automática depende da configuração do workspace; confirmar na 1ª sessão |
| **OpenAI Codex** | `AGENTS.md`, `.agents/skills/`, `.agents/agents/` | Presença das instruções e skills portáteis | Subagentes customizados podem exigir invocação explícita conforme a versão |
| **Gemini CLI** | `GEMINI.md`, `.agents/skills/`, `.agents/agents/` | Presença das instruções na raiz | Especialistas funcionam como papéis consultáveis se o cliente não possuir descoberta automática |
| **Chats sem terminal (ChatGPT, Claude Web, Gemini Web)** | `AGENTE.md`, `ATIVAR.md`, `PASSAGEM.md` | Protocolo portátil copiável | Sem execução local; a IA deve declarar o bloqueio e entregar plano/passagem sem fingir instalação |

## Regra de honestidade
Nenhum arquivo Markdown garante obediência absoluta de um modelo externo. Por isso, o Kanex Snowball combina:
1. Instruções nos caminhos nativos de cada plataforma (`adapters/plataformas.py`);
2. Controles verificáveis por código (`core/diretor.py`, `ferramentas/piloto_gate.py`, `security/scanner.py`, `security/quarentena.py`);
3. Aprovação humana explícita antes de entregas críticas, gastos ou merges.
