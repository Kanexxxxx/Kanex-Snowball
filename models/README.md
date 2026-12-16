# Catálogo Técnico de Modelos de IA — Kanex Snowball

> Não confunda com [`modelos/`](../modelos/README.md), que guarda scripts iniciais para copiar para o seu projeto. Aqui ficam os modelos de **IA**.

> **Regra fundamental:** Um modelo gratuito para baixar **não** é automaticamente livre para uso comercial. Sempre diferencie **licença do código**, **licença dos pesos** e **condições de uso dos resultados**.

Este catálogo ([`catalogo.json`](catalogo.json)) cobre modelos locais, serviços gratuitos limitados e APIs pagas nas principais categorias:
- Linguagem (LLM local)
- Narração e síntese de voz (TTS)
- Transcrição (STT) e tradução
- Imagem e vídeo
- Música, efeitos sonoros e separação de áudio
- Visão computacional e OCR
- Embeddings
- Animação e geração 3D

## Regra de seleção por hardware e orçamento
1. Rode primeiro `python ferramentas/ambiente.py --orcamento 0` (ou informe seu teto mensal e se usa o PC simultaneamente com jogos/trabalho).
2. Filtre modelos cujo `vram_min_gb` e `ram_min_gb` caibam na sua máquina real — nunca trate o hardware de um servidor remoto como se fosse o PC pessoal do usuário.
3. Faça uma **prova curta** (ex.: 10 segundos de áudio PT-BR ou 1 cena curta) antes de produzir em lote.
4. Nunca redistribua pesos de terceiros neste repositório.
