# Compatibilidade multi-IA

## Evidência de 8 de dezembro de 2026

| Cliente | Materialização local | Prova no cliente |
| --- | --- | --- |
| Codex CLI 0.174.0-alpha.17 | Instruções, três skills e quatro especialistas TOML com recibo conferido. | Sessões reais geraram as duas soluções da agenda. A configuração somente leitura da prova bloqueou a leitura via terminal. Ambas receberam os arquivos em texto na repetição. |
| Claude Code 2.1.334 | Instruções, três skills e quatro especialistas Markdown com recibo conferido. | O cliente retornou HTTP 429 por limite semanal na tentativa de retomar a passagem. |
| Antigravity CLI | Instruções, três skills e quatro especialistas Markdown com recibo conferido. | A retomada com terminal ultrapassou o limite de tempo. Na repetição com a passagem em texto, a conta informou limite de uso. |
| Gemini CLI | Instruções, três skills e quatro especialistas Markdown com recibo conferido. | Executável ausente no PATH do host. |
| Portátil | Instruções, skills e especialistas em pasta para leitura manual com recibo conferido. | Use em chat com os arquivos autorizados ou passe um resumo sanitizado com o estado do projeto. |

A prova histórica de 7 de dezembro registrou leitura de instruções, aplicação da skill de briefing e do especialista de sites, verificação de dez arquivos e atualização da passagem em uma sessão Antigravity. A descoberta e a execução atuais dependem da versão, das permissões e da disponibilidade da conta.

Copilot e VS Code documentam suporte a skills de projeto. Cursor e Claude Desktop podem receber a passagem pelo fluxo portátil desta versão. O suporte informado pelos fornecedores e a ativação nativa do Snowball são evidências diferentes. [Codex](https://developers.openai.com/codex/guides/agents-md) · [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) · [Gemini CLI](https://geminicli.com/docs/cli/skills/) · [GitHub Copilot](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)

## Reproduzir

```text
python ferramentas/testar_compatibilidade_ia.py --somente-materializacao
```

O comando cria cinco projetos temporários e confere o arquivo de entrada e os hashes dos arquivos instalados. Sem a opção, o script também tenta a prova de leitura no Claude Code se estiver instalado. Ela exige a recuperação de um identificador recém-gravado e de um critério da skill. Confirme a versão, a descoberta e a execução efetiva ao testar outros clientes. Consulte [formatos dos adaptadores](../guias/compatibilidade.md) e [como passar o estado adiante](../historico/36-continuidade-multiagentes.md).
