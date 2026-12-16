---
name: curadoria-de-quadrinhos
description: Escolher e preparar quadros para dublagem.
---

# Escolher e preparar quadrinhos para dublagem

Para dublar ou animar uma tira, é preciso saber **a ordem de leitura e quem fala em cada balão**, e ter direito
de usar a tira.

## Quando usar

- Ao transformar tirinhas ou páginas de quadrinhos em vídeo narrado.

## Passos

1. Use só páginas **próprias ou com autorização registrada** (quem autorizou, quando, para quê).
2. Leia a tira em silêncio e anote a ordem dos quadros.
3. Para cada balão, anote quem fala.
4. Recorte os quadros e gere a página de trabalho com `python3 ferramentas/xinka/compor_paineis.py`.
5. Compare a prévia reduzida com o original: nada cortado, ordem certa.
6. Separe os créditos para a ficha de entrega.

## Se… então

| Se… | Então |
|---|---|
| a autorização não está registrada | não use |
| a ordem de leitura é ambígua | pergunte ao autor ou escolha a leitura ocidental (esquerda para a direita) e registre |
| o balão não indica quem fala | marque como dúvida |

## Entrega

Caixas dos quadros, ordem de leitura e fonte rastreável. Salve o caminho na passagem do episódio.

## Exemplo

Tira de 4 quadros de uma quadrinista que autorizou por mensagem (em 02/12, para vídeo narrado no canal dela,
com crédito).

| Quadro | Ordem | Balões | Quem fala |
|---|---|---|---|
| 1 | 1 | "Hoje eu acordo cedo." | Lia |
| 2 | 2 | "Cedo quanto?" / "Cedo." | gato / Lia |
| 3 | 3 | (sem fala, despertador às 11h) | — |
| 4 | 4 | "Cedo pra mim." | Lia |

No quadro 2, o rabicho do segundo balão é ambíguo. Ficou marcado como dúvida e a autora confirmou que é a Lia.
A página de trabalho foi gerada com `compor_paineis.py`; na prévia a 50%, o despertador do quadro 3 estava
cortado, e a caixa foi alargada.

## Como conferir

- [ ] A autorização está registrada com quem, quando e para quê.
- [ ] Cada balão tem quem fala, ou está marcado como dúvida.
- [ ] A prévia reduzida mostra todos os quadros inteiros e na ordem.
- [ ] A assinatura da autora continua visível, e o crédito está na ficha.

## Não faça

- usar quadrinhos publicados por editoras sem licença;
- remover a assinatura do autor;
- dublar sem crédito.
