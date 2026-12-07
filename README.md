<picture>
  <source media="(max-width: 600px)" srcset="assets/brand/hero-mobile.svg">
  <img src="assets/brand/hero.svg" width="100%" alt="">
</picture>

# Kanex Snowball

O Snowball ajuda a IA que você já usa a transformar uma ideia em um projeto verificável. Ele prepara uma pasta com orientações, agentes e skills para o primeiro teste. Você pode acrescentar recursos conforme o projeto avança.

[Início](#comece) · [Exemplos](#exemplos) · [Biblioteca](#biblioteca) · [Portal](#portal) · [Contribuição](#contribuição)

## Comece

Você precisa de internet e de **Python 3.9+** disponível como `python` no terminal (Windows, macOS ou Linux).

Cole o comando e informe onde criar seu projeto. Confira a pasta, a revisão e o pacote `descoberta` antes de confirmar com `s`.

```sh
python -I -c "import hashlib,sys,urllib.request; b=urllib.request.urlopen('https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/83d4f96d973526112da8826d3a3b49e16f790f44/setup/snowball.py',timeout=30).read(65537); hashlib.sha256(b).hexdigest()=='5bb3fd1432de080c8691936e8d1fd0006e892bfd3f8a0b438b7f6eb7fdaf93f8' or sys.exit('Falha de integridade do Snowball'); sys.argv[1:]=['--interativo','--sem-git']; exec(compile(b,'snowball.py','exec'),{'__name__':'__main__'})"
```

Abra a pasta criada no seu assistente e confira `.agente-local/ativacao.json`. O comprovante lista a revisão, as skills, os agentes e o diagnóstico local. Use o [guia da primeira sessão](COMECE-AQUI.md) para passar da instalação ao primeiro teste.

### Começar por um chat

Use o [modo chat](COMECE-AQUI.md#celular-ou-ia-no-navegador) se estiver no celular ou em um assistente sem terminal.

## Exemplos

| Ideia | Primeiro teste |
|---|---|
| Um canal de consertos com celular | Gravar um piloto curto que mostre onde a porta raspa e como a correção funciona. |
| Um site para agendar serviços | Completar um agendamento no celular e conferir o comportamento de um horário já ocupado. |
| Um jogo de plataforma | Jogar uma fase curta, testar a condição de falha e reiniciar sem perder o controle. |

[Três casos completos](exemplos/tres-pessoas.md) · [Critérios de qualidade](docs/QUALIDADE-SEM-GENERICIDADE.md)

## Biblioteca

Busque por objetivo no [catálogo](recursos/README.md) e veja os [pacotes instaláveis](pacotes/README.md). As [fichas de modelos](models/README.md) ajudam a comparar hardware e licenças. A [referência do instalador](docs/INSTALACAO-UNIFICADA.md) cobre simulação, pacotes adicionais e reversão.

## Portal

No [portal oficial](https://kanexxxxx.github.io/Kanex-Snowball/) você pode pesquisar a biblioteca, encontrar guias e acessar os canais de contribuição e apoio. O [registro do portal](docs/SITE-OFICIAL.md) descreve as fontes dos dados e a publicação.

## Contribuição

[Compartilhe um aprendizado ou proponha uma correção](CONTRIBUINDO.md). A curadoria é voluntária e a incorporação segue a [governança](GOVERNANCE.md). O projeto é gratuito e o [apoio](APOIE.md) é voluntário, com valor livre.

### Estado da entrega

O projeto segue em desenvolvimento. Veja as [verificações e pendências](PASSAGEM.md), a [compatibilidade por assistente](docs/29-compatibilidade.md) e o [histórico de mudanças](CHANGELOG.md). A [MIT](LICENSE) é a licença vigente do projeto. Consulte também as [licenças por componente](LICENCAS.md).
