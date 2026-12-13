---
name: integrar-api-de-terceiros
description: Integrar um sistema com APIs de terceiros (pagamento, mensagem, frete, ERP, redes sociais, IA) de forma robusta — autenticação com chave ou OAuth, segredos, limites de requisição, repetição com espera, idempotência, webhooks verificados, paginação, tratamento de erro, logs e testes com ambiente de sandbox. Use quando o projeto precisar conversar com um serviço externo.
---

# Integrar API de terceiros

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que uma skill de integração de APIs de origem não
confirmada fazia (veja `recursos/acervo-referencias.json`). Para serviços específicos, procure antes no catálogo
(`snowball search "<serviço>"`): Meta, WhatsApp, Google, AWS e pagamentos têm skills próprias.

## 1. Antes de codar

- Leia a documentação **oficial e atual** do serviço; nada de endpoint de memória.
- Descubra: autenticação, limites (requisições por minuto), ambiente de teste (sandbox), custo por chamada,
  formato de erro, e se há SDK oficial mantido (prefira-o a escrever o cliente do zero).
- Pergunte à pessoa se a conta é dela ou de cliente e quem aprova custos.

## 2. Autenticação e segredos

- Chave de API em variável de ambiente ou gerenciador de segredos; `.env` no `.gitignore`; nunca no front-end.
- OAuth: guarde o *refresh token* cifrado, renove antes de expirar, peça só os escopos necessários.
- Uma chave por ambiente (teste, produção) e por sistema; troque se vazar e revogue a antiga.
- Chamadas que exigem segredo passam pelo seu servidor; o navegador nunca vê a chave.

## 3. Chamadas resilientes

- **Timeout** em toda chamada (5 a 30 s conforme o serviço).
- **Repetição com espera exponencial e variação aleatória** só para erros temporários (429, 5xx, rede);
  nunca para 400/401/403/404. Respeite o cabeçalho `Retry-After`.
- **Idempotência** em operações que cobram ou criam (pagamento, pedido): envie uma chave única por operação para
  que repetir não duplique.
- **Paginação**: siga o cursor até o fim; não suponha que a primeira página é tudo.
- **Limites**: fila ou controle de taxa do seu lado para não estourar e ser bloqueado.

## 4. Webhooks

- **Verifique a assinatura** de cada chamada (HMAC com o segredo do webhook) antes de confiar no conteúdo.
- Responda 2xx rápido e processe em segundo plano; o serviço reenvia se você demorar.
- Trate eventos repetidos e fora de ordem (guarde o id do evento processado).
- Em desenvolvimento, use o túnel/CLI do próprio serviço ou uma ferramenta de túnel para receber no computador.

## 5. Erros e registros

- Traduza o erro do serviço para uma mensagem que a pessoa entende ("o pagamento foi recusado pelo banco").
- Registre requisição e resposta **sem** dados sensíveis (mascare token, cartão, CPF, e-mail).
- Alerta quando a taxa de erro subir; não descubra pela reclamação do cliente.

## 6. Testes

- Sandbox do serviço para o fluxo real ponta a ponta.
- Testes automatizados com respostas gravadas ou simuladas (incluindo erros 429 e 500).
- Antes de ir para produção: troque as chaves, confira URLs de webhook e faça uma operação real pequena acompanhada.
