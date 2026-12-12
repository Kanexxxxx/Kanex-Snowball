# Adaptadores e níveis de verificação

Escolha o ambiente ao criar ou ativar. Por exemplo, `python biblioteca.py ativar MeuCanal canal-dark --ambiente antigravity`. O mesmo conteúdo canônico é materializado para a estrutura da ferramenta, dentro da pasta do projeto.

| Ambiente | Instrução | Skills | Especialistas |
|---|---|---|---|
| Claude Code | CLAUDE.md | .claude/skills | .claude/agents em Markdown |
| Codex | AGENTS.md | .agents/skills | .codex/agents em TOML |
| Antigravity | AGENTS.md | .agents/skills | .agents/agents em Markdown |
| Gemini CLI | GEMINI.md | .agents/skills | .gemini/agents em Markdown |
| Chat sem integração | AGENTE.md para copiar | Leitura manual | Papéis em texto, usados manualmente |

O comprovante da ativação registra **arquivos materializados**. O teste de descoberta exige abrir o cliente na pasta e ver se os itens aparecem. O teste de uso exige um cenário em que o cliente leia o recurso e execute ou explique uma verificação. Permissões e perfis do anfitrião continuam valendo.

A criação de pasta foi testada no Windows para os cinco formatos. Na versão instalada do Antigravity, o comando de listagem retornou os agentes globais e não confirmou os quatro especialistas locais da pasta descartável. A descoberta no workspace e a invocação real continuam em aberto. Codex e Gemini tiveram conferência dos arquivos gerados. Para chat portátil, a seleção dos arquivos é manual. [Claude Code](https://code.claude.com/docs/en/sub-agents) · [Codex](https://developers.openai.com/codex/subagents) · [Antigravity](https://antigravity.google/docs/subagents/) · [Gemini CLI](https://geminicli.com/docs/core/subagents/)

## Se você já usava Agente ou Kanex

O repositório atual é `Kanexxxxx/Kanex-Snowball`. Uma cópia Git anterior pode manter seus commits e arquivos locais. Confira seu `origin` e, se apontar para um endereço antigo do próprio projeto, atualize com `git remote set-url origin https://github.com/Kanexxxxx/Kanex-Snowball.git`. Substitua cópias avulsas do cliente `biblioteca.py` que ainda usam URLs antigas do conteúdo bruto. `ATIVAR AGENTE`, `AGENTE.md`, os marcadores de projeto e o cache `AGENTE_CACHE` permanecem aceitos.

Projetos existentes sem campo `ambiente` são tratados como Claude Code. Para mudar de assistente, crie uma pasta em paralelo, selecione o adaptador e leve os artefatos e perfis que você usa. Verifique as novas instruções e a descoberta antes de desativar o projeto anterior. Mantendo a pasta original, use seu `PASSAGEM.md` para abrir um projeto legado em modo manual.
