# Kanex Snowball

**Criado por um. Aprimorado por muitos. Construído para todos.**

Tem uma ideia de canal, site, jogo ou negócio e travou na primeira decisão? Comece pelo Diretor. Ele prepara o ambiente, entende o que você quer mostrar ou resolver e consulta a biblioteca no GitHub para instalar só os recursos necessários. O foco inicial é produção faceless, da primeira prova de direção à revisão de voz e imagem. A mesma estrutura serve para testar uma partida, um formulário ou um processo de venda.

> Quem põe uma ideia à prova arrisca uma tentativa. Quem espera a certeza deixa a dúvida decidir o projeto inteiro.

## Pegue o agente primeiro

Cole esta mensagem na IA que você já usa.

> ATIVAR SNOWBALL. Leia o protocolo em https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/ATIVAR.md e a instrução AGENTE.md vinculada nele. Use o Kanex Snowball nesta tarefa. Prepare e comprove o ambiente antes de me entrevistar ou analisar minha referência. Mostre a revisão e o comprovante de ativação. Se estiver sem terminal, diga quais etapas ficam pendentes. Minha ideia é ____. Referência, se houver: ____.

Se a sua IA não abre links, abra [AGENTE.md](AGENTE.md) e cole o texto. Se ela só conversa pelo celular, a primeira entrega pode ser um roteiro, um teste de ideia ou uma lista de cortes. Se ela tem terminal no seu PC ou em uma máquina remota, pode preparar uma pasta de projeto e executar os scripts que você escolher. [Guia completo](COMECE-AQUI.md)

### Para quem usa terminal

Baixe [setup/biblioteca.py](setup/biblioteca.py). Use Python 3.9+ e Git no terminal. O primeiro comando cria e diagnostica uma pasta nova para seu canal. O segundo pesquisa a biblioteca. O terceiro mostra o que a instalação de uma especialidade acrescentaria.

```text
python biblioteca.py --atualizar ativar MeuCanal canal-dark
python biblioteca.py buscar "legendas transcrição"
python biblioteca.py instalar MeuCanal qa-completo --simular
```

Em macOS ou Linux use `python3` quando necessário. O padrão é Claude Code. Escolha `--ambiente codex`, `--ambiente gemini`, `--ambiente antigravity` ou `--ambiente portatil` conforme a IA e confira a descoberta no próprio assistente. [Como consultar, instalar e desfazer](COMECE-AQUI.md#terminal-pesquisar-e-instalar) · [Compatibilidade verificada](docs/29-compatibilidade.md)

### Você mandou um vídeo de referência

Imagine um canal que mostra pequenos consertos de apartamento. Se a referência prende a atenção com uma consequência prática, teste uma cena que começa no rangido de uma porta e termina com ela fechando em silêncio. A IA precisa observar e marcar os cortes da referência antes de propor a cena. Na prova de voz, compare sua gravação, uma rota local e uma opção paga quando couber no orçamento. Ouça a frase junto do primeiro corte e veja se o resultado funciona no celular. Para 3D, prove primeiro a ação que sustenta a cena. [Protocolo do piloto](docs/25-piloto-audiovisual.md) · [Retrospectiva dos erros encontrados](docs/26-retrospectiva-do-piloto.md)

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

Cada projeto tem um perfil, um orçamento e uma nota de passagem. O Agente pergunta pelo gosto da pessoa, compara uma referência apreciada com uma rejeitada e registra o que torna a entrega específica. Isso orienta voz, visão, ritmo, visual e revisão. A escolha pode ser uma voz gravada no celular, uma IA local ou uma ferramenta paga dentro do teto escolhido. [Exemplos completos](exemplos/tres-pessoas.md) · [Pacotes por objetivo](pacotes/README.md) · [Qualidade e gosto](docs/18-qualidade-e-gosto.md)

## Por que existe

Kanex experimentou vídeo, animação, sites, jogos e automações. Vários projetos pararam quando a IA seguia com uma cena ou uma interface que parecia pronta, mas perdia a intenção do começo. O Kanex Snowball reúne o que ajudou a retomar esses projetos. Uma aprovação fica ligada à versão conferida. Uma referência vira decisões que você consegue questionar. Um erro corrigido pode virar um teste que outras pessoas reaproveitam.

A missão é transformar experiências individuais em conhecimento coletivo para que qualquer pessoa consiga desenvolver a própria ideia. A contribuição é voluntária e Kanex é o fundador e responsável pela governança. [História dos moldes](docs/20-do-outro-lado-da-ideia.md) · [Diretor Universal](docs/28-diretor-universal.md) · [Governança](GOVERNANCE.md) · [Identidade oficial](IDENTIDADE.md) · [Licenças](LICENCAS.md)

## Explore por necessidade

| Decisão | Onde olhar |
|---|---|
| A IA ignorou o link ou quer começar sem preparar a pasta | [Contrato de ativação](ATIVAR.md) |
| Preciso de voz PT-BR, edição manual ou processar só o que meu PC aguenta | [Voz local](docs/31-modelos-locais.md) · [Edição e dispositivo](docs/19-ia-editor-e-dispositivo.md) |
| Quero entender direitos, regras da plataforma e monetização | [Plataformas e riscos](docs/17-plataformas-e-riscos.md) |
| Quero aproveitar um código ou molde sem trazer material de outro projeto | [Modelos de projetos](modelos/README.md) · [Procedência e licenças](LICENCAS.md) |
| Quero retomar em outra IA com pouco contexto | [Diretor](docs/28-diretor-universal.md) · [Contexto](docs/21-contexto-e-rotina.md) |
| Quero conferir o que teve teste reproduzível | [Matriz de aceitação](docs/32-aceitacao.md) · [Auditorias](docs/30-matriz-de-auditorias.md) · [Histórico de versões](CHANGELOG.md) |
| Quero documentar um erro para que outras pessoas consigam evitá-lo | [Da experiência ao procedimento](docs/33-experiencias-em-procedimentos.md) · [Como contribuir](CONTRIBUINDO.md) |
