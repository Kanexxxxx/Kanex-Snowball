---
name: nuvem-com-teto
description: Estimar uma sessão de trabalho em nuvem.
---

# Estimar e limitar uma sessão de trabalho na nuvem

Máquina na nuvem cobra por hora, por armazenamento e por dados que saem. Esta skill estima o custo, define **teto
e prazo** e lista o que precisa ser apagado no fim para parar de cobrar.

## Quando usar

- Quando o computador da pessoa não aguenta a tarefa (IA, render, treino).

## Passos

| Custo | Como estimar |
|---|---|
| Instância | preço por hora × horas previstas, com margem |
| Armazenamento | GB × dias que vai ficar |
| Saída de dados | GB baixados de volta |

1. Teste com um arquivo sem dados privados.
2. Defina o teto em dinheiro e o tempo limite.
3. No fim, apague instância, discos e cópias.
4. Liste o que **continua cobrando** se não for apagado.

## Se… então

| Se… | Então |
|---|---|
| o serviço pede cartão | peça autorização antes |
| a tarefa vai passar do teto | pare e mostre o motivo |
| há créditos grátis | registre a data em que acabam |
| a pessoa esqueceu algo ligado | apague e confira a fatura no dia seguinte |

## Entrega

Estimativa, teto, prazo e a lista do que continua cobrando. Registre em `.agente-local/custos.md`.

## Exemplo

Render de uma animação de 2 minutos que levaria 30 horas no notebook da pessoa.

| Custo | Conta | Valor |
|---|---|---|
| máquina com GPU | US$ 0,60/h × 6 h, com 50% de margem (9 h) | US$ 5,40 |
| disco | 50 GB × 2 dias | US$ 0,30 |
| saída de dados | 8 GB de quadros baixados | US$ 0,70 |
| **teto** | | **US$ 8,00 e 2 dias** |

O teste com uma cena de 5 segundos levou 14 minutos, e o total estimado ficou em 5,6 h, dentro da margem.

No fim, a lista do que continua cobrando: o disco extra (apagado), um snapshot automático criado pelo serviço
(apagado) e o IP fixo reservado (liberado). A fatura do dia seguinte mostrou US$ 6,10.

## Como conferir

- [ ] O teto e o prazo foram escritos e aprovados antes de ligar a máquina.
- [ ] O teste usou arquivo sem dados privados.
- [ ] No painel do serviço, nada fica ativo depois do fim.
- [ ] O gasto real está em `.agente-local/custos.md`.

## Não faça

- deixar máquina ligada "para usar depois";
- subir dados pessoais sem necessidade;
- contratar plano sem autorização.
