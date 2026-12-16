---
name: nivel-com-identidade
description: Escolher terreno e materiais de jogo pela mecânica.
---

# Escolher terreno e materiais de jogo pela mecânica

O cenário de um jogo precisa ajudar o jogador a **ler para onde ir e o que dá para fazer**. Esta skill testa um
recorte pequeno do nível antes de enchê-lo de objetos.

## Quando usar

- Depois que a mecânica principal está aprovada (veja `prototipo-de-jogo`).

## Passos

1. Liste o que o jogador precisa ler para explorar: caminho, perigo, item, saída.
2. Faça um recorte do nível com terreno, luz e colisão.
3. Teste: um jogador novo acha o caminho sem setas?
4. Compare referências pelo tipo de ambiente e pela escala, não pelo estilo de outro jogo.
5. Só então coloque objetos de decoração.

## Se… então

| Se… | Então |
|---|---|
| o jogador se perde | use luz ou cor para marcar o caminho |
| perigo e chão parecem iguais | mude cor ou forma do perigo |
| a decoração esconde o caminho | tire decoração |
| usa assets de terceiros | registre a licença |

## Entrega

O recorte jogável, o teste com jogador novo e a próxima ação, salvos no arquivo da etapa.

## Exemplo

Jogo de plataforma sobre um gato entregador num telhado de cidade.

- **O que o jogador precisa ler:** telha firme, telha solta (cai), varal (dá para pendurar), antena (perigo) e a
  janela de entrega.
- **Recorte:** três telhados, sem decoração, com luz de fim de tarde.

| Teste com jogador novo | O que aconteceu | Ajuste |
|---|---|---|
| 1 | pulou na telha solta achando que era firme | telha solta mais escura e com uma rachadura visível |
| 2 | não viu que o varal era agarrável | varal com roupas balançando, para chamar o olho |
| 3 | achou a janela sem ajuda em 40 s | nenhum |

Só depois disso entraram as caixas d'água, as plantas e os pombos, longe do caminho principal.

## Como conferir

- [ ] Um jogador que nunca viu o jogo terminou o recorte sem setas nem dicas.
- [ ] O perigo e o chão se distinguem até em captura de tela preto e branco.
- [ ] A decoração não cobre nenhum caminho nem perigo.
- [ ] Cada asset de terceiros tem a licença anotada.

## Não faça

- copiar mapa ou visual de jogo existente;
- decorar antes de testar;
- iluminar tudo igual.
