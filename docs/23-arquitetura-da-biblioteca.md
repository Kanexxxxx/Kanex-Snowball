# Como o Agente usa a biblioteca

## O primeiro arquivo é o agente

O Agente é uma instrução portátil. A pessoa cola AGENTE.md num chat ou pede ao assistente para ler o arquivo no GitHub. O agente transforma a ideia em uma entrega e só então procura um recurso. No Claude Code há um caminho para instalar skills e agentes no escopo da pasta. No chat web, o mesmo processo resulta em uma nota, roteiro, briefing ou lista de cortes que a pessoa pode levar ao editor.

| Camada | O que contém | Quando ler |
|---|---|---|
| AGENTE.md | Perguntas, escolha de recursos, decisão criativa e revisão | Primeira sessão ou retomada sem instrução |
| Perfil local | Preferências duráveis, objetivo do projeto e critério de aceitação | Antes de planejar ou editar |
| Catálogo instalado/publicado | Entradas com diretório, licença e estado | Quando faltar uma capacidade ou a versão importar |
| Referências da vistoria | Nomes, classificação e estado de procedência | Quando não houver um recurso pronto |
| Modelo ou ferramenta | Material de trabalho de uma disciplina | Só na tarefa que precisar dele |
| PASSAGEM.md | Decisão aprovada, arquivos, teste, versão e próxima ação | Ao abrir ou encerrar uma sessão |

## O que vai pela rede

A consulta com terminal procura a revisão da `main`, baixa dois índices de metadados e guarda os resultados localmente. A busca ocorre no computador. O argumento de busca, o nome do projeto e seus arquivos ficam locais. Após um dia uma nova consulta tenta verificar a `main` novamente. `--atualizar` confere a versão de imediato. `--offline` usa a consulta anterior explicitamente.

Para instalar, o script baixa os arquivos de suporte e apenas os diretórios de skills e os agentes do pacote na revisão selecionada. Uma revisão fixada evita que a lista mude entre a busca e o download. A configuração do projeto registra a revisão usada. Retomar um trabalho costuma exigir apenas o perfil e a passagem, e o agente volta ao catálogo quando a próxima etapa precisa de algo.

## Por que há mais do que um estado de curadoria

O instalador usa arquivos com procedência aplicável e pacote publicado. Um manifesto localizado no computador pode indicar uma função relevante sem autorizar distribuição. Na vistoria jornalizada, um hash igual conta como cópia, e definições diferentes com o mesmo nome ficam como variantes. Recursos referenciados precisam de verificação na origem antes de entrar em um projeto.

Um cadastro novo identifica problema, etapa, licença, origem, versão, compatibilidade e critérios de validação. As instruções gerais de contribuição explicam o que pode ser publicado. Os recursos específicos do usuário seguem associados ao projeto que os autorizou.

## Decisões de implementação

- O núcleo fica em Markdown e Python padrão para funcionar com diferentes provedores. A integração com Claude Code fica em arquivos próprios.
- Entradas de projeto são arquivos de texto. Obsidian oferece busca e navegação opcionais sobre as mesmas notas.
- O projeto pode usar ferramenta manual, local ou API. Em cada caso o criador mantém o controle do custo e da publicação.
- A biblioteca se atualiza por consulta e a instalação é uma ação separada. A versão publicada de um pacote nunca substitui a edição local automaticamente.
