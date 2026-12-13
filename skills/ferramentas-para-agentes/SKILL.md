---
name: ferramentas-para-agentes
description: Projetar e manter ferramentas que agentes de IA usam (comandos de CLI, ferramentas MCP, provedores de dados de investigação) — contrato claro, saída enxuta para caber no contexto, erros que orientam, otimização do fluxo de análise, auditoria dos testes e do CI e notas de versão. Use ao criar ou mudar uma ferramenta pensada para ser chamada por uma IA.
---

# Ferramentas para agentes

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que um conjunto de skills internas de uma ferramenta de
investigação de origem não confirmada fazia (veja `recursos/acervo-referencias.json`). Para servidores MCP, veja também
`mcp-builder` e `build-mcp-server` no catálogo.

## 1. Contrato primeiro

- Nome que diz a ação (`buscar_pedidos`, não `tool1`); descrição que diz **quando usar e quando não usar**.
- Parâmetros tipados, com padrões sensatos e poucos obrigatórios. Valores fechados viram enum.
- A mesma ferramenta pela CLI e pelo MCP deve ter o mesmo contrato; gere um a partir do outro.
- Versione: mudança incompatível pede nome ou versão nova, não quebra silenciosa.

## 2. Saída que cabe no contexto

- Devolva o necessário para o próximo passo, não o banco inteiro: resumo + ids para aprofundar.
- Paginação ou limite com aviso explícito de que há mais ("mostrando 20 de 340; use `pagina=2`").
- Formato estável e fácil de ler para modelo e pessoa (JSON pequeno ou tabela curta).
- Nada de dados sensíveis na saída sem necessidade; mascare.

## 3. Erros que orientam

Em vez de `Error 400`, diga o que fazer: "data_inicio deve ser AAAA-MM-DD; recebido 13/12/2026".
Diferencie erro do usuário (corrigir a chamada), erro temporário (tentar de novo) e erro interno (avisar).

## 4. Otimizar o fluxo de análise

- Meça quantas chamadas e quantos tokens um caso típico gasta. Junte chamadas que sempre andam juntas.
- Cache para consultas repetidas na mesma sessão.
- Provedores de dados com interface comum (buscar, detalhar, listar) para o agente não aprender cada um.

## 5. Testes e CI honestos

- Teste o contrato (entradas válidas e inválidas) e a saída (formato e tamanho).
- Fixtures atualizadas com o formato real dos provedores; teste que falha quando o formato muda.
- Rode no CI o mesmo comando que roda localmente; falha de teste quebra o build.
- Veja a skill `revisao-defeito-primeiro` para achar testes que passam sem testar.

## 6. Notas de versão

Para quem usa a ferramenta: o que mudou no comportamento, o que quebrou (com o que fazer), e novidades. Gere o
rascunho a partir dos commits e PRs, e reescreva em linguagem de usuário.
