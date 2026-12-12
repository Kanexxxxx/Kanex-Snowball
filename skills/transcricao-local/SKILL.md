---
name: transcricao-local
description: Conferir fala com transcrição local.
---

# Conferir a fala com transcrição no próprio computador

A transcrição local ajuda a comparar **o que foi dito com o que estava no roteiro**, sem mandar áudio para fora.
Ela não substitui ouvir.

## Quando usar

- Depois de gravar ou gerar a narração, antes da legenda final.

## Passos

1. Use só áudio autorizado.
2. Se o modelo Whisper já estiver baixado, gere a legenda:
   `python3 ferramentas/transcricao_local.py --idioma pt <audio> <modelo> <saida.srt>`
3. Compare a legenda com o roteiro e marque diferenças.
4. Quando uma fala parecer cortada, volte ao áudio e peça conferência humana.
5. Lembre: os tempos que vêm do gerador de voz servem para sincronia, não provam que a pronúncia saiu certa.

## Se… então

| Se… | Então |
|---|---|
| o modelo não está baixado | veja `ensaio-modelo-local` e peça autorização para baixar |
| a transcrição erra nomes próprios | confira ouvindo, não corrija às cegas |
| o computador é fraco | use um modelo menor e aceite revisar mais |

## Entrega

Legenda revisada, lista de palavras duvidosas e a versão do áudio usada. Salve o caminho na passagem do episódio.

## Não faça

- enviar áudio para serviço externo sem autorização;
- aprovar só pela transcrição;
- baixar modelos sem avisar.
