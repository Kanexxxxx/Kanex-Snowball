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

Depois, simule com endereços fictícios (ex.: `cliente1@example.com`) e grave em arquivo o que **seria** enviado.

## Se… então

| Se… | Então |
|---|---|
| o e-mail é de marketing | precisa de consentimento e opção de saída visível |
| o serviço de envio pede cartão | pare e peça autorização |
| a simulação mostra envio duplicado | corrija antes de ligar |
| há dados sensíveis no texto | tire do e-mail; mande um link para área segura |

## Entrega

Amostra dos rascunhos e o log da simulação, sem dados reais. O envio real precisa de autorização separada.

## Exemplo de simulação (Python, só biblioteca padrão)

```python
import json, pathlib

ENVIADOS = pathlib.Path("simulacao-envios.jsonl")
ja_enviados = set()

def ao_confirmar_pedido(pedido):
    chave = f"confirmacao:{pedido['numero']}"        # mesmo gatilho, mesma chave
    if chave in ja_enviados:
        return "duplicado, ignorado"
    ja_enviados.add(chave)
    email = {
        "para": pedido["email"],
        "assunto": f"Pedido {pedido['numero']} confirmado",
        "texto": f"Oi, {pedido['primeiro_nome']}! Seu pedido sai amanhã. "
                 "Para parar de receber avisos, responda SAIR.",
    }
    with ENVIADOS.open("a", encoding="utf-8") as f:   # grava o que SERIA enviado
        f.write(json.dumps(email, ensure_ascii=False) + "\n")
    return "simulado"

p = {"numero": 1042, "email": "cliente1@example.com", "primeiro_nome": "Ana"}
print(ao_confirmar_pedido(p), ao_confirmar_pedido(p))   # simulado duplicado, ignorado
```

Numa aplicação real, a chave fica no banco, não na memória, para valer também depois de reiniciar.

## Como conferir

- [ ] Disparar o mesmo gatilho duas vezes gera um e-mail só no log.
- [ ] Todos os endereços usam `example.com`, domínio reservado para exemplos.
- [ ] O texto só usa os dados mínimos combinados.
- [ ] Existe forma de parar de receber, e ela foi testada.

## Não faça

- testar com e-mails de clientes de verdade;
- mandar para listas compradas;
- guardar senha do e-mail no projeto.
