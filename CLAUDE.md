# Kanex Snowball no Claude

@AGENTS.md

Tudo o que vale para qualquer IA está em `AGENTS.md`, importado acima. Este arquivo só acrescenta o que é exclusivo do Claude.

## Exclusivo do Claude Code

- Skills instaladas num projeto ficam em `.claude/skills/<nome>/SKILL.md`, e agentes em `.claude/agents/<nome>.md`.
  Use `snowball install skill <nome>` para instalar a partir do catálogo.
- Quando uma etapa pedir revisão independente (código, texto, direitos), use um subagente com a tarefa e os
  arquivos concretos, e leia o resultado antes de repassar.
- Se a pessoa pediu "ATIVAR SNOWBALL" ou "ATIVAR AGENTE", a regra zero de `AGENTS.md` vale do mesmo jeito: a
  primeira resposta é uma pergunta sobre a ideia, não um diagnóstico do ambiente.

## Desenvolver o próprio Kanex Snowball

Para mexer neste repositório (não no projeto de alguém), siga
[docs/tecnico/desenvolver-em-pc-novo.md](docs/tecnico/desenvolver-em-pc-novo.md) e
[docs/tecnico/passagem.md](docs/tecnico/passagem.md).
