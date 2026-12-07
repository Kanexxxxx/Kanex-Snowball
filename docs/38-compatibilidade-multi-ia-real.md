# Compatibilidade Multi-IA — Provas Reais e Limites Honestos

**Data:** 2026-12-07 · **Script reproduzível:** `ferramentas/testar_compatibilidade_ia.py`

Seguindo a auditoria independente pós-PR #9, este documento **não** trata a simples presença de arquivos (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) como comprovação de funcionamento nativo. Cada ambiente abaixo separa rigorosamente:
1. Materialização real de arquivos, skills multi-arquivo, especialistas adaptados e recibos SHA-256;
2. Execução efetiva no cliente real de IA nesta máquina.

---

## Matriz Honesta de Compatibilidade Real

| Ambiente | Materialização & Recibo SHA-256 | Teste Real no Cliente | Evidência Concreta / Limite Honesto |
| :--- | :---: | :---: | :--- |
| **Antigravity** | ✅ Verificada (`10 arquivos`, recibo íntegro) | ✅ **Verificado em sessão viva** | Subagente vivo (`self` / Antigravity) inicializado em projeto limpo `--ambiente antigravity --pack sites`: descobriu `AGENTS.md`, `PASSAGEM.md`, 3 skills e 4 especialistas; leu e aplicou `.agents/skills/briefing-de-site/SKILL.md` e `.agents/agents/arquiteto-de-site.md` para gerar `briefing-gerado.md`; executou `snowball verify` (`integro: true`, 10 arquivos) e atualizou `PASSAGEM.md` com checkpoint de continuidade `CHECKPOINT_AGY_CONTINUIDADE_01`, relido e conferido em disco. |
| **Claude Code** | ✅ Verificada (`10 arquivos`, recibo íntegro) | ⚠️ **Bloqueado por limite de conta** | Executável `claude` `2.1.334 (Claude Code)` foi encontrado e acionado de verdade via `ferramentas/testar_compatibilidade_ia.py` dentro do projeto `--ambiente claude`. O cliente executou e retornou código `1` com mensagem real da conta: `You've hit your weekly limit`. Não declarado como verificado nativamente até nova execução com cota disponível. |
| **Codex CLI** | ✅ Verificada (especialistas `.toml` + skills) | ⏳ **Não instalado neste host** | Binário `codex` não encontrado no `PATH` desta máquina Windows. Materialização e formato `.toml` verificados por testes automatizados, mas execução nativa no cliente Codex **ainda não comprovada** aqui. |
| **Gemini CLI** | ✅ Verificada (`GEMINI.md` + frontmatter `kind: local`) | ⏳ **Não instalado neste host** | Binário `gemini` não encontrado no `PATH` desta máquina Windows. Materialização verificada, execução nativa no cliente Gemini **ainda não comprovada** aqui. |
| **Portátil / Chat / Celular** | ✅ Verificada (`capacidades/skills`, `AGENTE.md`) | ℹ️ **Fluxo manual** | Independe de instalação local; depende de o usuário fornecer o prompt/arquivos no chat. |

---

## Como reproduzir a verificação na sua máquina

```sh
python ferramentas/testar_compatibilidade_ia.py
```

O script cria projetos isolados temporários para os 5 ambientes via `snowball_cli.motor.init_project`, confere os recibos e tenta acionar apenas os clientes reais encontrados no `PATH`, classificando honestamente cada resultado (`cliente_real_verificado`, `bloqueado_por_limite_de_conta`, `bloqueado_por_autenticacao` ou `nao_instalado`).
