---
name: integracao-whatsapp
description: Conectar um projeto ao WhatsApp oficial (WhatsApp Cloud API da Meta) para enviar e receber mensagens, do cadastro na Meta até o webhook em produção, com o que a pessoa precisa ter (conta, número, CNPJ, verificação) em cada etapa.
---

# Integração com o WhatsApp oficial (Cloud API)

> As telas da Meta mudam com frequência. Os nomes de menus abaixo valem para o fim de 2026.
> Se algo não bater, procure o equivalente em https://developers.facebook.com/docs/whatsapp/cloud-api
> e **avise a pessoa** de que a tela mudou, em vez de inventar um caminho.

## 1. Primeiro, descubra o que a pessoa precisa de verdade

Faça estas perguntas, uma por vez, antes de qualquer cadastro:

1. **"Você quer responder clientes, ou o sistema vai mandar mensagens sozinho?"**
   - Se for só responder e ter catálogo, então o **app WhatsApp Business** (grátis, no celular) basta. Pare aqui.
   - Se for automático (confirmação de pedido, lembrete, chatbot, integração com site ou CRM), siga para a API.
2. **"Quantas mensagens por dia, mais ou menos?"**
   - Até dezenas por dia: o número de teste da Meta e uma conta não verificada servem para aprender.
   - Centenas ou mais: vai precisar de **verificação da empresa** (CNPJ ajuda muito).
3. **"Você tem um número de telefone que NÃO está em uso no WhatsApp?"**
   - O número da API sai do app comum. Se a pessoa só tem um número, sugira um chip novo ou um número fixo que receba SMS ou ligação.

## 2. O que a pessoa precisa ter

| Item | Obrigatório? | Observação |
|---|---|---|
| Conta pessoal no Facebook | sim | serve para entrar no painel da Meta; não aparece para os clientes |
| Portfólio empresarial (Meta Business) | sim | criado em business.facebook.com; nome e e-mail comercial |
| Número de telefone dedicado | sim (para produção) | precisa receber SMS ou ligação para o código de verificação |
| Site ou página com política de privacidade | sim (para publicar o app) | uma página simples no GitHub Pages serve |
| CNPJ e documento da empresa | não para testar; sim para escalar | a verificação da empresa aumenta limites e libera o selo |
| Cartão de crédito | só ao passar da cota gratuita | mensagens de modelo (template) são cobradas por mensagem |
| Servidor com HTTPS público | sim para receber mensagens | webhook; para testar, use Cloudflare Tunnel ou ngrok |

## 3. Passo a passo

### Etapa A — Criar o app (15 minutos)
1. Entre em https://developers.facebook.com → **Meus apps** → **Criar app**.
2. Caso de uso: **"Conectar-se com clientes pelo WhatsApp"** (ou tipo **Empresa**, em telas antigas).
3. Associe ao portfólio empresarial da pessoa.
4. No app, abra **WhatsApp → Configuração da API**. A Meta entrega:
   - um **número de teste** gratuito;
   - um **token temporário** (vale cerca de 24 h);
   - o **Phone number ID** e o **WhatsApp Business Account ID**.
5. Cadastre até 5 números de destino para teste (o da própria pessoa) e envie a mensagem de exemplo `hello_world`.

**Prova de que funcionou:** a mensagem chegou no celular da pessoa. Não siga sem isto.

### Etapa B — Mandar mensagem pelo código
```bash
curl -X POST "https://graph.facebook.com/v23.0/<PHONE_NUMBER_ID>/messages" \
  -H "Authorization: Bearer $WHATSAPP_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"messaging_product":"whatsapp","to":"55DDDNUMERO","type":"template",
       "template":{"name":"hello_world","language":{"code":"en_US"}}}'
```
- Use a versão da Graph API mostrada no painel. A `v23.0` é só um exemplo.
- O token fica em `.env` (fora do Git), nunca no código e nunca no chat.

