---
name: critica-de-tipografia
description: Testar hierarquia e legibilidade em tamanho real.
---

# Testar hierarquia e legibilidade no tamanho real

Letra boa é a que a pessoa lê sem esforço, no aparelho dela. Esta skill testa **o texto no tamanho real** e muda
uma coisa por vez.

## Quando usar

- Ao escolher fontes e tamanhos de um site, post, slide ou documento.
- Quando o texto "parece apertado" ou "ninguém lê".

## Passos

1. Aponte o primeiro texto que precisa ser lido. Ele é o mais visível?
2. Reduza para a largura do aparelho (390 px no celular).
3. Teste contraste e quebras de linha (palavras sozinhas no fim do parágrafo, títulos quebrados no lugar errado).
4. Mude **uma** propriedade (tamanho, peso, entrelinha, fonte) e peça para alguém ler uma frase inteira.
5. Compare e fique com a versão que foi lida mais fácil.

## Se… então

| Se… | Então |
|---|---|
| o corpo do texto está abaixo de 16 px no celular | aumente |
| há mais de três tamanhos de texto | reduza a hierarquia |
| a fonte não tem acentos do português | troque |
| a fonte é paga ou sem licença clara | troque e registre a licença |

## Entrega

Antes e depois, a mudança feita e quem leu, salvos no arquivo da etapa.

## Exemplo

Cardápio on-line de um restaurante de comida mineira, visto a 390 px.

| Antes | Problema | Mudança (uma por vez) | Quem leu |
|---|---|---|---|
| nome do prato em 14 px, preço em 22 px negrito | o olho vai ao preço antes do prato | o nome passa a 18 px semibold e o preço a 16 px | vizinha de 67 anos: leu "Tutu com torresmo" de primeira |
| descrição em cinza claro (#999) no branco | contraste 2,8:1 | cinza #555 (7,5:1) | a mesma pessoa, ao sol na varanda |
| título "Cardápio" quebrando "Cardá-pio" | hifenização automática | `hyphens: none` no título | — |

A fonte do título tinha "ç" e "ã" desenhados de outro estilo. Foi trocada por uma família com acentos completos e
licença OFL, registrada nos créditos.

## Como conferir

- [ ] O teste foi feito na largura do celular, num aparelho real.
- [ ] O contraste do corpo do texto é de 4,5:1 ou mais.
- [ ] Cada mudança foi testada sozinha, com alguém lendo uma frase inteira.
- [ ] A fonte cobre ç, ã, õ, é, ê e tem licença anotada.

## Não faça

- escolher fonte só pela moda;
- mudar várias coisas ao mesmo tempo;
- testar só em tela grande.
