---
name: ficha-de-modelo-e-peso
description: Registrar origem e licença de modelos locais de IA.
---

# Registrar origem e licença de modelos de IA locais

Um modelo de IA tem várias licenças: a do programa, a dos pesos e às vezes a das vozes. Esta skill registra
**tudo o que é preciso para usar o modelo com segurança**.

## Quando usar

- Ao instalar qualquer modelo local (texto, imagem, voz, transcrição).

## Passos

| Registre | Exemplo |
|---|---|
| Programa | nome, versão e licença |
| Checkpoint | nome exato e fonte oficial |
| Licença dos pesos | uso comercial? restrições? |
| Vozes | licença de cada voz, se houver |
| Saída | regras sobre o que o modelo gera |
| Requisitos | RAM, VRAM e espaço da variante |

Depois, rode uma amostra no idioma da pessoa e anote tempo, memória e acerto. Guarde os IDs. Não baixe outros
pesos por padrão.

## Se… então

| Se… | Então |
|---|---|
| a licença dos pesos é diferente da do programa | vale a mais restritiva para o uso |
| a fonte não é oficial | não use |
| a voz imita pessoa real | só com autorização dela |

## Entrega

Ficha do modelo com licenças, requisitos e resultado da amostra, salva no arquivo da etapa.

## Não faça

- baixar de espelho não oficial;
- supor que "aberto" significa uso comercial livre;
- baixar várias variantes "por garantia".
