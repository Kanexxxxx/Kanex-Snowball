---
name: pagamento-em-sandbox
description: Implementar e validar fluxos de pagamento, PIX, checkout e assinaturas estritamente em ambiente sandbox antes de qualquer ativação em produção.
---

# Pagamentos, PIX e assinaturas em modo Sandbox

## Quando usar
- Em qualquer e-commerce, sistema de agendamento com entrada PIX, SaaS ou bot de assinaturas (Asaas, Stripe, Mercado Pago, etc.).

## Guardrails arquiteturais obrigatórios
1. **Sandbox por padrão:** chaves e URLs base devem apontar exclusivamente para ambiente de homologação/sandbox até revisão explícita e autorização humana.
2. **Nenhuma chave no repositório:** credenciais ficam exclusivamente em variáveis de ambiente locais (`.env` listado no `.gitignore`) e nunca são impressas em logs ou enviadas a agentes de revisão.
3. **Bloqueio de cobrança real acidental:** adicione trava explícita no código impedindo cobrança real em ambiente local/dev sem flag e confirmação explícita do proprietário.
4. **Checklist de validação em sandbox:**
   - `/health` respondendo HTTP 200 sem chaves de produção.
   - Criação de cobrança/PIX teste, simulação de aprovação, simulação de recusa/expiração e simulação de webhook duplicado (idempotência).
   - Verificação de estorno/cancelamento e revogação de acesso quando o plano expira.

## Proibição
- Nunca executar cobrança real ou criar conta financeira/bancária em nome do usuário sem autorização expressa.
