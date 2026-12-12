---
name: integracao-mercado-pago
description: Receber pagamentos (Pix, cartão, boleto) num site, loja ou app pelo Mercado Pago, do link de pagamento sem código até o Checkout Pro e a API com webhook, com credenciais de teste, contas de teste e cuidados para não liberar pedido sem pagamento confirmado.
---

# Receber pagamentos com Mercado Pago

> Taxas, prazos de liberação e telas mudam. Confira em https://www.mercadopago.com.br/developers e na página
> de tarifas antes de prometer qualquer valor à pessoa.

## 1. Pergunte antes

1. **"Quantos pedidos você espera por semana no começo?"**
   - Poucos (até uns 20) → **link de pagamento** ou **QR Pix** gerado no app. Sem código, pronto hoje.
   - Muitos, ou o pedido precisa mudar de status sozinho → **Checkout Pro** ou API (seção 4).
2. **"Você vende como pessoa física (CPF) ou tem CNPJ (MEI incluso)?"** Os dois funcionam; o CNPJ ajuda nos limites e na nota fiscal.
3. **"O que acontece depois que a pessoa paga?"** Exemplos: mandar um arquivo, liberar acesso ou avisar a cozinha. Isso define o webhook.

## 2. O que a pessoa precisa ter

| Item | Observação |
|---|---|
| Conta Mercado Pago verificada | documento com foto e selfie no app |
| Conta bancária no mesmo CPF ou CNPJ | para sacar |
| Site com HTTPS | só para Checkout Pro ou API |
| Política de trocas e devolução | obrigatória pelo Código de Defesa do Consumidor em venda online |
| Servidor ou função para o webhook | Vercel, Netlify Functions, Cloudflare Workers ou um back-end próprio |

## 3. Sem código: comece por aqui
- **Link de pagamento:** app → Cobrar → Link de pagamento. Defina o valor e o nome do produto e mande no WhatsApp ou no Instagram.
- **Pix QR:** app → Cobrar → Pix. Para valor fixo, imprima o QR na loja física.
- Registre os pedidos numa planilha. Quando a planilha começar a doer, passe para a seção 4.

## 4. Com código

### Etapa A — Credenciais
1. https://www.mercadopago.com.br/developers → **Suas integrações → Criar aplicação**.
2. Escolha o produto (Checkout Pro ou Checkout Transparente/API de Pagamentos).
3. Copie as **credenciais de teste** (`TEST-...`) e as de **produção** (`APP_USR-...`) para o `.env`:
   - `MP_PUBLIC_KEY`: pode ir para o front-end;
   - `MP_ACCESS_TOKEN`: **somente no servidor**, nunca no navegador, no Git ou no chat.

### Etapa B — Contas de teste
- Em **Contas de teste**, crie um vendedor e um comprador. Use os cartões de teste da documentação.
- **Prova:** um pagamento aprovado e um recusado em modo de teste, antes de qualquer coisa real.

### Etapa C — Checkout Pro (mais simples)
1. No servidor: `POST https://api.mercadopago.com/checkout/preferences` com `items`, `back_urls`, `notification_url` e `external_reference` (o ID do seu pedido).
2. Redirecione o cliente para o `init_point` devolvido.
3. O Mercado Pago cuida do Pix, do cartão e do boleto. Você não toca em dado de cartão.

### Etapa D — Webhook (a parte que mais dá problema)
1. Configure a URL em **Suas integrações → Webhooks**, assinando o evento `payment`.
2. Ao receber a notificação, **não confie no corpo**: pegue o `id` e consulte `GET /v1/payments/<id>` com o seu token.
3. Libere o pedido **só** se `status == "approved"` e o `external_reference` e o valor baterem com o pedido.
4. Valide a assinatura `x-signature` com a chave secreta do webhook.
5. Responda 200 rápido. O Mercado Pago reenvia; trate o mesmo pagamento duas vezes sem duplicar o pedido (idempotência).

### Etapa E — Ir para produção
- Troque para as credenciais `APP_USR-...`.
- Faça uma compra real de valor baixo e estorne em seguida.
- Confira se o webhook de produção está assinado (é uma configuração separada da de teste).

## 5. Status que importam

| Status | O que fazer |
|---|---|
| `approved` | liberar o pedido |
| `pending` / `in_process` | aguardar (Pix ainda não pago, boleto, análise) |
| `rejected` | oferecer outro meio |
| `refunded` / `charged_back` | bloquear o acesso e investigar |

## 6. Erros comuns

| Sintoma | Causa | O que fazer |
|---|---|---|
| `401 invalid access token` | token de teste com conta real, ou o contrário | use o par certo de credenciais |
| Webhook nunca chega | URL sem HTTPS, `localhost` ou evento não assinado | use um túnel (cloudflared) para testar localmente |
| Pedido liberado sem pagar | confiou no `back_url` de sucesso | libere só pelo webhook mais a consulta da Etapa D |
| Pedido duplicado | webhook reenviado | guarde os IDs de pagamento já processados |

## 7. Não faça
- Não guarde número de cartão. Para isso existe o Checkout Pro ou o tokenizador oficial.
- Não exponha o Access Token no JavaScript do site.
- Não prometa prazo de liberação do dinheiro sem conferir a tabela atual.

## 8. Entrega mínima verificável
1. Um pagamento aprovado em teste muda o pedido para "pago" sozinho.
2. Um pagamento recusado não libera nada.
3. Uma compra real de baixo valor feita e estornada.
4. `PASSAGEM.md` com o modo atual (teste ou produção), a URL do webhook e onde estão as credenciais (só o local, nunca o valor).
