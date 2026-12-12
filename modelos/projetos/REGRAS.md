# Como adaptar um modelo de projeto

Os modelos desta pasta são pontos de partida. A regra é **copiar só o que resolve a etapa atual** e nunca
sobrescrever o trabalho original de quem criou.

## Passos

1. Leia a descrição, a entrada, a saída e as dependências do modelo.
2. Copie apenas a família de arquivos que resolve a etapa de agora.
3. Troque os campos de configuração pelos dados do perfil do projeto.
4. Preserve os arquivos originais e grave os resultados numa versão nova.

## Ferramentas incluídas

| Para… | Comando |
|---|---|
| montar uma entrega | `python entregar.py minha-saida entrega-v1` |
| conferir a entrega | `python validar_manifesto.py entrega-v1/manifesto.json` |
| comparar dados | `python comparar_csv.py amostra.csv --grupo formato --valor segundos` |

A pasta de origem da entrega deve conter só os arquivos que vão ser entregues. No `comparar_csv.py`, use colunas
que de fato existem no CSV: um canal pode agrupar por formato, um jogo por fase.

## Se… então

| Se… | Então |
|---|---|
| o modelo usa convenções de outro projeto | troque antes de usar (nomes, idiomas, regras) |
| a entrega falhou na validação | corrija a origem e gere uma versão nova, sem editar a anterior |
| nenhum modelo serve | use a skill `briefing-de-projeto` |
