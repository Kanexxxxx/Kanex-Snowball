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

## Exemplo

Série de 12 páginas de produto para uma loja de cerâmica.

| Piloto | O que a IA lia | Tempo | Retrabalho |
|---|---|---|---|
| página 1 (antes) | conversa inteira, catálogo de 40 peças, todas as fotos | 38 min | 2 rodadas: errou o preço de uma caneca |
| página 2 (depois) | `PASSAGEM.md` (objetivo, decisões), a linha da peça no catálogo, a lista de fotos | 14 min | nenhuma |

O que virou script: conferir que as fotos têm até 300 KB e que o preço da página bate com a planilha. A IA lê
só a saída ("12 de 12 ok").

O critério de qualidade ("o texto cita a argila e o forno usados") continua na `PASSAGEM.md` e foi conferido
nas duas.

## Como conferir

- [ ] Os dois pilotos são da mesma tarefa, para comparar de forma justa.
- [ ] O critério de qualidade está escrito e foi aplicado nos dois.
- [ ] Os números de tempo ou tokens vêm de medição; o que é estimativa está marcado assim.
- [ ] Nenhum histórico da pessoa foi apagado; foi só resumido.

## Não faça

- cortar o critério de qualidade;
- prometer economia sem medir;
- apagar histórico da pessoa.
