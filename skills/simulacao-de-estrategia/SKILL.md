---
name: simulacao-de-estrategia
description: Construir experimento financeiro somente simulado.
---

# Testar uma estratégia financeira só em simulação

Ideias de investimento ou de preço parecem ótimas no papel. Esta skill testa **com dados do passado, separando
treino e teste**, sem mexer em dinheiro de verdade.

## Quando usar

- Ao avaliar regra de compra e venda, preço dinâmico ou estratégia de estoque.

## Passos

1. Separe os dados em janelas de tempo: uma para montar a regra, outra para testar.
2. Inclua custos (taxas, impostos) e derrapagem (preço pior que o esperado).
3. Compare com uma referência simples (ex.: "não fazer nada" ou "comprar e segurar").
4. Registre hipóteses e vieses dos dados.
5. Mostre os resultados dentro e fora da amostra.

## Se… então

| Se… | Então |
|---|---|
| funciona só dentro da amostra | a regra está ajustada demais; não use |
| não bate a referência simples | não vale a complexidade |
| a pessoa quer operar de verdade | isso fica fora desta skill; recomende procurar orientação profissional |

## Entrega

Tabela reproduzível com resultados dentro e fora da amostra, hipóteses e vieses.

## Não faça

- executar ordens reais;
- prometer retorno;
- esconder custos.
