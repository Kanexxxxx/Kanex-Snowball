# Escolher voz e controlar gastos

Pergunte como a pessoa quer narrar: gravar a própria voz, contratar locução, rodar uma voz local ou usar uma API. Registre idioma, autorização da voz, teto por vídeo, moeda e limite de tentativas. A primeira opção pode usar um WAV gravado no celular. Um orçamento desconhecido pede uma decisão antes de contratar serviço.

A assinatura Claude e os serviços de voz/vídeo têm cobranças independentes. Confirme o plano e os direitos comerciais antes de uma chamada ElevenLabs. Para síntese local avalie idioma, licença dos pesos e da voz, RAM, GPU e tempo de um trecho de cinco segundos. Kokoro, Qwen3-TTS e Chatterbox têm requisitos diferentes. Registre versão e licenças relevantes. [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) · [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) · [Chatterbox](https://github.com/resemble-ai/chatterbox) · [Planos ElevenLabs](https://elevenlabs.io/pricing)

No kit, `python ferramentas/fruta_creditos.py --help` descreve o livro-caixa local. Registre estimativa antes do teste e custo observado depois. Inclua tentativas rejeitadas ao calcular custo por vídeo aprovado.

**API opcional.** Em ambiente virtual do canal, instale requests com autorização. Rode `python ferramentas/eleven.py --help`. Para testar o preparo sem transmitir nada, use `python ferramentas/eleven.py voz --entrada fala.txt --voz ID_DA_SUA_VOZ --saida take.mp3`. Somente acrescente `--confirmar` após autorização para a operação e o custo. A ferramenta usa a variável de ambiente ELEVENLABS_API_KEY e aceita voz, transcrição, efeito ou consulta de saldo. Para outro provedor, importe o WAV final no plano.json.
