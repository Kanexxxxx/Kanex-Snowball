---
name: vocabulario-da-marca
description: Definir um vocabulário que a pessoa reconhece.
---

# Definir um vocabulário que a pessoa reconhece como dela

Marca com voz própria usa **as palavras que a pessoa e os clientes dela já usam**. Esta skill coleta essas
palavras e testa se a pessoa se reconhece no texto.

## Quando usar

- Ao escrever textos de site, posts, embalagem ou atendimento.

## Passos

1. Colete frases reais, com consentimento: mensagens da pessoa, avaliações de clientes, áudios transcritos.
2. Liste os verbos e as expressões que se repetem.
3. Liste as palavras que ela **evita** (ex.: "gourmet", "solução").
4. Escreva duas amostras de texto, uma com o vocabulário e outra sem, e peça para ela escolher qual combina.
5. Guarde exemplos e contraexemplos em `.agente-local/perfil.md`.

## Se… então

| Se… | Então |
|---|---|
| a pessoa escolhe a versão genérica | pergunte o que incomodou na outra |
| os clientes usam palavras diferentes das dela | registre as duas listas |
| há nomes de clientes nas frases | anonimize |

## Entrega

Lista de palavras usadas e evitadas, as duas amostras e a escolha da pessoa, salvas no arquivo da etapa.

## Exemplo

Doceria de uma confeiteira em Belém. Coleta: 40 mensagens dela e 25 avaliações de clientes, com consentimento.

| Usa | Evita |
|---|---|
| "docinho de festa", "caprichado", "encomenda", "cupuaçu da feira" | "gourmet", "experiência", "artesanal premium" |
| clientes: "derrete", "não é enjoativo", "chegou certinho" | — |

- **Amostra A:** "Brigadeiro de cupuaçu da feira do Ver-o-Peso. Não é enjoativo, e chega certinho na festa."
- **Amostra B:** "Uma experiência gourmet artesanal com sabores da Amazônia."

Ela escolheu a A e disse que a B "parece loja de shopping". As duas listas foram para `.agente-local/perfil.md`.

## Como conferir

- [ ] As palavras vieram de frases reais, não de suposição.
- [ ] A pessoa escolheu entre duas amostras sem saber qual era "a certa".
- [ ] Nomes de clientes não aparecem em lugar nenhum.
- [ ] Os contraexemplos estão guardados junto dos exemplos.

## Não faça

- inventar bordão;
- usar palavras da moda que ela não usa;
- guardar mensagens de clientes no repositório.
