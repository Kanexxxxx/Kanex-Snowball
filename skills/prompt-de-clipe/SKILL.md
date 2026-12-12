---
name: prompt-de-clipe
description: Transformar uma cena em instruções para um gerador.
---

# Transformar uma cena em instruções para um gerador de vídeo

Geradores de vídeo funcionam melhor com **uma ação por clipe** e instruções concretas. Esta skill escreve o
prompt e testa uma cena antes de liberar o lote.

## Quando usar

- Ao gerar clipes com IA (imagem para vídeo, texto para vídeo).

## Passos

1. Escolha uma ação que caiba no tempo do clipe (5 a 10 segundos).
2. Descreva: expressão, enquadramento, movimento de câmera e fala.
3. Diga quem está visível e quem fala fora de cena.
4. No formato do exemplo de novelinhas com frutas (`exemplos/frutas/`), confira com
   `python3 ferramentas/fruta_prompt_lint.py <arquivo>`. Para outros nichos, registre o que o verificador não cobre.
5. Gere uma cena de teste antes do lote.

## Se… então

| Se… | Então |
|---|---|
| a ação não cabe no tempo | divida em dois clipes |
| o gerador troca quem fala | descreva quem fala pelo visual, não só pelo nome |
| cada tentativa custa | registre com `custo-por-episodio` |
| o prompt cita artista ou marca | remova |

## Entrega

Um prompt por cena e o critério que dá para ver para aprovar. Salve o caminho na passagem do episódio.

## Não faça

- várias ações num clipe só;
- liberar lote sem cena de teste;
- usar rosto de pessoa real.
