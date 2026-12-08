# Usar o Snowball no computador

## Baixar a versão portátil

A compilação de 7 de dezembro de 2026 passou nos testes da revisão `40d34ae`. Entre no GitHub, abra a execução abaixo e procure **Artifacts** ao fim da página. O GitHub informa expiração em 7 de março de 2027. A distribuição permanente depende da publicação da primeira release. [Baixar a compilação testada](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47919168245#artifacts)

| Computador | Artefato |
| --- | --- |
| Windows em Intel ou AMD de 64 bits | `snowball-windows-amd64` |
| Windows em ARM de 64 bits | `snowball-windows-arm64` |
| Linux em Intel ou AMD de 64 bits | `snowball-linux-amd64` |
| Linux em ARM de 64 bits | `snowball-linux-arm64` |

1. Extraia o ZIP externo do GitHub em uma pasta sua, como Downloads. Dentro dele há um pacote e seu arquivo de conferência `.sha256`.
2. No Windows, na pasta extraída, rode `Get-FileHash *.zip` no PowerShell e compare o hash completo com o valor do arquivo `.sha256`. No Linux, rode `sha256sum -c *.sha256`. Se divergir, descarte o download.
3. Extraia o pacote interno em uma pasta nova. No Linux, use `tar -xzf snowball-linux-amd64.tar.gz` (troque `amd64` por `arm64` se necessário).
4. Abra um terminal nessa pasta. No Windows, rode `.\snowball.exe doctor`. No Linux, rode `./snowball doctor`. O diagnóstico funciona sem Git, Node.js, Python ou Go. A pesquisa remota e o primeiro download de recursos precisam de internet.

## Fazer a primeira busca

No Windows, use `.\snowball.exe search "quero animar um desenho"`. No Linux, use `./snowball search "quero animar um desenho"`. Para trabalhar no chat, descreva sua ideia no [guia de primeira sessão](../COMECE-AQUI.md).

## Atualizar, voltar e remover

Extraia a nova compilação em outra pasta e rode `doctor` antes de trocar de versão. Até conferir seu projeto, guarde o executável anterior. Volte a ele se necessário. Para desinstalar a versão portátil, remova a pasta que contém **somente** a distribuição extraída. Mantenha seus arquivos de projeto.

Os comandos `install`, `remove`, `update`, `revert` e `verify` gerenciam os recursos do projeto. Consulte a [referência da CLI](ARQUITETURA-CLI.md) para os argumentos e os recibos.

## Usar uma cópia do repositório

Quem já tem o código pode executar `node cli/snowball.mjs doctor` com Node.js 18+ ou `python -m snowball_cli.cli doctor` com Python 3.9+. Os instaladores de perfil continuam disponíveis para inspeção e execução local em [PowerShell](../setup/instalar.ps1) e [shell POSIX](../setup/instalar.sh).

Para trabalhar sem terminal ou sem conta GitHub, [ative no chat](../COMECE-AQUI.md).
