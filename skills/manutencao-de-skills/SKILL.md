---
name: manutencao-de-skills
description: Cuidar das skills, instruções e personalizações de agentes de um projeto — atualizar quando houver aprendizado importante, consertar skill quebrada, migrar fluxos antigos para skills, avaliar e corrigir instruções que o agente ignora, empacotar em plugin e adaptar para diferentes assistentes (Claude, Codex, Copilot, Antigravity, Gemini). Use quando a pessoa quiser criar, revisar ou organizar as skills e instruções de IA do projeto.
---

# Manutenção de skills

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que um conjunto de skills de personalização de agentes
de origem não confirmada fazia (veja `recursos/acervo-referencias.json`). Para criar uma skill do zero, veja também
`skill-creator` (licença aberta).

## 1. Onde cada assistente lê

| Assistente | Instruções gerais | Skills |
|---|---|---|
| Claude Code | `CLAUDE.md` | `.claude/skills/<nome>/SKILL.md` |
| Codex / Antigravity | `AGENTS.md` | `.agents/skills/<nome>/SKILL.md` |
| GitHub Copilot | `.github/copilot-instructions.md` | `.github/skills/` (conforme a versão) |
| Gemini CLI | `GEMINI.md` | extensões / instruções do projeto |
Confirme na documentação atual do assistente; esses caminhos mudam. No Kanex, `AGENTS.md` é a fonte e os outros importam dele.

## 2. Quando atualizar

Atualize as instruções quando aparecer algo que **vai se repetir**: uma decisão do projeto, um comando que sempre
falha de um jeito, uma convenção que o agente errou duas vezes. Não registre o que é óbvio pelo código.
Escreva a regra com o **porquê** ("use pnpm, não npm: o lockfile é pnpm e o CI quebra").

## 3. Skill quebrada

Sintomas e causas comuns:
- **não é acionada**: a `description` não diz quando usar com palavras que a pessoa fala; reescreva com os gatilhos;
- **acionada demais**: descrição ampla; delimite ("não use para…");
- **frontmatter inválido**: YAML com dois-pontos sem aspas, `name` diferente da pasta, caracteres especiais;
- **referências quebradas**: arquivos em `references/` ou scripts que mudaram de nome;
- **instrução contraditória** com o `AGENTS.md`: decida qual vale e remova a outra.
Teste pedindo ao agente a tarefa com as palavras de uma pessoa comum e veja se ele carrega a skill.

## 4. Migrar fluxos antigos

Prompts salvos, macros, "workflows" e checklists soltos viram skills: um arquivo por tarefa, com quando usar,
passos, o que não fazer e como conferir. Junte duplicados; apague o antigo só depois de a skill funcionar.

## 5. Instrução que o agente ignora

- Instrução longa demais dilui; corte o que não muda comportamento.
- Ordem importa: o mais importante no topo.
- Regra vaga ("seja cuidadoso") não muda nada; regra concreta ("rode `npm test` antes de dizer que terminou") muda.
- Avalie com casos: 5 pedidos realistas, compare a resposta antes e depois da mudança.
- Ferramentas de avaliação do próprio assistente (diagnósticos de personalização) apontam frontmatter e conflitos; corrija o que apontarem.

## 6. Empacotar em plugin

Quando várias skills, agentes e comandos andam juntos, um plugin os agrupa com nome e versão. Mantenha um README
curto, a licença e a origem de cada parte. No Kanex, o equivalente é um **pacote** em `pacotes/<nome>.txt`.

## 7. Segurança

Skill de terceiros é código que o agente obedece. Antes de instalar, leia: comandos que baixam um script da internet e
o entregam direto ao shell sem mostrar, envio de dados para fora, pedido de credenciais. Rode `python3 security/scanner.py <pasta>` no Kanex.
