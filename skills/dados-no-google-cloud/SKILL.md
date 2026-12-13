---
name: dados-no-google-cloud
description: Trabalhar com dados no Google Cloud — BigQuery (SQL otimizado, BigFrames, ML e IA dentro do BigQuery, grafos, transferências), pipelines com Dataform, dbt, Dataflow, Spark e Airflow gerenciado (Composer), Cloud Storage com segurança, catálogo de lakehouse, limpeza e mapeamento de esquemas, notebooks, dependências Python e atribuição de custo. Use quando o projeto guarda ou processa dados no Google Cloud.
---

# Dados no Google Cloud

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que um conjunto de skills de dados do
Google Cloud de origem não confirmada fazia (veja `recursos/acervo-referencias.json`). Confira nomes de
serviços e preços em https://cloud.google.com/docs.

## 0. Pré-voo obrigatório

1. `gcloud auth list` e `gcloud config get-value project`: conta e projeto certos?
2. `gcloud auth application-default login` se for usar bibliotecas no computador.
3. **Rótulos** (`labels`) em tudo que criar (`projeto`, `dono`, `ambiente`) — sem isso ninguém sabe quem paga o quê.
4. Alerta de orçamento no Billing antes de rodar consulta grande.

## 1. BigQuery sem conta surpresa

- O BigQuery cobra (no modo sob demanda) pelos **bytes lidos**. Antes de rodar, veja a estimativa no editor ou
  `bq query --dry_run`.
- Nunca `SELECT *` em tabela grande: escolha as colunas. `LIMIT` não reduz bytes lidos.
- **Particione** por data e **clusterize** pelas colunas mais filtradas; filtre sempre pela partição.
- Use `maximum_bytes_billed` em consultas automáticas como trava.
- Junções: a tabela maior primeiro; pré-agregue antes de juntar; evite `JOIN` que multiplica linhas sem querer.
- **BigFrames** (pandas no BigQuery): `import bigframes.pandas as bpd; df = bpd.read_gbq("projeto.dataset.tabela")` —
  o processamento acontece no BigQuery, não no notebook.
- **ML e IA no BigQuery**: `CREATE MODEL` para regressão/classificação/previsão de séries; funções de IA generativa
  (como `ML.GENERATE_TEXT`/`AI.GENERATE`) chamam modelos sobre as linhas. Teste em 100 linhas antes de rodar em milhões: cobra por chamada.
- **Grafos**: para relações (quem indica quem, fraude), defina o grafo de propriedades sobre tabelas existentes e consulte com GQL.
- **Transferências** (Data Transfer Service): importa de Google Ads, YouTube, S3 e outros em horário fixo. Liste as
  configurações existentes antes de criar outra igual.

## 2. Pipelines

| Necessidade | Ferramenta |
|---|---|
| transformações SQL versionadas dentro do BigQuery | Dataform ou dbt |
| processamento em fluxo ou lote de alto volume | Dataflow (Apache Beam) |
| Spark já existente | Dataproc / Spark sem servidor |
| orquestrar várias etapas com dependências e horário | Composer (Airflow gerenciado) ou Workflows |

- **Dataform/dbt**: uma tabela por arquivo, testes de unicidade e não nulo nas chaves, modelos incrementais para tabelas grandes.
  Limpeza automática: padronize tipos, datas e textos em uma camada "staging" antes das regras de negócio.
- **Airflow**: DAGs idempotentes (rodar duas vezes dá o mesmo resultado), sem lógica pesada no topo do arquivo,
  `retries` configurado, segredos no Secret Manager. Ao migrar de versão do Airflow, rode o verificador de
  compatibilidade e troque operadores obsoletos.
- Problemas no Composer: veja logs da tarefa, depois do agendador; DAG que não aparece costuma ser erro de import.

## 3. Cloud Storage com segurança

- **Acesso uniforme no bucket** e prevenção de acesso público ligados.
- Nada de `allUsers` sem uma razão escrita. Para compartilhar, URL assinada com validade curta.
- Versionamento e regras de ciclo de vida (mover para classe mais barata, apagar versões antigas).
- Revisão periódica: buckets públicos, contas de serviço com papel amplo demais, chaves de conta de serviço antigas.

## 4. Organização e catálogo

- Descubra o que existe antes de criar: Dataplex/Data Catalog lista datasets, tabelas e donos.
- Lakehouse com Iceberg: federe o catálogo para consultar tabelas externas sem copiar.
- **Mapeamento de esquema**: documente cada coluna de origem → destino, tipo, regra e exemplo. Uma tabela simples em Markdown basta.

## 5. Notebooks e Python

- Ambiente isolado (`venv` ou `uv`), dependências fixadas em `requirements.txt`/`pyproject.toml`.
- Notebook para explorar; código que vira rotina sai do notebook para um script testado.
- Boas práticas de ML: separe treino/validação/teste antes de olhar os dados, guarde a semente, registre métricas e versão do dado.
