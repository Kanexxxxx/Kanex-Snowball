<div align="center">

<img src="assets/brand/hero.svg" width="100%" alt="❄️ Kanex Snowball">

[🚀 Começar](COMECE-AQUI.md) · [🧩 Biblioteca](recursos/README.md) · [🤝 Contribuir](CONTRIBUINDO.md) · [🛡️ Segurança](SECURITY.md) · [⚖️ Licenças](LICENCAS.md) · [💙 Apoiar](APOIE.md)

</div>

# ❄️ Kanex Snowball

> O conhecimento que compartilhamos gratuitamente deve servir para construir oportunidades, não para transformar a generosidade coletiva em propriedade comercial de terceiros.

**Criado por um. Aprimorado por muitos. Construído para todos.**

[![Estrelas](https://img.shields.io/github/stars/Kanexxxxx/Kanex-Snowball?style=flat-square&label=Estrelas)](https://github.com/Kanexxxxx/Kanex-Snowball/stargazers) [![Issues](https://img.shields.io/github/issues/Kanexxxxx/Kanex-Snowball?style=flat-square&label=Issues)](https://github.com/Kanexxxxx/Kanex-Snowball/issues) [![Licença vigente MIT](https://img.shields.io/badge/licen%C3%A7a_vigente-MIT-2563eb?style=flat-square)](LICENSE)

| 🚀 Comece | 🧩 Explore | 🤝 Participe |
|---|---|---|
| [Instalação](COMECE-AQUI.md) | [Catálogo](recursos/README.md) | [Compartilhe conhecimento](CONTRIBUINDO.md) |
| [Exemplos](exemplos/tres-pessoas.md) | [Pacotes](pacotes/README.md) | [Feedback](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=problema.yml) |
| [Arquitetura](docs/23-arquitetura-da-biblioteca.md) | [Atualizações](CHANGELOG.md) | [Apoio voluntário](APOIE.md) |

> [!NOTE]
> O projeto está em desenvolvimento. O [portal oficial](docs/SITE-OFICIAL.md) está em planejamento e a proposta anti-revenda ainda não está vigente. A licença MIT e os termos individuais continuam aplicáveis.

**Comece pela ideia. Baixe só o que o seu projeto vai usar.**

Imagine que você conserta coisas em casa e quer criar um canal sem mostrar o rosto. Você já sabe ajustar uma porta que raspa, mas ainda precisa descobrir se vale explicar o conserto, gravar só a transformação ou fazer uma série de problemas de apartamento. O Snowball pede uma referência que você gosta, confere o que você consegue gravar e monta um primeiro teste. Nesse caso, pode ser um vídeo de 22 segundos que começa com o rangido e termina com a porta fechando em silêncio. Você consegue avaliar a ideia no celular antes de montar um estúdio ou pagar por voz artificial.

> Coragem é colocar uma ideia à prova e aprender antes que o medo decida por você.

## Pegue o agente primeiro

Cole esta mensagem na IA que você já usa.

> ATIVAR AGENTE. Leia https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/ATIVAR.md e siga o protocolo do repositório. Prepare e comprove o ambiente antes de me entrevistar ou analisar minha referência. Minha ideia é ____. Referência, se houver: ____.

Se a sua IA não abre links, abra [AGENTE.md](AGENTE.md) e cole o texto. Se ela só conversa pelo celular, a primeira entrega pode ser um roteiro, um teste de ideia ou uma lista de cortes. Se ela tem terminal no seu PC ou em uma máquina remota, pode preparar uma pasta de projeto e executar os scripts que você escolher. [Guia completo](COMECE-AQUI.md)

### Para quem usa terminal

Baixe [setup/biblioteca.py](setup/biblioteca.py). Use Python 3.9+ e Git no terminal. O primeiro comando cria uma pasta nova com os recursos de canal faceless. O segundo procura por função. O terceiro mostra o que uma instalação futura acrescentaria.

```text
python biblioteca.py --atualizar ativar MeuCanal canal-dark
python biblioteca.py buscar "legendas transcrição"
python biblioteca.py instalar MeuCanal qa-completo --simular
```

Em macOS ou Linux use `python3` quando o comando `python` estiver ausente. Para carregar Claude Code, abra a pasta do projeto. Outras IAs podem ler `AGENTE.md` e seguir a passagem. [Como consultar, instalar e desfazer](COMECE-AQUI.md#terminal-pesquisar-e-instalar)

### Você mandou um vídeo de referência

A IA primeiro comprova que o repositório foi consultado e o ambiente preparado. Depois extrai da referência a ação, o ritmo, a voz, a montagem e a função de cada elemento. Para um piloto 3D, comece pela ação mais difícil e por uma prova de voz no idioma do canal. A revisão do MP4 inclui a leitura em tela pequena, a entrega da promessa e o sincronismo com o áudio real. [Protocolo do piloto](docs/25-piloto-audiovisual.md) · [Retrospectiva dos erros encontrados](docs/26-retrospectiva-do-piloto.md)

## A biblioteca vive no GitHub

A primeira consulta baixa índices de metadados. Quando você escolhe um pacote ou um recurso individual, o instalador baixa a seleção na revisão consultada e grava o que entrou. Um agente pode voltar ao catálogo durante uma nova etapa, sem trazer junto a biblioteca das outras áreas. Uma atualização da biblioteca fica disponível para consulta e o projeto conserva suas edições locais.

O catálogo dá acesso a procedimentos, agentes, ferramentas, modelos de IA, conectores, folhas de revisão e scripts. A vistoria registra a procedência quando verificável e identifica o material que ainda precisa de validação na fonte. [Biblioteca pesquisável](recursos/README.md) · [Procedência e licenças](LICENCAS.md)

## O que o primeiro teste precisa provar

| Sua ideia | O resultado que dá para testar primeiro |
|---|---|
| Um canal faceless | A promessa aparece no primeiro plano e se cumpre no último. Uma pessoa entende a ação com o som desligado. |
| Um post ou carrossel | Cada peça entrega uma informação ou uma ação que faz sentido naquela rede. |
| Um site | Alguém encontra o serviço certo e consegue solicitar atendimento no celular. |
| Um jogo | Uma pessoa entende a primeira ação e consegue vencer, falhar e reiniciar. |
| Uma API ou automação | Um cenário válido funciona, um caso inválido explica o erro e repetir a entrada preserva o resultado correto. |

Cada projeto tem um perfil, um orçamento e uma nota de passagem. O Snowball pergunta pelo gosto da pessoa, compara uma referência apreciada com uma rejeitada e registra o que torna a entrega específica. Isso orienta voz, visão, ritmo, visual e revisão. A escolha pode ser uma voz gravada no celular, uma IA local ou uma ferramenta paga dentro do teto escolhido. [Exemplos completos](exemplos/tres-pessoas.md) · [Pacotes por objetivo](pacotes/README.md) · [Qualidade e gosto](docs/18-qualidade-e-gosto.md)

O Snowball surgiu de experiências de Kanex com vídeo, animação, sites, jogos e automações. O que viaja para o seu projeto é a forma de testar e corrigir. [História dos moldes](docs/20-do-outro-lado-da-ideia.md) · [Arquitetura](docs/23-arquitetura-da-biblioteca.md) · [Histórico de versões](CHANGELOG.md)
