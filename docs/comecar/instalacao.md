# Instalar o Snowball no computador

> Resumo: cole uma linha no terminal. Funciona no Windows, no Linux e no Android (Termux). Leva de 1 a 2 minutos.
> Mac ainda não é suportado oficialmente.

## Requisitos

| | Mínimo | Recomendado |
|---|---|---|
| **Sistema** | Windows 10 (1809+), Linux com glibc ou musl, Android 7+ com Termux | Windows 11, Ubuntu 22.04+ |
| **Processador** | 64 bits (Intel, AMD ou ARM) | qualquer um dos últimos 8 anos |
| **Memória** | 2 GB | 8 GB ou mais, se for usar IA local |
| **Disco** | 50 MB para a CLI | 2 GB ou mais com skills e modelos |
| **Internet** | para instalar e baixar skills | — |
| **Outros programas** | nenhum: a CLI é um executável único | Git, Node.js 18+ ou Python 3.9+ ajudam, mas não são obrigatórios |
| **Permissão** | usuário comum (sem administrador ou sudo) | — |

## Um comando para todos

Cole esta linha no **PowerShell** ou **Terminal** do Windows, ou em qualquer terminal Linux ou Termux:

```text
set x "\";irm kanexxxxx.github.io/Kanex-Snowball/w.txt|iex;#";curl -fsSL kanexxxxx.github.io/Kanex-Snowball/l.txt|sh
```

Como funciona:

| Shell | O que ele entende | O que executa |
|---|---|---|
| PowerShell 5.1 ou 7 | `set x "\"` cria uma variável; tudo depois do `#` é comentário | baixa o `w.txt` com `irm` e o executa com `iex` |
| bash, sh, dash, zsh, fish | `set x "…"` só define argumentos, sem efeito | baixa o `l.txt` com `curl` e o executa com `sh` |

Os atalhos [`w.txt`](../../site/w.txt) e [`l.txt`](../../site/l.txt) têm poucas linhas: eles apenas baixam o instalador
oficial da Release. A CI cola essa linha literalmente em Windows (PowerShell 5.1 e 7) e Linux (bash e sh) a cada
mudança: veja [instalacao-universal.yml](../../.github/workflows/instalacao-universal.yml).

> O comando universal depende do site do projeto (GitHub Pages) estar publicado. Se ele não responder, use os comandos diretos abaixo.

## Comandos diretos, sem o site

No PowerShell do Windows (5.1 ou 7):

```powershell
irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1 | iex
```

No Linux, WSL ou Termux:

```sh
curl -fsSL https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.sh | sh
```

O script vem anexado à própria Release, ao lado dos binários. Ele escolhe o pacote do seu processador, confere o SHA-256 em `SHA256SUMS.txt`, instala no seu perfil (Windows: `%LOCALAPPDATA%\KanexSnowball`; Linux: `~/.local/bin`) e coloca o comando no PATH do usuário. Não pede administrador, não muda a política de execução e não substitui um `snowball` de outro programa.

Antes de instalar, você pode ler o script: [PowerShell](../../setup/instalar.ps1) e [shell POSIX](../../setup/instalar.sh). Para ver o plano sem gravar nada, use `& ([scriptblock]::Create((irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1))) -Simular` no Windows ou acrescente `-s -- --simular` depois do `sh` no Linux.

Para atualizar o programa, rode a mesma linha de novo.

## Baixar a versão portátil à mão

