---
name: ensaio-modelo-local
description: Testar um modelo de IA antes de baixar vários.
---

# Testar um modelo de IA antes de baixar vários

Modelos de IA podem ter muitos gigabytes. Esta skill testa **um de cada vez, começando pelo menor que pode
servir**, com amostras reais da pessoa, e compara com uma opção manual ou remota.

## Quando usar

- Antes de baixar qualquer modelo grande.
- Quando a pessoa quer IA rodando no próprio computador.

## Passos

1. Escreva a tarefa e o idioma ("transcrever áudio de celular em PT-BR").
2. Escolha a variante no catálogo `models/` e confira licença (código **e** pesos) e requisitos (RAM, VRAM, espaço).
3. Baixe só a menor opção promissora. Se passar de 5 GB, peça autorização antes.
4. Rode de 3 a 5 amostras representativas, sem dados sensíveis.
5. Meça tempo, memória usada, qualidade (nota simples de 1 a 3 por amostra) e espaço.
6. Compare com uma opção manual (fazer à mão) ou remota (serviço online), com custo.

## Se… então

| Se… | Então |
|---|---|
| a menor variante já serve | pare aí |
| falta memória | tente uma versão quantizada menor ou a opção remota |
| a licença dos pesos proíbe uso comercial e o projeto vende | descarte |
| nada passa | ajuste a tarefa antes de baixar mais modelos |

## Entrega

Tabela de medição (modelo, variante, tempo, memória, qualidade, espaço, custo) com a decisão e o motivo.

## Não faça

- baixar vários modelos "para comparar depois";
- medir com uma amostra só;
- enviar dados pessoais para serviço remoto sem autorização.
