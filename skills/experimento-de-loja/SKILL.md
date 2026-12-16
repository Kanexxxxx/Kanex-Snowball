---
name: experimento-de-loja
description: Verificar busca, filtro e intenção de compra.
---

# Testar busca, filtro e intenção de compra numa loja

Uma loja on-line precisa deixar a pessoa **achar o produto, entender se tem e conseguir comprar**. Esta skill
testa esse caminho em modo de teste, sem cobrar ninguém.

## Quando usar

- Antes de abrir a loja ou depois de mudar catálogo, filtros ou pagamento.

## Passos

1. Dê um pedido realista a uma pessoa ("um presente até R$ 80 para uma criança de 5 anos").
2. Observe: ela encontra o item? Entende se tem em estoque e o prazo? Consegue trocar de opção?
3. Faça o checkout em modo de teste (sandbox).
4. Teste os erros: pagamento duplicado, cartão recusado, desistência no meio.
5. Anote o que travou e corrija uma coisa por vez.

## Se… então

| Se… | Então |
|---|---|
| a busca não acha por sinônimo | acrescente palavras usadas pelos clientes |
| o frete só aparece no fim | mostre antes |
| o pagamento duplicou no teste | veja a skill `pagamento-em-sandbox` |
| a loja é numa plataforma pronta | teste a configuração, não o código |

## Entrega

Registro do teste, os problemas por ordem de impacto e a próxima ação, salvos no arquivo da etapa.

## Exemplo

Loja de brinquedos de madeira, teste com uma tia de duas crianças e o pedido "um presente até R$ 80 para uma
criança de 5 anos".

| Passo | O que aconteceu | Impacto |
|---|---|---|
| busca "brinquedo 5 anos" | zero resultados: as peças estavam por material, não por idade | alto |
| filtro de preço | achou 4 peças até R$ 80 | — |
| página do quebra-cabeça | não dizia o prazo de produção (feito sob encomenda) | alto |
| checkout em sandbox | o frete apareceu só no último passo: R$ 32 | médio |
| botão "pagar" apertado duas vezes | uma cobrança só no sandbox | — |

A primeira correção foi acrescentar idade como etiqueta e na busca. No reteste, a mesma pessoa achou em 50 s.

## Como conferir

- [ ] O teste usou um pedido realista dado a alguém de fora.
- [ ] O checkout foi feito só em sandbox.
- [ ] O pagamento recusado e o clique duplo foram testados.
- [ ] Depois de cada correção, o mesmo pedido foi testado de novo.

## Não faça

- testar com pagamento real;
- esconder o custo do frete;
- coletar dados de cartão fora do provedor.
