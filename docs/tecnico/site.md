# Portal oficial Kanex Snowball

O portal foi publicado pela primeira vez a partir da `main` em `c0574a6`. Em 8 de dezembro de 2026, o último deploy confirmado pelo GitHub Pages usava `b4ea7b5`. A página inicial e o catálogo JSON responderam HTTP 200. Os caminhos `skills.html`, `instalar.html` e `direcoes.html` responderam HTTP 404 nessa publicação. [Portal público](https://kanexxxxx.github.io/Kanex-Snowball/) · [Primeira publicação](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47886967867)

## Gerar e abrir

Execute `python ferramentas/gerar_site_dados.py` na raiz. Aponte um servidor HTTP local para `site/` e carregue a página. O HTML, o CSS, o JavaScript, a ilustração e o catálogo usam caminhos relativos para funcionar sob `/Kanex-Snowball/`.

O site usa o mesmo comando de início do README e do guia inicial. Os guias e formulários apontam para o repositório oficial. A interface começa em tema escuro e guarda a escolha de tema no navegador. O vídeo da abertura começa pelo controle de reprodução e pausa fora da tela ou ao mudar de aba. A demonstração interativa respeita a preferência por movimento reduzido.

## Fontes dos dados

| Informação | Fonte e comportamento |
|---|---|
| Skills, agentes e ferramentas | [Índice da biblioteca](../../recursos/indice.json), classificado por categoria. |
| Modelos e conhecimento | [Catálogo de modelos](../../models/catalogo.json) e [índice de conhecimento](../../knowledge/indice.json). |
| Pacotes | Listas em [pacotes/](../../pacotes/), um arquivo por pacote. |
| Data e revisão do catálogo | Registradas no JSON pelo gerador. Um build de checkout limpo inclui o SHA. |
| Estrelas, forks, issues e PRs abertos | API pública do repositório. `open_issues_count` inclui issues e PRs. Se a consulta falhar, aparece uma mensagem de indisponibilidade e o catálogo continua acessível. |
| Instalações e usuários ativos | Sem medição. |

## Publicação

Em Settings → Pages, a fonte é **GitHub Actions**. O [workflow](../../.github/workflows/pages-portal.yml) empacota `site/` em um job e publica no ambiente `github-pages` em outro. O fundador pode gerar o artefato em uma branch de revisão. Só a `main` publica. Em caso de falha transitória no deploy, reexecute o job de publicação para reutilizar o artefato do build.

Após executar o workflow na revisão aprovada, abra a URL sem login e confira CSS, JavaScript, catálogo, busca, comando e os links dos guias e da comunidade.

## Verificação do pacote

Gere o catálogo e execute `tar -czf github-pages.tar.gz -C site .` para montar um pacote local equivalente ao diretório entregue ao workflow. Extraia em uma pasta chamada `Kanex-Snowball` e sirva a pasta que a contém. Assim os caminhos relativos são testados sob o mesmo prefixo do GitHub Pages.

O pacote local da recuperação passou no Chrome a 320, 390 e 1280 px, nas 14 páginas de conteúdo. A verificação conferiu 39 referências locais e 159 caminhos no repositório. Foram testadas as abas por teclado, o menu móvel, a persistência do tema, a abertura e o fechamento da ficha de skill com retorno de foco, a busca e os filtros de catálogo. O botão da instalação copiou `.\snowball.exe doctor`. O vídeo da ponte avançou no navegador e pausou quando saiu da tela. O deploy público da recuperação depende do merge aprovado e do acionamento do workflow pelo fundador.
