<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/rastro-transparente.svg">
    <img src="assets/brand/rastro.svg" width="38" height="38" alt="">
  </picture>
  Kanex Snowball
</h1>

<p align="center"><strong>Sua ideia, do papel até o ar. De graça, uma decisão por vez, com a IA que você já usa.</strong></p>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/brand/bola-de-neve.jpg">
    <img src="assets/brand/bola-de-neve.gif" width="640" alt="Numa noite estrelada, um floco de neve pousa no alto da encosta e vira uma bolinha. Ela desce, junta os montinhos de neve do caminho, cresce, deixa um sulco e para no plano, onde aparece o nome Kanex Snowball.">
  </picture>
</p>

<p align="center">
  <a href="https://kanexxxxx.github.io/Kanex-Snowball/">🌐 Portal</a> ·
  <a href="docs/comecar/comece-aqui.md">🚀 Começar</a> ·
  <a href="https://kanexxxxx.github.io/Kanex-Snowball/catalogo.html">🗂️ Catálogo</a> ·
  <a href="docs/README.md">📚 Documentação</a> ·
  <a href="CONTRIBUTING.md">🤝 Contribuir</a>
</p>

<p align="center">
  <img alt="Licença MIT com Commons Clause: grátis, sem revenda" src="https://img.shields.io/badge/licen%C3%A7a-MIT%20%2B%20Commons%20Clause-2b6cb0">
  <img alt="Windows, Linux e Android" src="https://img.shields.io/badge/roda%20em-Windows%20%C2%B7%20Linux%20%C2%B7%20Android-444">
  <img alt="Qualquer IA" src="https://img.shields.io/badge/funciona%20com-qualquer%20IA-6b46c1">
</p>

---

## 🧭 Para que serve

A maioria das ideias não morre por falta de técnica. Morre entre 40% e 60% do caminho, quando a novidade acabou
e o resultado ainda não apareceu.

O Kanex Snowball é um conjunto de instruções, skills e um catálogo que **ensina a sua IA a te levar até o fim**:
ela pergunta antes de construir, recusa resposta genérica, divide o trabalho em passos de 20 minutos e lembra o
que você já conquistou quando bate a vontade de parar.

> Exemplo: você faz bolo de pote e quer vender pelo Instagram. Em vez de "10 dicas para empreender", a IA pergunta
> se você já vende para alguém hoje. Depois monta o cardápio, o botão do WhatsApp e o primeiro post, e só então
> fala de anúncio.

---

## 🚀 Começar em 1 minuto

**📱 No celular ou no chat** (ChatGPT, Claude, Gemini, Copilot, DeepSeek, Grok…). Cole na conversa:

```text
Leia e siga: raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/AGENTS.md
Não descreva o arquivo. Comece me perguntando sobre a minha ideia.
```

**💻 No computador.** Uma linha no terminal. Baixa da Release oficial, confere o SHA-256 e não pede administrador.

Windows (PowerShell):

```powershell
irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1 | iex
```

Linux, WSL ou Android (Termux):

```sh
curl -fsSL https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.sh | sh
```

Depois: `snowball init MinhaIdeia` cria a pasta do projeto, e a sua IA de terminal (Claude Code, Codex, Gemini CLI,
Cursor…) passa a seguir o método. Para baixar à mão, conferir hashes, usar um comando único para todos os sistemas
ou desinstalar, veja o [guia de instalação](docs/comecar/instalacao.md).

---

## 🪜 O caminho até o fim

A IA diz em que etapa você está. As etapas 3 e 4 são a zona de perigo: é onde a maioria desiste, e é onde o método
mais aperta.

| Etapa | Nome | Termina quando… |
|:---:|---|---|
| 1 | ✨ Faísca | a ideia cabe numa frase, com público e sinal de sucesso |
| 2 | 🧪 Primeira prova | existe algo mínimo funcionando: página, mecânica, vídeo de 15 s |
| 3 | 👀 Mostrar para alguém | uma pessoa de fora usou e opinou |
| 4 | 🔧 Ajustar | o principal problema apontado foi corrigido |
| 5 | 🌍 Publicar | está no ar, à venda ou publicado, com link |
| 6 | ❄️ Bola de neve | você sabe o próximo passo sozinho |

As regras que a IA segue estão em [AGENTS.md](AGENTS.md): **pergunte antes de construir**, **nada genérico**,
**nunca repita a mesma resposta** e **termine**.

---

## 🗂️ O que vem dentro

