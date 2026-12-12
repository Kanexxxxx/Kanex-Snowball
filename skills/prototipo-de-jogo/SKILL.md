---
name: prototipo-de-jogo
description: Criar uma mecânica jogável e testá-la no motor escolhido pelo criador.
---

# Protótipo de jogo: uma mecânica que dá para jogar

O objetivo é descobrir, rápido, se **a ação principal do jogo é gostosa de fazer**. Formas simples, uma fase, e
alguém de fora jogando.

## Quando usar

- Logo depois que a ideia do jogo cabe em uma frase (etapa 2 do caminho).
- Antes de arte, história, menus ou som caprichados.

## Passos

1. Descubra plataforma, motor (ou navegador puro), controles, objetivo e como a partida termina.
2. Descreva uma partida em **três ações** ("anda, pula, pega a chave").
3. Faça a menor fase em que essas três ações funcionam, com quadrados e círculos.
4. Confira os quatro estados: jogar, vencer, perder, reiniciar.
5. Teste repetição: dispare duas vezes o mesmo evento (ex.: pegar a mesma moeda) e veja se conta uma vez só.
6. Registre motor, versão, passos para testar, resultado esperado e observado.
7. Dê para uma pessoa jogar sem explicar nada e anote onde ela travou.

## Se… então

| Se… | Então |
|---|---|
| a pessoa não tem motor instalado | faça em HTML com um arquivo só; abre no celular também |
| a ideia exige muitas mecânicas | teste só a principal |
| o teste mostra que é confuso | mude uma regra por vez |
| o jogo lembra muito um jogo famoso | mude o verbo ou a regra central; não use nome, personagem ou fase dele |
| há modelos de estado e objetivo no projeto | use só se ajudarem a mecânica |

## Entrega

O arquivo jogável e uma ficha com as três ações, os quatro estados testados e o que a pessoa de fora fez.

## Não faça

- começar pelo menu, pela loja ou pela história;
- dizer que está divertido sem alguém de fora ter jogado;
- copiar personagens, músicas ou fases de jogos existentes.
