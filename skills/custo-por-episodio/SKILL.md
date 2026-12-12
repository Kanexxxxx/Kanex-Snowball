---
name: custo-por-episodio
description: Planejar e acompanhar tentativas pagas.
---

# Planejar e acompanhar gastos com geração paga

Geradores pagos consomem crédito também nas tentativas rejeitadas. Esta skill define **um teto antes de
começar** e registra cada tentativa, para não ter surpresa.

## Quando usar

- Ao usar geradores de imagem, vídeo ou voz que cobram por uso.

## Passos

1. Confirme o teto com a pessoa (em reais ou créditos).
2. Estime: número de cenas × custo por geração + reserva para refazer (pelo menos 50%).
3. Registre **cada tentativa**, inclusive as reprovadas:
   `python3 ferramentas/fruta_creditos.py registrar --ep <ep> --cena <n> --tipo video --ferramenta <nome> --resultado REPROVADO --causa "<motivo>"`
4. Consulte o resumo: `python3 ferramentas/fruta_creditos.py resumo --ep <ep>`.
5. Pare ao chegar no teto.

## Se… então

| Se… | Então |
|---|---|
| não se sabe o preço por geração | registre tentativas e segundos e deixe o custo como desconhecido |
| muitas tentativas reprovadas pelo mesmo motivo | pare e ajuste o prompt antes de gastar mais |
| o teto acabou antes do fim | mostre o que falta e peça decisão |

## Entrega

Estimativa, consumo observado e saldo declarado pela pessoa. Salve o caminho na passagem do episódio.

## Não faça

- passar do teto sem autorização;
- esconder tentativas rejeitadas;
- comprar créditos pela pessoa.
