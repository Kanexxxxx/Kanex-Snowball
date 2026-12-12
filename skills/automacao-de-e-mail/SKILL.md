---
name: automacao-de-e-mail
description: Preparar fluxo de e-mail com simulação local.
---

# Preparar fluxo de e-mail com simulação local

E-mail automático mal feito vira spam, envio duplicado ou dado vazado. Esta skill monta o fluxo e **simula tudo
localmente** antes de qualquer envio real.

## Quando usar

- Confirmação de pedido, lembrete, boas-vindas, resposta automática.
- Antes de ligar qualquer serviço de envio.

## Passos

| Defina | Exemplo |
|---|---|
| Gatilho | "pedido confirmado", "cadastro novo" |
| Dados mínimos | só o que o texto usa: primeiro nome, número do pedido |
| Texto | no tom da pessoa, com assunto curto |
| Duplicação | o mesmo gatilho duas vezes envia um e-mail só |
| Saída | link ou instrução para parar de receber |

Depois, simule com endereços fictícios (ex.: `cliente1@exemplo.test`) e grave em arquivo o que **seria** enviado.

## Se… então

| Se… | Então |
|---|---|
| o e-mail é de marketing | precisa de consentimento e opção de saída visível |
| o serviço de envio pede cartão | pare e peça autorização |
| a simulação mostra envio duplicado | corrija antes de ligar |
| há dados sensíveis no texto | tire do e-mail; mande um link para área segura |

## Entrega

Amostra dos rascunhos e o log da simulação, sem dados reais. O envio real precisa de autorização separada.

## Não faça

- testar com e-mails de clientes de verdade;
- mandar para listas compradas;
- guardar senha do e-mail no projeto.
