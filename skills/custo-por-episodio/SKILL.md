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

## Exemplo

Episódio 3 de uma série de animação com 8 cenas. O teto declarado pela pessoa é de 400 créditos.

| Conta | Valor |
|---|---|
| 8 cenas × 25 créditos por clipe | 200 |
| reserva para refazer (50%) | 100 |
| estimativa | 300, abaixo do teto |

Consumo observado:

| Cena | Tentativas | Reprovadas (causa) | Créditos |
|---|---|---|---|
| 1 | 1 | — | 25 |
| 2 | 4 | 3 (a personagem trocou de roupa) | 100 |
| 3–5 | 3 | — | 75 |
| 6 | 3 | 2 (mão com seis dedos) | 75 |

Depois da cena 2, o prompt ganhou a descrição fixa da roupa e a troca parou. Na cena 6, com 275 de 400 gastos e
duas cenas faltando, a pessoa foi avisada e decidiu seguir.

## Como conferir

- [ ] O teto foi escrito antes da primeira geração.
- [ ] As tentativas reprovadas estão no registro, com a causa.
- [ ] O resumo bate com o saldo que a própria plataforma mostra.
- [ ] Nenhuma geração passou do teto sem decisão da pessoa.

## Não faça

- passar do teto sem autorização;
- esconder tentativas rejeitadas;
- comprar créditos pela pessoa.
