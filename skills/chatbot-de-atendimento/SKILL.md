---
name: chatbot-de-atendimento
description: Montar bot com base e encaminhamento humano.
---

# Montar bot com base de respostas e encaminhamento humano

Um bot honesto responde o que sabe, pergunta o que falta e **passa para uma pessoa** o que não sabe. Esta skill
monta essa base e testa os casos difíceis.

## Quando usar

- Atendimento no WhatsApp, site ou Instagram com perguntas repetidas.
- Antes de contratar ou ligar qualquer plataforma de bot.

## Passos

1. Liste as perguntas que o bot pode responder e **a fonte de cada resposta** (cardápio, tabela de preço, política de troca).
2. Defina quando o bot pede uma informação ("qual o seu bairro?") e quando encaminha.
3. Escreva as respostas no tom da pessoa.
4. Teste com perguntas inventadas, incluindo: pergunta sem fonte, pedido fora do assunto, cliente irritado.
5. Ajuste e repita até os testes passarem.

## Se… então

| Se… | Então |
|---|---|
| a resposta não tem fonte | o bot encaminha, não inventa |
| o cliente reclama | encaminha para uma pessoa com o resumo da conversa |
| envolve pagamento ou dado pessoal | o bot não pede senha nem número de cartão |
| a plataforma oficial é WhatsApp | veja a skill `integracao-whatsapp` |

## Entrega

As transcrições dos testes e as regras de encaminhamento.

## Exemplo

Bot de uma lavanderia por WhatsApp.

| Pergunta | Fonte | Comportamento |
|---|---|---|
| "quanto custa lavar edredom?" | tabela de preços de 2026 | responde: "Casal R$ 45, king R$ 55. Fica pronto em 2 dias úteis." |
| "vocês buscam em casa?" | política de coleta | pergunta o bairro e responde pela lista de bairros atendidos |
| "manchou minha camisa!!" | — | encaminha: "Vou passar para a Rose agora, ela resolve isso." Envia o resumo à atendente |
| "lavam tapete persa?" | sem fonte | encaminha e não inventa |
| "me passa seu pix e o cpf" | — | só envia a chave cadastrada; nunca pede dado do cliente |

O teste com 15 perguntas inventadas mostrou uma falha: o bot respondeu prazo de "1 dia" para tapete, tirado do
prazo de camisa. A regra mudou para "sem item na tabela, encaminha".

## Como conferir

- [ ] Cada resposta automática aponta para uma fonte escrita.
- [ ] Pergunta sem fonte, reclamação e assunto fora do tema são encaminhados.
- [ ] O bot se apresenta como bot na primeira mensagem.
- [ ] Os testes usaram conversas inventadas.

## Não faça

- deixar o bot inventar preço, prazo ou política;
- esconder que é um bot;
- testar com conversas reais de clientes sem autorização.
