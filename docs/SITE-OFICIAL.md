# Portal oficial Kanex Snowball

O [portal público](https://kanexxxxx.github.io/Kanex-Snowball/) foi publicado pela primeira vez a partir da `main` em `c0574a6`. O workflow é acionado manualmente pela conta do fundador e publica apenas da `main`. A atualização do comando único segue o fluxo de revisão do repositório. [Primeira publicação](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47886967867)

## Gerar e abrir

Execute `python ferramentas/gerar_site_dados.py` na raiz. Aponte um servidor HTTP local para `site/` e carregue a página. O HTML, o CSS, o JavaScript, a ilustração e o catálogo usam caminhos relativos para funcionar sob `/Kanex-Snowball/`.

O site usa o mesmo comando de início do README e do guia inicial. Os guias e formulários apontam para o repositório oficial. A interface segue o tema do dispositivo na primeira visita e respeita a preferência por movimento reduzido.

## Fontes dos dados

| Informação | Fonte e comportamento |
|---|---|
| Skills, agentes e ferramentas | [Índice da biblioteca](../recursos/indice.json), classificado por categoria. |
| Modelos e conhecimento | [Catálogo de modelos](../models/catalogo.json) e [índice de conhecimento](../knowledge/indice.json). |
| Pacotes | Listas em [pacotes/](../pacotes/), um arquivo por pacote. |
| Data e revisão do catálogo | Registradas no JSON pelo gerador. Um build de checkout limpo inclui o SHA. |
| Estrelas, forks, issues e PRs abertos | API pública do repositório. `open_issues_count` inclui issues e PRs. Se a consulta falhar, aparece uma mensagem de indisponibilidade e o catálogo continua acessível. |
| Instalações e usuários ativos | Sem medição. |

## Publicação

Em Settings → Pages, a fonte é **GitHub Actions**. O [workflow](../.github/workflows/pages-portal.yml) empacota `site/` em um job e publica no ambiente `github-pages` em outro. O fundador pode gerar o artefato em uma branch de revisão. Só a `main` publica. Em caso de falha transitória no deploy, reexecute o job de publicação para reutilizar o artefato do build.

Após executar o workflow na revisão aprovada, abra a URL sem login e confira CSS, JavaScript, catálogo, busca, comando e os links de guias e apoio. O [canal oficial de apoio](../APOIE.md) é voluntário e tem valor livre.
