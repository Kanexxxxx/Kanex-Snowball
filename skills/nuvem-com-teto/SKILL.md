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

## Não faça

- deixar máquina ligada "para usar depois";
- subir dados pessoais sem necessidade;
- contratar plano sem autorização.
