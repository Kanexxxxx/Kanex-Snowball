# Agenda de oficinas sem internet

Uma pessoa confere reservas de salas e entrega as linhas a corrigir para alguém que revisa pelo celular. A entrada é um CSV com cabeçalho `data,sala,abertura,fechamento,responsavel`, datas `DD/MM/AAAA` e horários `HH:MM`. O programa conta o cabeçalho como linha 1, usa a linha inicial do registro e mantém o arquivo de entrada em modo somente leitura.

```powershell
python exemplos/agenda-oficinas/agenda.py
python exemplos/agenda-oficinas/agenda.py "agenda da biblioteca.csv" --relatorio-html "revisao.html"
```

O primeiro comando usa os dados fictícios. O JSON deve apontar os pares 2–4 e 3–4, além das linhas inválidas 7 e 8. Horários contíguos são aceitos. O segundo comando grava um HTML autônomo em arquivo novo. Abra-o offline no navegador. O HTML contém os números das linhas e dispensa nomes de responsáveis. Um arquivo com apenas cabeçalho produz o estado sem pendências. Arquivo ausente, codificação inválida ou cabeçalho incompatível interrompem com mensagem.

## Pesquisa e decisão

O pedido foi encaminhado para `descoberta`. A skill `pesquisa-de-ferramenta` orientou a comparação. A biblioteca padrão do Python permite ler o CSV e validar datas sem adicionar dependências. SQLite também permite comparar intervalos, mas exigiria importar e normalizar as datas do arquivo para este caso. Usamos Python local e um relatório em HTML estático. [CSV no Python](https://docs.python.org/3/library/csv.html) · [Datas no SQLite](https://sqlite.org/lang_datefunc.html)

## Comparação em 8 de dezembro de 2026

O Codex CLI recebeu a mesma tarefa, critérios, orçamento e dados sintéticos em sessões isoladas. A leitura de arquivo no modo somente leitura falhou nas duas primeiras tentativas. A repetição passou os mesmos arquivos em texto e acrescentou apenas o procedimento `briefing-de-site` e o especialista `arquiteto-de-site` no braço Snowball.

| Medida | Convencional | Com Snowball |
| --- | ---: | ---: |
| Casos executados com o mesmo verificador | 5 de 7 | 7 de 7 |
| Tempo observado na repetição | 33,8 s | 45,2 s |
| Tokens de entrada informados pelo cliente | 31.961 | 65.299 |

O braço convencional aceitou a amostra, BOM, agenda vazia, linhas inválidas simples e falha por arquivo ausente. O braço com Snowball também aceitou colunas reordenadas e sinalizou um registro malformado sem perder a linha seguinte. As duas respostas propuseram revisar um relatório de texto no celular. O HTML deste exemplo foi acrescentado depois, como melhoria da entrega. Uma rodada por condição e diferenças de cache impedem estimar ganho típico ou causalidade. A descoberta nativa no Windows continua sujeita ao cliente e às permissões. [Matriz dos clientes](../../docs/38-compatibilidade-multi-ia-real.md)
