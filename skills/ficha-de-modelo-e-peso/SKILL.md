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

## Exemplo de ficha

```text
Modelo: transcrição de fala, variante "small"
Programa: versão 1.2.0, licença MIT
Checkpoint: nome exato do arquivo e a página oficial do projeto de onde foi baixado
Licença dos pesos: a mesma do programa, conferida na página do checkpoint em 2026-12-10
Vozes: não se aplica
Saída: sem restrição declarada
Requisitos: 2 GB de RAM, sem GPU; 480 MB em disco
Amostra: 60 s de áudio em português (gravação própria), 41 s para transcrever, 3 erros (dois nomes próprios e "pra" escrito "para")
```

Quando um modelo de imagem tem o programa em Apache-2.0 e os pesos com licença que proíbe uso comercial acima de
certo faturamento, vale a dos pesos. Isso é anotado antes de usar o modelo num trabalho de cliente.

## Como conferir

- [ ] O checkpoint veio da fonte oficial, com o link anotado.
- [ ] As licenças do programa e dos pesos foram lidas, não supostas.
- [ ] A amostra usou o idioma e o tipo de material reais da pessoa.
- [ ] Só uma variante foi baixada.

## Não faça

- baixar de espelho não oficial;
- supor que "aberto" significa uso comercial livre;
- baixar várias variantes "por garantia".
