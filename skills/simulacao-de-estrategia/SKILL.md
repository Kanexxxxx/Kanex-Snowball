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

## Exemplo

Brechó on-line quer testar uma regra: "baixar 20% o preço de peça parada há 30 dias".

- **Dados:** vendas de 2024 (para montar a regra) e de 2025 (para testar), exportadas da plataforma.
- **Custos incluídos:** taxa da plataforma de 12%, frete subsidiado de R$ 8, embalagem de R$ 2.

| Cenário | Margem 2024 (treino) | Margem 2025 (teste) |
|---|---|---|
| não baixar preço (referência) | R$ 4.180 | R$ 3.920 |
| baixar 20% aos 30 dias | R$ 4.610 | R$ 3.870 |
| baixar 10% aos 45 dias | R$ 4.390 | R$ 4.050 |

A regra de 20% ganhou no treino e perdeu no teste: estava ajustada a 2024. A de 10% aos 45 dias ganhou nos dois,
por pouco. Viés registrado: 2025 teve três meses com a loja parada por mudança de casa.

## Como conferir

- [ ] Os dados de teste não foram olhados ao montar a regra.
- [ ] A referência simples aparece na mesma tabela.
- [ ] Todo custo conhecido entrou na conta.
- [ ] Os vieses dos dados estão escritos junto do resultado.

## Não faça

- executar ordens reais;
- prometer retorno;
- esconder custos.
