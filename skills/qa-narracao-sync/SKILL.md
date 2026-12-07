---
name: qa-narracao-sync
description: Validar naturalidade da narração, pronúncia no idioma alvo, mixagem/loudness e sincronia real de legendas com evidência auditiva.
---

# Validar narração, mixagem e sincronia de legendas

## Quando usar e quando não usar
- **Use** na prova curta de voz (10–15 s) e na revisão do master antes de declarar pronto.
- **Não use** timestamps estimados por contagem de caracteres como prova de sincronia (rejeitado por `piloto_gate.py`).

## Entradas necessárias
- Áudio real (WAV/MP3/FLAC/OGG válido) ou master MP4 com trilha de áudio.
- Roteiro aprovado e arquivo de legenda/alinhamento (`.srt`/`.ass`/JSON com timestamps por palavra).

## Procedimento passo a passo
1. **Validação técnica (Camada 1):** confirme decodificação limpa, ausência de clipping (`max_volume <= -1.0 dBTP`), loudness integrado coerente com a plataforma (ex.: `-14` a `-16 LUFS` para vídeo curto) e ausência de silêncios mortos não intencionais.
2. **Naturalidade e idioma:** confira pronúncia de nomes próprios, siglas, números e entonação em português brasileiro (ou idioma alvo). Sotaque artificial ou ênfase errada exige ajuste fonético ou troca de voz/gravação.
3. **Sincronia real de legendas:** compare timestamps com o início e fim acústico das palavras (obtidos via captura do modelo, alinhamento forçado/Whisper ou revisão manual). Desvios > 200 ms exigem correção.
4. **Equilíbrio voz vs trilha/SFX:** verifique que música e efeitos nunca mascaram a fala (ducking de trilha entre `-18` e `-24 dB` sob a voz).
5. **Estado honesto da escuta:** se o ambiente não permite audição humana ou automática confiável, marque `revisao_som: "pendente"` e entregue apenas como **prévia**.

## Árvore de decisão
- Legenda foi estimada por tamanho de texto? → **Reprovar** e gerar alinhamento real.
- Há clipping, frase cortada ou pronúncia errada? → **Corrigir áudio** antes de montar master.
- Tudo conferido tecnicamente, mas falta o criador ouvir? → Marcar como **prévia** e solicitar Camada 3.

## Entrega e aprendizado
- Relatório local com medições, lista de trechos com timestamp (`mm:ss`), correções aplicadas e SHA-256 do arquivo de áudio/master.
