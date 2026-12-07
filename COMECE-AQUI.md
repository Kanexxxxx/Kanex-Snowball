<img src="assets/brand/guia.svg" width="100%" alt="Guia de primeira sessão do Kanex Snowball">

# 🚀 Sua Primeira Sessão com o Kanex Snowball

Você não precisa saber programar, não precisa ter Python 3.9 instalado e nem precisa ter criado uma pasta antes. Escolha o caminho que faz sentido para você agora.

---

## 📱 Caminho 1 — Celular ou Chat de IA (Zero instalação, sem pasta)

Se você está no celular ou no chat (ChatGPT, Claude, Gemini, Codex, Antigravity), copie e cole esta mensagem:

```text
Atue usando o ecossistema Kanex Snowball (https://github.com/Kanexxxxx/Kanex-Snowball).
Ainda não criei uma pasta no computador (posso estar no celular ou chat local).
Siga estas regras:
1. Faça no máximo 5 perguntas objetivas para entender minha ideia, público e limite de custo/hardware.
2. Indique qual pacote de skills e especialistas do Snowball faz sentido (sem carregar tudo de uma vez).
3. Se estivermos num ambiente com arquivos, sugira criar uma nova pasta limpa para o projeto e confirme antes de gravar qualquer coisa.
Minha ideia inicial: [descreva sua ideia com suas palavras]
```

> 💡 Se o chat não conseguir abrir links da internet, envie os arquivos [`ATIVAR.md`](ATIVAR.md) e [`AGENTE.md`](AGENTE.md).

---

## 💻 Caminho 2 — Computador (Instalador Universal, qualquer pasta)

O instalador detecta automaticamente **Node.js 18+** *ou* **Python 3.9+** (não precisa ter os dois e não precisa de Git), pede sua confirmação antes de baixar qualquer arquivo e disponibiliza o comando `snowball` em qualquer pasta.

### Windows (PowerShell, sem administrador)

```powershell
$ErrorActionPreference='Stop'; $f=Join-Path $env:TEMP 'snowball-instalar.ps1'; Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.ps1' -OutFile $f; & $f
```

### macOS / Linux (sem `sudo`)

```sh
f="$(mktemp "${TMPDIR:-/tmp}/snowball-instalar.XXXXXX")" && curl -fsSL "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.sh" -o "$f" && sh "$f"; rm -f "$f"
```

### Depois de instalar (funciona em qualquer pasta)

```sh
snowball doctor
snowball search "quero criar um site ou video"
snowball init "minha ideia"
```

1. O `snowball doctor` mostra o que já existe no seu PC (Node, Python, Git, FFmpeg, Blender) sem exigir nada desnecessário.
2. O `snowball init` cria a pasta do projeto (ou configura uma pasta já existente se você usar `--existente`) e instala apenas o pacote certo.
3. Abra a pasta no seu assistente de IA e comece a trabalhar com `AGENTE.md` e `PASSAGEM.md`.

---

## 🔧 Caminho 3 — Rodar direto sem instalador remoto

Se você já baixou ou clonou o repositório:

```sh
# Com Node.js 18+ (zero dependências, sem Python)
node cli/snowball.mjs doctor
node cli/snowball.mjs init "meu projeto"

# Ou com Python 3.9+ / uvx
python -m snowball_cli.cli doctor
uvx --from git+https://github.com/Kanexxxxx/Kanex-Snowball snowball doctor
```

---

## 🧭 Próximos links úteis

- [Portal Oficial Interativo](https://kanexxxxx.github.io/Kanex-Snowball/) — explore 105 skills, 40 especialistas e comparador de hardware
- [Referência da Instalação Universal](docs/INSTALACAO-UNIFICADA.md) — detalhes técnicos, segurança e recuperação
- [Arquitetura da CLI Universal](docs/ARQUITETURA-CLI.md) — Node.js, Python e Go
- [Exemplos de primeira sessão](exemplos/tres-pessoas.md) · [Voltar ao README](README.md)
