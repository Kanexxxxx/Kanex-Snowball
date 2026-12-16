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

## Exemplo mínimo (Python, sem dependências)

```python
import json, pathlib, shutil

FINAL = pathlib.Path("saida"); TEMP = pathlib.Path("saida.tmp"); LOG = pathlib.Path("fila.jsonl")
FINAL.mkdir(exist_ok=True); TEMP.mkdir(exist_ok=True)

def ja_aprovado(item_id):
    return (FINAL / f"{item_id}.png").exists()

def processar(itens, gerar, validar):
    for item in itens:                       # cada item tem um "id" estável, ex.: "cena-07"
        if ja_aprovado(item["id"]):
            continue
        tmp = TEMP / f"{item['id']}.png"
        try:
            gerar(item, tmp)
            ok, motivo = validar(tmp)
        except Exception as e:
            ok, motivo = False, repr(e)
        if ok:
            shutil.move(tmp, FINAL / tmp.name)   # só promove o que passou
        with LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"id": item["id"], "ok": ok, "motivo": motivo}) + "\n")
```

Interromper no item 23 de 50 e rodar de novo pula os 22 já em `saida/` e recomeça no 23.

## Como conferir

- [ ] Interrompa no meio, rode de novo e confira que a data dos arquivos aprovados não mudou.
- [ ] O log tem uma linha por tentativa, com o motivo da falha.
- [ ] Reordenar a lista de entrada não muda qual arquivo é de qual item.
- [ ] Nada é gravado direto na pasta final.

## Não faça

- sobrescrever a pasta final direto;
- usar o número da linha como ID;
- esconder falhas no log.
