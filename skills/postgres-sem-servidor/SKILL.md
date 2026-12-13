---
name: postgres-sem-servidor
description: Usar Postgres gerenciado e sem servidor (Neon, Supabase, Firebase Data Connect e similares) com custo baixo — banco temporário para testar, branches de banco para prévias e testes, conexão com pool, redução de transferência de dados (egress) e consultas que não puxam mais do que precisam. Use quando o projeto tiver um Postgres na nuvem ou a conta de dados estiver alta.
---

# Postgres sem servidor

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que algumas skills de origem não confirmada
faziam (veja `recursos/acervo-referencias.json`). O catálogo também tem skills oficiais da Neon e do Firebase
com licença aberta (`snowball search neon`).

## 1. Banco para testar em minutos

- Para experimentar, use um banco temporário ou o plano grátis: crie, teste, apague. Alguns provedores oferecem
  bancos "reivindicáveis" que expiram se ninguém assumir — ótimos para protótipo; avise que somem.
- A string de conexão é segredo: vai para `.env` (no `.gitignore`), nunca para a conversa nem para o código.

## 2. Branches de banco

- Uma branch é uma cópia instantânea do banco (estrutura e dados) que só cobra pelo que muda.
- Use para: prévia de cada pull request, testar migração antes de rodar em produção, depurar com dados reais sem risco.
- Fluxo: criar branch a partir da principal → rodar migração na branch → testar → aplicar na principal → apagar a branch.
- Dados pessoais em branch de teste continuam sendo dados pessoais: mascare ou restrinja o acesso.

## 3. Conexões

- Serverless abre muitas conexões curtas: use a **URL com pool** (PgBouncer) para a aplicação e a URL direta só para migrações.
- Em funções na borda, use o driver HTTP/WebSocket do provedor quando existir.
- Banco que "dorme" quando parado acorda em alguns segundos na primeira consulta; avise se a primeira requisição for lenta.

## 4. Gastar menos com transferência (egress)

Egress é o dado que sai do banco para a aplicação. Ele cresce quando:
- consulta traz colunas que ninguém usa (`SELECT *`) — escolha as colunas;
- lista sem paginação — pagine com `LIMIT` e cursor (`WHERE id > $ultimo`);
- a mesma consulta roda em toda requisição — coloque cache (na borda, em memória, ou `revalidate` do framework);
- colunas grandes (JSON, texto longo, imagem em base64) vêm junto — mova arquivos para armazenamento de objetos e guarde só o link;
- aplicação e banco estão em regiões diferentes — coloque na mesma região.
Ative `pg_stat_statements` e olhe as consultas que mais trazem linhas.

## 5. Firebase Data Connect

Define o esquema e as consultas em GraphQL e gera SDK tipado sobre um Postgres (Cloud SQL). Bom para quem já está
no Firebase. Defina regras de acesso em cada operação (`@auth`) — nada público por padrão.

## 6. Básico que evita dor

- Migrações versionadas no repositório (Prisma, Drizzle, migrações SQL), nunca alteração manual em produção.
- Índice nas colunas de filtro e junção; confira com `EXPLAIN ANALYZE`.
- Backup/restauração pontual ligado e testado uma vez.
- Row Level Security quando o navegador fala direto com o banco (Supabase).
