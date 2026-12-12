# Ferramentas e modelos por tarefa

Comece com uma ferramenta de cada vez. Para modelo local, escolha o checkpoint pelo idioma e preço efetivo de rodar. A instalação e os requisitos dependem da versão. Teste RAM e VRAM num trecho curto. Antes de redistribuir material, confira a licença do código, dos pesos, da voz e da saída separadamente.

As duas provas locais exercitaram [síntese Kokoro](../ferramentas/voz_kokoro.py) e [transcrição pelo FFmpeg](../ferramentas/transcricao_local.py). Consulte os parâmetros, resultados e limites no [guia de modelos locais](../docs/guias/modelos-locais.md). As outras opções nesta página são referências de pesquisa até haver um resultado registrado para o cenário desejado.

| Recurso | Tipo | Por que considerar |
|---|---|---|
| [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) | modelo voz local | Narração leve. Verifique variante, voz PT-BR e pronúncia em uma frase própria. |
| [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) | modelo voz local | Compare idiomas disponíveis, variante e capacidade da GPU antes de instalar. |
| [Chatterbox](https://github.com/resemble-ai/chatterbox) | modelo voz local | Narração e clonagem autorizada. Confira checkpoints, língua e consentimento. |
| [Whisper](https://github.com/openai/whisper) | modelo transcrição local | Transcreva trechos e compare legenda com a fala aprovada. Escolha tamanho conforme RAM e GPU. |
| [whisper.cpp](https://github.com/ggml-org/whisper.cpp) | programa transcrição local | Transcrição com executável local e pesos compatíveis. Faça teste em CPU. |
| [Ollama](https://ollama.com/library) | programa texto local | Execute modelos de texto etiquetados. Compare licença, tamanho e saída do modelo específico. |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | programa imagem vídeo local | Pipeline visual por nós. Revise licença de cada checkpoint e código dos nós adicionais. |
| [WanGP](https://github.com/deepbeepmeep/WanGP) | programa vídeo GPU | Gerenciador de modelos de vídeo. Compare VRAM, espaço e termos de Wan ou LTX conforme a variante. |
| [Wan 2.1](https://github.com/Wan-Video/Wan2.1) | modelo vídeo local | Geração de vídeo por variante. Comece com um teste curto e inspecione licença dos pesos. |
| [LTX-Video](https://github.com/Lightricks/LTX-Video) | modelo vídeo local | Geração de clipes por variante. Compare resolução, movimento e licença antes de produção. |
| [ACE-Step](https://github.com/ACE-Music/ACE-Step) | modelo música local | Música a partir de instruções. Confirme variante, licença e uso dos resultados na rede. |
| [Demucs](https://github.com/facebookresearch/demucs) | modelo áudio local | Separação de fontes. Trabalhe com áudio autorizado e compare ruído residual. |
| [Rhubarb Lip Sync](https://github.com/DanielSWolf/rhubarb-lip-sync) | programa animação local | Gere marcas de boca para animação 2D. Compare consonantes e pausas no trecho de teste. |
| [ElevenLabs](https://elevenlabs.io/pricing) | serviço voz transcrição áudio | API opcional. Confirme créditos, consentimento e direitos comerciais do plano. |
| [Midjourney](https://docs.midjourney.com/) | serviço imagem | Direção visual e quadros de referência. Confira termos, privacidade e uso da saída. |
| [GitHub Codespaces](https://docs.github.com/en/codespaces) | ambiente remoto | Terminal para protótipos e scripts leves. Verifique limites e elegibilidade antes de criar ambiente. |
| [RunPod](https://docs.runpod.io/) | ambiente remoto GPU | VM com GPU. Estime computação, armazenamento e cópia de resultados separadamente. |
| [Blender](https://www.blender.org/) | programa 3D local | Modele, anime e renderize. Meça custo por quadro primeiro. |
| [Audacity](https://www.audacityteam.org/) | programa edição áudio | Grave narração e inspecione ruído, pausas e volume. |
| [FFmpeg](https://ffmpeg.org/) | programa edição vídeo | Renderize, transcodifique e faça QA local sem enviar o arquivo. |
| [OBS Studio](https://obsproject.com/) | programa captura | Grave demonstração e gameplay com resolução compatível com a máquina. |
| [CapCut](https://www.capcut.com/) | programa edição manual | Monte pela lista de cortes. Valide disponibilidade dos recursos no aparelho e no plano. |
| [Premiere](https://www.adobe.com/products/premiere.html) | programa edição manual | Importe áudio, mídia e SRT. Confirme licença e recursos no plano. |
| [DaVinci Resolve](https://www.blackmagicdesign.com/products/davinciresolve) | programa edição manual | Monte e confira exportação, áudio e cor. Compare recursos da versão escolhida. |
| [Krita](https://krita.org/) | programa imagem | Faça storyboard, ilustração e retoque de material próprio. |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | programa motion | Renderize composições em HTML. Revise as dependências e os serviços opcionais. |
| [Obsidian](https://obsidian.md/help/cli) | programa documentação | Busque notas sem abrir o projeto inteiro. Sua CLI é opcional. |
| [Drive API](https://developers.google.com/workspace/drive/api/guides/about-sdk) | conector arquivos | Leia a pasta de insumos autorizada. Use somente o escopo necessário. |
| [Blender MCP](https://github.com/ahujasid/blender-mcp) | conector 3D | Explore operação de cenas pelo agente. Teste numa cena nova e confira a porta, os efeitos e a licença. |
| [Roblox Studio](https://create.roblox.com/docs/studio) | programa jogos | Teste a mecânica em lugar privado com scripts próprios e modelo de objetivo. |
| [Godot](https://godotengine.org/) | programa jogos | Prototipe objetivos, sinais e rotas num projeto local. |
| [Stripe](https://docs.stripe.com/webhooks) | serviço gateway pagamento | Implemente e teste eventos de pagamento sem transação real. |
| [Mercado Pago](https://www.mercadopago.com.br/developers/pt) | serviço gateway pagamento | Compare Checkout Pro e integração própria. Use credenciais de teste isoladas. |
| [OpenAPI](https://spec.openapis.org/oas/latest.html) | especificação API | Documente recursos, entradas, respostas e erros por operação. |
| [n8n](https://docs.n8n.io/) | programa automação | Simule lotes e roteamento de tarefas com dados fictícios. Verifique licença e termos de hospedagem. |
| [Google AI Studio](https://aistudio.google.com/docs) | serviço IA multimodal | Compare modalidades suportadas no endpoint e no plano. Use amostras autorizadas. |
| [OpenAI Platform](https://platform.openai.com/docs/) | serviço IA multimodal | Compare API de texto, voz, transcrição e imagem conforme o caso e o orçamento. |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | agente terminal | Carregue skills e agentes isolados por projeto. Confira assinatura ou API e permissões. |
| [Codex](https://developers.openai.com/codex) | agente terminal | Use instruções AGENTS.md e consulte skills por tarefa. Confira ferramentas e escopo do projeto. |
| [Playwright](https://playwright.dev/) | programa revisão web | Teste tarefas reais num site seu com dados fictícios e tela estreita. |
| [GitHub Actions](https://docs.github.com/en/actions) | serviço validação | Rode verificações reproduzíveis no projeto. Confira consumo, permissões e arquivos do fluxo. |
| [Defuddle](https://github.com/obsidianmd/defuddle) | programa pesquisa | Extraia texto de página autorizada para analisar trechos com menos contexto. |
| [TokenTab](../docs/guias/contexto-e-rotina.md) | referência medição | Meça uso reportado pelas ferramentas que você utiliza. Compare com dados do provedor. |
