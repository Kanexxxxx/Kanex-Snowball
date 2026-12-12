# Modelos locais com evidência

Os níveis do catálogo separam **descoberto**, **analisado**, **integrado**, **testado** e **validado em cenário representativo**. Um link informa onde investigar. Um teste declara configuração, parte executada e limites.

| Recurso | Uso | Estado desta rodada | Procedência |
|---|---|---|---|
| Kokoro-82M via kokoro-onnx | Síntese local e prova de voz | Nível 3. Windows, executor 0.6.1, pt-BR, voz pf_dora, WAV PCM a 24 kHz. A fala de 3,477 s foi gerada em 3,207 s em uma rodada | [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) · [Kokoro ONNX](https://github.com/thewh1teagle/kokoro-onnx) |
| Whisper small pelo FFmpeg | Transcrever áudio e preservar tempos aproximados | Nível 3. Windows e CPU, checkpoint ggml-small.bin, SRT em 5,351 s para o trecho acima | [Filtro Whisper](https://ffmpeg.org/ffmpeg-filters.html#whisper) · [whisper.cpp](https://github.com/ggml-org/whisper.cpp) |
| Wan, LTX, ComfyUI e outras opções | Candidatos para vídeo ou imagem | Referências. Confirme checkpoint, direitos, memória, runtime e teste de movimento | [Catálogo geral](../../recursos/FERRAMENTAS.md) |

### Reproduzir com arquivos autorizados e já presentes

```text
python ferramentas/voz_kokoro.py --modelo kokoro-v1.0.onnx --vozes voices-v1.0.bin --roteiro fala.txt --saida amostra.wav --voz pf_dora
python ferramentas/transcricao_local.py amostra.wav ggml-small.bin amostra.srt --idioma pt
python ferramentas/qa_legendas.py amostra.srt --roteiro fala.txt
```

Kokoro precisa de `kokoro-onnx` e `soundfile` no Python do projeto. O FFmpeg precisa listar o filtro `whisper`. Os scripts recebem caminhos locais e não baixam modelos. A licença Apache 2.0 indicada na ficha do Kokoro se refere ao modelo na origem. Confira também os termos do arquivo de vozes e os avisos do pacote escolhido. As medições acima excluem downloads, instalações, energia e tempo de revisão.

A prova de transcrição escreveu “abril” no lugar de “abriu”. O QA detectou a diferença, uma troca de acento e uma linha longa. Isso documenta o risco de usar a transcrição para legenda sem revisar. A prova também não comprova qualidade vocal para todos os públicos, desempenho em GPU ou privacidade da cadeia de ferramentas que o criador adicionar. [QA de vídeo](../historico/12-qa-de-video.md) · [Perfis de ambiente](../guias/ia-editor-e-dispositivo.md)