### Etapa C — Receber mensagens (webhook)
1. Crie uma rota `GET /webhook` que responde o `hub.challenge` quando o `hub.verify_token` confere.
2. Crie `POST /webhook` que recebe as mensagens e responde **200 rápido**; processe depois (fila).
3. No painel: **WhatsApp → Configuração → Webhook**. Informe a URL HTTPS e o token de verificação e assine o campo `messages`.
4. Para testar no PC: `cloudflared tunnel --url http://localhost:3000` gera uma URL HTTPS temporária.
5. **Valide a assinatura** `X-Hub-Signature-256` com o App Secret. Sem isso, qualquer um pode fingir ser a Meta.

### Etapa D — Token permanente
O token temporário expira. Para produção:
1. business.facebook.com → **Configurações do negócio → Usuários do sistema → Adicionar** (perfil administrador).
2. **Atribuir ativos**: o app e a conta do WhatsApp.
3. **Gerar token** com as permissões `whatsapp_business_messaging` e `whatsapp_business_management`.
4. Guarde num gerenciador de segredos. Se vazar, revogue no mesmo lugar.

### Etapa E — Número próprio e nome de exibição
1. **WhatsApp → Configuração da API → Adicionar número de telefone**.
2. Informe o nome de exibição, que precisa ter relação com a marca, e o código recebido por SMS ou ligação.
3. O nome passa por aprovação. Recusas comuns: nome genérico ("Loja") ou diferente do site.

### Etapa F — Modelos de mensagem (templates)
- **Dentro de 24 h** depois que o cliente escreveu: dá para responder com texto livre (mensagem de serviço).
- **Fora dessa janela** ou para iniciar a conversa: só com **modelo aprovado**.
- Categorias: **utilidade** (pedido, entrega), **autenticação** (código) e **marketing** (promoção, a mais cara e a mais restrita).
- Escreva o modelo com variáveis `{{1}}` e um exemplo real. Modelos vagos ou com cara de spam são recusados.

### Etapa G — Verificação da empresa e limites
- **Central de Segurança** do portfólio → **Iniciar verificação**: CNPJ, razão social, endereço e telefone que batam com o cartão CNPJ.
- Sem verificação, o número começa com um limite baixo de conversas iniciadas pela empresa por dia. O limite sobe conforme a qualidade (poucos bloqueios e denúncias).

## 4. Custos (confira sempre a tabela oficial)
- Responder clientes dentro da janela de 24 h costuma ser gratuito.
- Modelos são cobrados **por mensagem entregue**, com preço por categoria e por país do destinatário.
- Tabela: https://developers.facebook.com/docs/whatsapp/pricing
- Configure um **limite de gasto** e um alerta antes de qualquer envio em massa.

## 5. Erros comuns

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `(#131030) Recipient phone number not in allowed list` | número de teste só envia para os 5 números cadastrados | cadastre o destino ou use número próprio |
| `(#132001) Template name does not exist` | nome ou idioma do modelo errado | confira o nome exato e o código de idioma (`pt_BR`) |
| Mensagem não chega e não dá erro | fora da janela de 24 h com texto livre | use um modelo aprovado |
| Webhook não verifica | rota GET não devolve o `hub.challenge` puro | responda só o valor, com status 200 |
| Token parou de funcionar | token temporário expirou | gere o token de usuário do sistema (Etapa D) |
| Número foi bloqueado | muitas denúncias ou mensagens não solicitadas | só envie para quem pediu (opt-in registrado) |

## 6. Não faça

- **Não use APIs não oficiais** (bibliotecas que simulam o WhatsApp Web) em produção: violam os termos e o número pode ser banido. Se a pessoa insistir, explique o risco e registre a decisão dela.
- Não envie mensagens a quem não pediu. Guarde a prova do opt-in (data e onde a pessoa aceitou).
- Não peça para a pessoa colar o token no chat. Oriente a colocar no `.env`.

## 7. Entrega mínima verificável
1. Mensagem de modelo enviada pelo código e recebida no celular.
2. Mensagem do celular recebida pelo webhook e registrada em log (sem dados sensíveis).
3. `.env.example` com os nomes das variáveis (sem valores) e `.env` no `.gitignore`.
4. Anotar em `PASSAGEM.md`: IDs usados (não os tokens), estado da verificação e limites atuais.
