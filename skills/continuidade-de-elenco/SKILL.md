---
name: continuidade-de-elenco
description: Fixar detalhes visuais entre clipes gerados.
---

# Manter os personagens iguais entre clipes gerados

Geradores de imagem e vídeo mudam rosto, roupa e cabelo de um clipe para outro. Esta skill fixa **o que não
pode mudar** e compara cada corte.

## Quando usar

- Ao gerar vários clipes com os mesmos personagens.
- Quando o público pode notar que "o personagem mudou".

## Passos

1. Faça uma ficha por personagem: **três traços** fáceis de reconhecer e **uma peça de roupa** fixa.
2. Para cada corte, registre: posição, direção do olhar, o que a mão segura e a luz no fim do clipe.
3. Compare o último quadro de um clipe com o primeiro do seguinte.
4. Separe erros de **identidade** (rosto, roupa) de erros de **ação** (mão vazia que estava cheia).
5. Refaça só o trecho afetado.

## Se… então

| Se… | Então |
|---|---|
| o rosto muda sempre | use imagem de referência fixa no gerador, se ele permitir |
| a roupa muda | simplifique a roupa (cores lisas mudam menos) |
| o erro é só de luz | corrija na edição antes de gerar de novo |
| cada tentativa custa crédito | registre com `custo-por-episodio` |

## Entrega

Ficha por personagem e lista de reparos com tempo de cada um. Salve o caminho na passagem do episódio.

## Exemplo

Série curta com dois personagens: Dona Cida (lenço vermelho, óculos de aro dourado, cabelo grisalho preso) e o
neto (boné amarelo virado para trás).

| Corte | Fim do clipe | Início do seguinte | Erro | Tipo | Reparo |
|---|---|---|---|---|---|
| 3 → 4 | Cida segura a xícara na mão direita | xícara na esquerda | troca de mão | ação | refazer só os 2 s iniciais do 4 |
| 5 → 6 | lenço vermelho | lenço vinho | cor | identidade | imagem de referência fixa e cor descrita como "vermelho vivo" |
| 7 → 8 | luz de tarde | luz de meio-dia | luz | luz | correção de cor na edição |

Três reparos, cerca de 20 minutos e 50 créditos. Sem a ficha, a solução teria sido refazer os clipes 4, 6 e 8
inteiros.

## Como conferir

- [ ] Cada personagem tem uma ficha com três traços e uma peça de roupa fixa.
- [ ] O último quadro de cada clipe foi comparado com o primeiro do seguinte.
- [ ] Cada erro foi classificado (identidade, ação ou luz) antes de refazer.
- [ ] Só o trecho afetado foi refeito.

## Não faça

- refazer o clipe inteiro por um erro de dois segundos;
- usar rosto de pessoa real sem autorização;
- aprovar sem comparar os cortes.
