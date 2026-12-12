---
name: contexto-por-entrega
description: Reduzir contexto mantendo critérios de qualidade.
---

# Reduzir contexto mantendo critérios de qualidade

A IA trabalha melhor lendo menos e com objetivo claro. Esta skill organiza **o que cada entrega precisa ler** e
transforma tarefas repetitivas em scripts, medindo se a qualidade se manteve.

## Quando usar

- Quando as sessões ficam longas, caras ou a IA começa a esquecer decisões.
- Em projetos com várias entregas parecidas (episódios, páginas, relatórios).

## Passos

1. Para cada entrega, registre em `PASSAGEM.md`: objetivo, decisão tomada e próximo arquivo a abrir.
2. O que é contagem, conversão ou validação em lote vira script; a IA lê só o resumo e o caminho do log.
3. Compare dois pilotos parecidos (um antes, um depois): tempo, retrabalho e resultado.
4. Se existir o painel `ferramentas/painel-tokens/`, use para medir em vez de estimar.

## Se… então

| Se… | Então |
|---|---|
| a qualidade caiu | devolva o contexto que foi cortado |
| não há medição | diga que é estimativa |
| um arquivo grande é lido sempre | extraia só a parte usada |

## Entrega

Registro por piloto: arquivos lidos, scripts usados, tempo e resultado.

## Não faça

- cortar o critério de qualidade;
- prometer economia sem medir;
- apagar histórico da pessoa.
