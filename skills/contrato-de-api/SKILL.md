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
