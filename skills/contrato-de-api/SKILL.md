---
name: contrato-de-api
description: Definir e testar contratos de API (rotas, schemas, autenticação, limites, idempotência e erros) antes de acoplar clientes ou integrações.
---

# Contrato e validação de API

## Quando usar
- Ao criar backends REST/HTTP, webhooks de pagamento, pontes entre serviços ou automações integradas.

## Procedimento
1. **Especifique antes de codar:** método HTTP, rota, autenticação exigida, payload de entrada, schema de resposta de sucesso e códigos de erro (`400`, `401`, `403`, `404`, `409`, `422`, `429`, `500`).
2. **Atenção a armadilhas reais:**
   - Rotas `DELETE` não devem exigir corpo obrigatório inesperado (clientes HTTP frequentemente omitem body em `DELETE`).
   - Webhooks de pagamento/assinatura precisam validar assinatura criptográfica, ser idempotentes e responder rapidamente.
   - Sempre incluir endpoint `/health` verificável sem expor segredos ou stack traces internos.
3. **Testes obrigatórios:** valide ao menos 1 caminho feliz + entradas inválidas/malformadas + tentativa sem autenticação + limite de taxa/tamanho de payload.

## Entrega
- Contrato atualizado (`contrato-api.yaml` ou equivalente) + testes automatizados cobrindo contratos e erros.

## Exemplo de contrato

Agenda de um estúdio de tatuagem: a rota que cria um horário.

```yaml
POST /horarios
autenticacao: sessão do cliente (cookie), obrigatória
entrada:
  artista_id: inteiro, obrigatório
  inicio: data e hora ISO 8601 com fuso, obrigatório
  duracao_min: inteiro, 30 a 480
  chave_idempotencia: texto, obrigatório (cabeçalho Idempotency-Key)
respostas:
  201: { id, artista_id, inicio, fim, estado: "reservado" }
  400: corpo que não é JSON ou campo com tipo errado
  401: sem sessão
  409: o horário cruza com outro do mesmo artista
  422: fora do expediente ou duracao_min fora da faixa
  429: mais de 10 tentativas por minuto
```

A mesma `chave_idempotencia` enviada duas vezes devolve o mesmo `201`, com o mesmo `id`, e não cria outro horário.

## Se… então

| Se… | Então |
|---|---|
| dois clientes pedem o mesmo horário ao mesmo tempo | a checagem e a gravação ficam numa transação só; um recebe 409 |
| o cliente manda a hora sem fuso | 400, sem adivinhar o fuso |
| o erro de servidor mostraria o caminho do arquivo ou o SQL | a resposta só diz "erro interno" e um código de rastreio |
| a integração é de terceiros | escreva também o contrato do que ela devolve e teste com a resposta gravada |

## Como conferir

- [ ] Para cada código de erro listado existe um teste que o provoca.
- [ ] A mesma chave enviada duas vezes cria um registro só.
- [ ] Sem sessão a resposta é 401, nunca 500.
- [ ] O `/health` responde sem expor versão de banco, chaves ou caminhos.

## Não faça

- mudar o formato de uma resposta sem atualizar o contrato e avisar quem usa;
- devolver 200 com `{"erro": ...}` dentro;
- testar só o caminho feliz.
