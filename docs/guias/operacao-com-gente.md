# Operação com gente

> Para a IA: muitos projetos parecem software e na verdade são **operação**: alguém precisa responder cliente,
> resolver atraso, decidir disputa, conferir documento. Esse custo entra na conta desde o primeiro dia
> ([preço e conta](preco-e-conta.md)). Faça a pergunta-portão abaixo antes de desenhar telas.

---

## A pergunta-portão

> **"Quem atende às 3 da manhã de um sábado, quando algo dá errado?"**

Se a resposta for "ninguém", o projeto precisa funcionar sem atendimento nesse horário (prazo de resposta escrito,
mensagem automática honesta, nada que dependa de decisão humana na hora). Se for "eu", calcule quantas noites a
pessoa aguenta.

---

## 1. Desenhe o atendimento antes das telas

| Pergunta | Exemplo de resposta |
|---|---|
| Quais problemas vão acontecer? | atraso, item faltando, cliente mudou de ideia, pagamento recusado, fraude |
| Quem resolve cada um? | a dona resolve atraso; o parceiro de pagamento resolve estorno |
| Em quanto tempo? (prazo de resposta) | até 2 horas em dia útil, até 12 horas no fim de semana |
| Por qual canal? | WhatsApp comercial, com mensagens prontas |
| Quanto tempo leva cada caso? | 6 minutos em média |
| Quantos casos por dia, com 10, 100 e 1.000 clientes? | 1, 8, 70 |

**Dimensione:** casos por dia × minutos por caso ÷ minutos de trabalho por pessoa = pessoas necessárias. Num teste
de plataforma de frete, a simulação mostrou que uma pessoa na central aguentava cerca de 40 viagens por dia. O
gargalo era gente, não software, e ele apareceu antes de qualquer cliente.

---

## 2. Fila e prioridade

- Tudo que precisa de decisão humana entra numa fila única, com data e prazo.
- O que envolve dinheiro ou segurança passa na frente.
- Nada fica "esquecido": casos sem resposta além do prazo aparecem em destaque.
- A pessoa registra a decisão e o motivo (vira histórico e evita repetir a discussão).

---

## 3. Disputa e fraude

- Escreva antes quais provas valem (foto da entrega, comprovante, conversa).
- Defina quem decide e em quanto tempo.
- Separe "erro honesto" de "padrão suspeito" (mesmo cliente pedindo estorno pela terceira vez).
- Dinheiro em disputa fica retido pelo parceiro de pagamento, não pela pessoa
  ([riscos por tipo de negócio](riscos-por-tipo-de-negocio.md)).

---

## 4. Comece à mão

Antes de automatizar, atenda os primeiros casos manualmente, com planilha e mensagens prontas. Só automatize o
que se repetiu e cujo jeito certo de resolver já está claro. Automatizar um processo que ninguém entende só faz
o erro acontecer mais rápido.

---

## 5. O que registrar

- `PASSAGEM.md`: prazos de resposta, quem atende, roteiro "se der errado".
- `.agente-local/custos.md`: custo de atendimento por mês.
