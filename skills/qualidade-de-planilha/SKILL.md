---
name: qualidade-de-planilha
description: Revisar dados e fórmulas de uma planilha.
---

# Revisar dados e fórmulas de uma planilha

Planilha errada passa despercebida até virar prejuízo. Esta skill separa entrada, cálculo e saída e **testa com
casos conhecidos**.

## Quando usar

- Antes de usar uma planilha para decidir preço, estoque, pagamento ou relatório.

## Passos

1. Separe o que é entrada (digitado), cálculo (fórmula) e saída (resultado usado).
2. Confira unidades (reais, quilos, dias) e formatos (data, número com vírgula).
3. Teste célula vazia, zero e valor extremo.
4. Numa cópia com dados inventados, reproduza três casos cujo resultado você sabe de cabeça.
5. Compare o esperado com o calculado.

## Se… então

| Se… | Então |
|---|---|
| uma fórmula está digitada como número | troque pela fórmula |
| o intervalo da soma não pega linhas novas | ajuste o intervalo ou use tabela |
| há dados pessoais | trabalhe na cópia com dados inventados |
| ninguém sabe de onde vem um número | marque como pendente |

## Entrega

Lista de problemas, os três casos testados e a próxima ação, salvos no arquivo da etapa.

## Exemplo

Planilha de preço de uma marcenaria pequena: madeira, ferragem, horas e margem, dando o preço da peça.

| Caso conhecido | Esperado | Calculado | Problema |
|---|---|---|---|
| prateleira de 80 cm, 3 h | R$ 312 | R$ 312 | — |
| mesa de 1,20 m, 9 h | R$ 1.104 | R$ 864 | a soma de horas parava na linha 40; as horas da mesa estavam na 41 |
| peça sem ferragem (célula vazia) | R$ 270 | #VALOR! | a fórmula multiplicava a célula vazia por texto |

Outros achados:

- o preço do MDF estava digitado (R$ 189) em vez de puxar da aba de insumos, que já dizia R$ 214;
- a coluna de horas misturava "3h" (texto) com 3 (número).

Correções feitas numa cópia com dados inventados e mostradas à pessoa antes de mexer na original.

## Como conferir

- [ ] Três casos de resultado conhecido batem até o centavo.
- [ ] Célula vazia, zero e um valor enorme não geram erro nem resultado absurdo.
- [ ] Nenhum resultado usado para decidir é número digitado no lugar de fórmula.
- [ ] Os intervalos pegam uma linha nova acrescentada no fim.

## Não faça

- testar na planilha original;
- confiar em total sem conferir um caso;
- esconder fórmulas para "simplificar".
