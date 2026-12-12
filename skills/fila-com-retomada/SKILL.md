---
name: fila-com-retomada
description: Criar fila local retomável e versionada.
---

# Criar uma fila de tarefas que retoma de onde parou

Lotes grandes (gerar 50 imagens, converter 200 arquivos) falham no meio. Esta skill organiza a fila para que,
ao rodar de novo, **ela pule o que já deu certo e não estrague o que foi aprovado**.

## Quando usar

- Qualquer processamento em lote que leva mais de alguns minutos.

## Passos

1. Dê a cada item um ID estável (não a posição na lista).
2. Escreva o resultado num arquivo temporário e só promova para a pasta final depois de validar.
3. Registre falha por item, com o motivo.
4. Ao rodar de novo, pule itens com resultado validado.
5. Teste: rode o lote, interrompa no meio, rode de novo e confira que nada aprovado foi sobrescrito.

## Se… então

| Se… | Então |
|---|---|
| o mesmo item falha sempre | separe para revisão manual |
| a validação é cara | valide uma amostra e marque o resto como "não conferido" |
| a tarefa custa dinheiro por item | registre o custo de cada tentativa |

## Entrega

O mesmo lote rodado duas vezes sem substituir arquivos aprovados, com o log de falhas.

## Não faça

- sobrescrever a pasta final direto;
- usar o número da linha como ID;
- esconder falhas no log.
