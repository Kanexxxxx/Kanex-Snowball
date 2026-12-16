---
name: passagem-editor-manual
description: Entregar materiais para edição manual.
---

# Entregar materiais para edição manual

Quem edita precisa receber uma pasta organizada que **outra pessoa consiga montar sem perguntar nada**.

## Quando usar

- Quando a edição será feita à mão, por você ou outra pessoa.

## Passos

1. Nomeie as tomadas na ordem: `01-abertura.mp4`, `02-fala-cozinha.wav`.
2. Separe em pastas: voz, imagens, trilhas, legendas.
3. Informe a sequência e a taxa de quadros (ex.: 30 qps).
4. Exporte a legenda (SRT) e um guia de cortes com tempos, quando houver.
5. Teste: peça a outra pessoa para montar o primeiro trecho no editor dela.

## Se… então

| Se… | Então |
|---|---|
| o editor é de celular | menos arquivos e nomes curtos |
| algum material não tem licença | marque e substitua antes |
| a taxa de quadros varia entre arquivos | converta antes de entregar |

## Entrega

Pasta de insumos e lista de cortes com tempos.

## Exemplo

Entrevista com uma costureira, a ser editada por um amigo no CapCut do celular.

```
entrevista-costureira/
  voz/       01-abertura.wav  02-historia-maquina.wav  03-primeira-encomenda.wav
  imagens/   04-maos-agulha.mp4  05-vitrine.jpg
  trilha/    violao-calmo.mp3  (licença: biblioteca do YouTube, link na lista)
  legenda/   entrevista.srt
  LEIA.txt   ordem, 30 qps, corte final de 2:30, créditos
```

O `LEIA.txt` diz em quatro linhas: a ordem das tomadas, a taxa de quadros, a duração-alvo e o que não pode sair
(a fala sobre a avó, a pedido da entrevistada). Antes de entregar, o amigo montou só a abertura e perguntou uma
coisa: qual dos dois arquivos de vitrine valia. A versão velha foi apagada e a dúvida sumiu.

## Como conferir

- [ ] Outra pessoa montou o primeiro trecho sem fazer nenhuma pergunta.
- [ ] Nenhum arquivo tem "final", "novo" ou "v2" no nome.
- [ ] Todos os vídeos têm a mesma taxa de quadros (o `ffprobe` ou o próprio editor mostram isso).
- [ ] Cada material de fora tem crédito e licença listados.

## Não faça

- nomes como `final2_agora_vai.mp4`;
- misturar versões antigas com as aprovadas;
- entregar sem os créditos.