| | Quantidade | O que é |
|---|---:|---|
| 🧩 **Skills** | 868 (100 do Kanex + 768 de terceiros com licença aberta) | ensinam uma tarefa à IA: revisar animação, montar loja, conectar ao WhatsApp oficial. Todas instaláveis com `snowball install skill`. |
| 🧑‍💼 **Especialistas** | 112 (40 do Kanex + 72 de terceiros) | dão à IA um papel com critérios, como diretor de arte, revisor de direitos ou QA de jogo |
| 📦 **Pacotes** | 45 | combinações prontas por tipo de projeto: canal, loja, jogo, IA local |
| 🏢 **Catálogo do portal** | 1.645 itens em 24 setores (980 do kit + 665 ferramentas externas) | tudo acima mais ferramentas, APIs e modelos de fora, organizados como uma empresa, de "TI › Back-end" a "Jurídico e direitos". As externas são indicações com link, não vêm no kit. |
| 🧠 **Fichas de modelos** | 14 | IA local com requisitos de placa de vídeo, memória, disco e licença |

Como contar: **skills e especialistas** são pastas e arquivos dentro do kit, que a CLI instala e confere pelo SHA-256.
O **catálogo do portal** soma isso às indicações externas. Os números são conferidos por teste
(`tests/test_contagens_readme.py`) a cada mudança, a partir de `skills/`, `recursos/agentes/`, `pacotes/` e
`site/data/vitrine.json`. Cada item tem um nível de maturidade de 0 a 4, com a regra em [`ferramentas/calcular_maturidade.py`](ferramentas/calcular_maturidade.py).

Integrações que costumam travar iniciantes já têm guia passo a passo: WhatsApp Cloud API, Instagram e Facebook,
AWS, Mercado Pago e Google (OAuth, Maps, Sheets). Cada guia diz o que você precisa ter antes, como CNPJ, cartão ou
verificação.

```sh
snowball search "loja instagram whatsapp"     # procura no catálogo inteiro
snowball install skill integracao-whatsapp    # instala no projeto
```

---

## 🖥️ Requisitos

| | Mínimo | Recomendado |
|---|---|---|
| **Só chat** | qualquer celular com navegador | — |
| **Sistema** | Windows 10 (1809+), Linux, Android 7+ com Termux | Windows 11, Ubuntu 22.04+ |
| **Memória** | 2 GB | 8 GB, ou 16 GB para IA local |
| **Disco** | 50 MB (a CLI) | 2 GB ou mais com skills e modelos |
| **Programas** | nenhum: a CLI é um executável único | Git, Node.js 18+ ou Python 3.9+ |

**O que a sua placa de vídeo roda localmente**, de graça (detalhes em [models/](models/README.md)):

| VRAM | Dá para rodar |
|---|---|
| sem GPU | OCR (Tesseract), modelos na nuvem pelo navegador |
| 2–4 GB | voz Kokoro-82M, transcrição Faster-Whisper, separação de áudio Demucs |
| 6–8 GB | chat Qwen 2.5 7B, imagem FLUX.1-schnell, música ACE-Step, 3D TripoSR |
| 12 GB+ | vídeo Wan 2.1 |

---

## ⚠️ Limitações, sem enfeite

- O método depende da IA que você usa. Uma IA fraca ou com pouco contexto segue pior as regras.
- No chat do celular, a IA não cria arquivos no seu aparelho. Ela entrega o texto e o código para você copiar.
- O catálogo aponta para ferramentas de terceiros. Preços e termos mudam, e cada item traz o link oficial para conferir.
- Integrações como WhatsApp e Meta exigem cadastro e, às vezes, CNPJ e verificação. Isso nenhum kit pula por você.
- macOS não é testado oficialmente.

---

## 🤝 Contribuir

O projeto é gratuito e **não aceita dinheiro**. A troca é conhecimento: terminou um projeto? Conte como foi, quais
ferramentas usou, que prompt funcionou, onde a IA enrolou e onde você quase desistiu. Você assina com seu nome, um
codinome ou fica anônimo, e nunca enviamos nem pedimos credenciais. Toda contribuição passa por revisão de
privacidade, segurança e direitos antes de entrar.

👉 [Contar como foi](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml) ·
[Guia de contribuição](CONTRIBUTING.md)

---

## ⚖️ Licença e créditos

Código e textos originais sob [MIT com Commons Clause](LICENSE): use, adapte e venda o que você **criar** com o kit,
mas não venda o próprio kit nem cobre acesso a ele. Versões até a v2.2.0 continuam só MIT. Skills de terceiros mantêm a licença de seus autores, listadas em
[créditos de terceiros](docs/legal/creditos-de-terceiros.md). O catálogo externo só aponta links oficiais e não
copia nada. Ícones de marcas: [Simple Icons](https://simpleicons.org) (CC0).

[Licenças](docs/legal/licencas.md) · [Créditos](docs/comunidade/creditos.md) · [Segurança](.github/SECURITY.md) · [Mudanças](CHANGELOG.md)

<p align="center"><sub>Criado por <strong>Kanex</strong>. Aprimorado por quem chegou até o fim e contou como foi.</sub></p>