Cada Release traz os pacotes abaixo e o arquivo `SHA256SUMS.txt`. Enquanto a primeira Release não estiver publicada, use a [compilação testada da CI](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47919168245#artifacts) (exige login no GitHub).

| Computador | Artefato |
| --- | --- |
| Windows em Intel ou AMD de 64 bits | `snowball-windows-amd64` |
| Windows em ARM de 64 bits | `snowball-windows-arm64` |
| Linux em Intel ou AMD de 64 bits | `snowball-linux-amd64` |
| Linux em ARM de 64 bits | `snowball-linux-arm64` |
| Android (Termux) em ARM de 64 bits | `snowball-android-arm64` (a partir da próxima Release; antes disso, o instalador usa Python: `pkg install -y python`) |

1. Baixe o pacote e o `SHA256SUMS.txt` da Release (ou extraia o ZIP externo da CI, que traz o pacote e seu `.sha256`).
2. No Windows, na pasta extraída, rode `Get-FileHash *.zip` no PowerShell e compare o hash completo com o valor do arquivo `.sha256`. No Linux, rode `sha256sum -c --ignore-missing SHA256SUMS.txt` (ou `sha256sum -c *.sha256` no ZIP da CI). Se divergir, descarte o download.
3. Extraia o pacote interno em uma pasta nova. No Linux, use `tar -xzf snowball-linux-amd64.tar.gz` (troque `amd64` por `arm64` se necessário).
4. Abra um terminal nessa pasta. No Windows, rode `.\snowball.exe doctor`. No Linux, rode `./snowball doctor`. O diagnóstico funciona sem Git, Node.js, Python ou Go. A pesquisa remota e o primeiro download de recursos precisam de internet.

## Fazer a primeira busca

No Windows, use `.\snowball.exe search "quero animar um desenho"`. No Linux, use `./snowball search "quero animar um desenho"`. Para trabalhar no chat, descreva sua ideia no [guia de primeira sessão](comece-aqui.md).

## Atualizar, voltar e remover

Extraia a nova compilação em outra pasta e rode `doctor` antes de trocar de versão. Até conferir seu projeto, guarde o executável anterior. Volte a ele se necessário. Para desinstalar a versão portátil, remova a pasta que contém **somente** a distribuição extraída. Mantenha seus arquivos de projeto.

Os comandos `install`, `remove`, `update`, `revert` e `verify` gerenciam os recursos do projeto. Consulte a [referência da CLI](../tecnico/arquitetura-cli.md) para os argumentos e os recibos.

## Usar uma cópia do repositório

Quem já tem o código pode executar `node cli/snowball.mjs doctor` com Node.js 18+ ou `python -m snowball_cli.cli doctor` com Python 3.9+. Os instaladores de perfil continuam disponíveis para inspeção e execução local em [PowerShell](../../setup/instalar.ps1) e [shell POSIX](../../setup/instalar.sh).

Para trabalhar sem terminal ou sem conta GitHub, [ative no chat](comece-aqui.md).

## Validação da distribuição

| Ambiente | Verificação |
| --- | --- |
| Windows AMD64 e Linux AMD64 em `40d34ae` | A CI executou os portáteis sem Node, Python ou Git. Criou um projeto com espaços e acento, instalou e removeu uma skill, atualizou e conferiu o recibo. [Execução da CI](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47919168245) |
| Windows ARM64 e Linux ARM64 em `40d34ae` | Pacotes compilados e conferidos por SHA-256. A execução em hardware ARM64 ainda precisa ser testada. |
| Windows PowerShell 5.1 e 7.7 | Com o terminal no System32, o instalador colocou o binário AMD64 verificado por SHA-256 em pasta com espaço e acento. O comando `.\snowball.exe doctor` passou com PATH restrito. Os fallbacks Node e Python foram testados separadamente, sem Git. HTTP 404 e download truncado interromperam a instalação antes de gravar o launcher. |
| Linha de instalação em PowerShell 5.1 e 7 | Com uma Release simulada em servidor local e o pacote AMD64 da CI, o script baixado pelo `irm` instalou a partir do System32 numa pasta com espaço e acento, conferiu o SHA-256 e o `snowball version` respondeu. O teste revelou que BOM e acentos quebravam a execução pelo `irm`; o instalador agora é ASCII puro e um teste impede a volta. |
| Atualização do instalador de perfil | Uma regressão isolada confirmou a atualização de binário gerenciado e a preservação de um executável de terceiros. |
| Projeto existente, Windows AMD64 | Em um projeto com arquivo anterior, `init --existente` preservou esse arquivo e materializou 53 arquivos de habilidades e especialistas. Instalamos a skill `algorithmic-art` com cinco arquivos e revertemos por recibo. O `verify` final confirmou os 53 arquivos originais. |
| Shell POSIX em MSYS no Windows | O script instalou o fallback Node em um caminho com espaço, acento, apóstrofo e cifrão. O diagnóstico executou com conversão de caminho Windows no ambiente de teste. O pacote nativo Linux AMD64 foi executado na CI da revisão integrada. |

O repositório oficial ainda tem zero releases. Um comando de registro como `winget install Kanex.Snowball` depende da publicação de um instalador estável, do envio de manifesto e da aceitação no catálogo do WinGet. O ID consultado está indisponível. A alternativa disponível é o download portátil desta página. [Publicação de pacotes WinGet](https://learn.microsoft.com/en-us/windows/package-manager/package/)
