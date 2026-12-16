# Comece aqui

Escolha onde você está agora. As duas formas levam ao mesmo lugar: uma IA que **pergunta sobre a sua ideia**
e te acompanha até ela estar pronta.

| Onde você está | O que fazer | Tempo |
|---|---|---|
| 📱 **No celular**, ou sem instalar nada | colar uma mensagem no chat da IA | 10 segundos |
| 💻 **No computador** (Windows ou Linux) | colar um comando no terminal | 1 a 2 minutos |
| 🤖 **No Android, com terminal** (Termux) | colar o mesmo comando do computador | 1 a 3 minutos |

---

## 📱 No celular ou em qualquer chat de IA

Abra o ChatGPT, Claude, Gemini, Copilot, DeepSeek ou outro e cole:

```text
Leia e siga: raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/AGENTS.md
Não descreva o arquivo. Comece me perguntando sobre a minha ideia.
```

Se você já sabe o que quer, acrescente uma terceira linha: `Minha ideia: …`.

**O que deve acontecer:** a primeira resposta é uma pergunta sobre a sua ideia, e não uma explicação do projeto.
Se a IA começar a descrever pastas, recursos ou "o que ela pode fazer", responda **"pergunta primeiro"**.

**Se a IA disser que não consegue abrir links, ou se ela for uma versão gratuita com pouca memória:** abra a
[versão curta](../../AGENTS-CURTO.md), copie o texto a partir da linha e cole no chat. Ela tem 13 regras e cabe
em qualquer IA. A completa também pode ser anexada: baixe o [AGENTS.md](../../AGENTS.md) (no GitHub, botão
"Download raw file").

**Se a IA responder como se tivesse lido, mas não fizer pergunta nenhuma:** ela provavelmente não abriu o link.
Pergunte "você conseguiu abrir o arquivo?" e, se não, use a versão curta.

**Só tem celular e a ideia precisa de login, banco de dados ou pagamento?** Leia antes
[só com o celular](../guias/so-com-celular.md): ele diz o que dá para fazer no aparelho e o que vai exigir mais.

---

## 💻 No computador: um comando para Windows e Linux

Abra o terminal e cole **esta mesma linha**, seja qual for o sistema:

```text
set x "\";irm kanexxxxx.github.io/Kanex-Snowball/w.txt|iex;#";curl -fsSL kanexxxxx.github.io/Kanex-Snowball/l.txt|sh
```

- **Windows:** abra o **Terminal** ou o **PowerShell** (menu Iniciar, digite "PowerShell"). Não use o Prompt de Comando antigo (cmd).
- **Linux:** qualquer terminal (bash, zsh, sh ou fish).
- **Android:** instale o Termux pela F-Droid, rode `pkg install -y curl` e cole a linha.

Depois, abra um terminal novo e rode `snowball doctor` para conferir.

**Por que a mesma linha funciona nos dois:** o começo, `set x "…"`, faz o PowerShell executar a parte do Windows
e tratar o resto como comentário. Já o bash e o sh guardam esse começo como texto sem efeito e executam a parte do Linux.
Nos dois casos, o atalho baixa o instalador oficial da Release do GitHub, que confere o SHA-256 antes de instalar.
Detalhes e alternativas em [instalação](instalacao.md).

---

## Depois de instalar

Na pasta onde você quer o projeto:

```sh
snowball init MinhaIdeia
```

Abra a pasta `MinhaIdeia` no assistente que você usa (Claude Code, Codex, Gemini CLI, Cursor, Antigravity ou outro)
e diga **"vamos começar"**. A IA vai ler o `AGENTS.md` do projeto e perguntar sobre a sua ideia.

**Voltando a um projeto?** Abra a mesma pasta e diga **"continuar"**. A IA lê o `PASSAGEM.md` e retoma de onde parou.

---

## Precisa de ajuda?

- [Primeira conversa: exemplos de como a IA deve se comportar](primeira-conversa.md)
- [Glossário: o que significa cada termo](glossario.md)
- [Abrir uma dúvida ou relatar um problema](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=problema.yml)
