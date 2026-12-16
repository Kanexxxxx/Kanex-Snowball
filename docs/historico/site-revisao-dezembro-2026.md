# Revisão do portal, 16 de dezembro de 2026

Pesquisa de referências, o que entrou no site, o que foi corrigido e como foi conferido.

## Referências pesquisadas e o que se aproveitou de cada uma

| Referência | O que mostra | O que virou no Snowball |
|---|---|---|
| [Magic Card (Magic UI)](https://magicui.design/docs/components/magic-card) e [Card Spotlight (Aceternity)](https://ui.aceternity.com/components/card-spotlight) | luz que segue o cursor e acende a borda do card | um fio de luz na borda das fichas do catálogo, no tom do setor, só com mouse; nada de roxo e azul padrão |
| [Scroll-triggered e scroll-driven animations (Chrome)](https://developer.chrome.com/blog/scroll-triggered-animations) e [guia do WebKit](https://webkit.org/blog/17101/a-guide-to-scroll-driven-animations-with-just-css/) | animação ligada à rolagem, só com CSS, com `@supports` | a abertura fica para trás ao rolar e os títulos "assentam" como neve; só onde o navegador suporta |
| [Cross-document view transitions (Chrome)](https://developer.chrome.com/docs/web-platform/view-transitions/cross-document) e o demo *Stack Navigator* | `pageswap` e `pagereveal` para dar direção à troca de página | `site/rumo.js`: adiante no menu, a página desce a encosta; voltando, sobe pelo mesmo sulco |
| [The Thumb Zone (Smashing)](https://www.smashingmagazine.com/2016/09/the-thumb-zone-designing-for-mobile-users) e [Bottom navigation em páginas móveis](https://smashingmagazine.com/2019/08/bottom-navigation-pattern-mobile-web-pages) | ações principais na parte de baixo da tela; alvos de 44 px ou mais | o menu do celular e do tablet virou uma gaveta que sobe de baixo, com alvos de 58 px, véu, Esc e arrastar para fechar |
| [Linear, decodificado](https://www.buildmvpfast.com/blog/linear-aesthetic-tokens-density-keyboard-first-ux-2026) | bordas finas e brilho contido em vez de sombra pesada | bordas de 1 px no tom do setor nos ícones; luz só onde há interação |
| [Cursor de neve (CodePen, loktar00)](https://codepen.io/loktar00/pen/CHpGo) e [cursor-effects](https://github.com/tholman/cursor-effects) | partículas de neve ligadas ao ponteiro | avaliado e **recusado**: o site já solta flocos ao copiar um comando; neve seguindo o cursor o tempo todo atrapalharia a leitura |
| Galerias (Awwwards, Godly, Dribbble, 21st.dev) | panorama do que está premiado | usadas como termômetro, não como molde; nada foi copiado |

## O que mudou

- **Menu em gaveta** (≤ 960 px): sobe de baixo, cada destino com uma linha do que tem lá ("uma linha no terminal",
  "conte como foi o seu"), entrada em cascata, fecha com Esc, toque no véu ou arrastando para baixo.
- **Catálogo:** a logo repetida em cada ficha deu lugar às iniciais no tom do setor, com um floquinho quando o item
  vem no kit; o selo "Kanex Snowball" virou "no kit" (as skills de terceiros não eram do Kanex); o requisito
  repetido em 980 fichas ("qualquer IA que leia Markdown…") passou a ser dito uma vez no topo do setor; nomes
  como "&lt;Questionnaire title&gt;" e "/receipts — …" foram limpos na geração (`ferramentas/gerar_vitrine.py`).
- **Esqueleto de carregamento** em gelo, com um reflexo que atravessa, no catálogo, skills, especialistas,
  modelos e pacotes.
- **Toque:** as fichas afundam de leve ao toque; o "passar por cima" não existe no celular e saiu de lá.
- **Celular:** o céu do topo das páginas internas encolhe e a busca do catálogo aparece na primeira tela.
- **Fontes no próprio site:** Atkinson Hyperlegible e JetBrains Mono deixaram o Google Fonts (recortes latinos,
  OFL, licenças em `site/fonts/`). O portal não pede mais nada ao Google, e o IP de quem visita não sai para lá.
- **Textos:** rodapé com a frase nova ("Para a ideia que você já começou e largou no meio") e o lema
  "Criado por Kanex. Melhorado por quem chegou até o fim e contou como foi." no lugar do "Criado por um.
  Aprimorado por muitos. Construído para todos.", que servia para qualquer projeto.

## Defeitos encontrados e corrigidos

| Defeito | Onde | Correção |
|---|---|---|
| topo passava 113 px da tela e cortava "Quem fez" | todas as páginas, tablet (820 px) | menu em gaveta a partir de 960 px |
| contraste insuficiente num título durante a entrada | início | animação começa com opacidade maior |
| 13 caixas de comando rolavam de lado sem foco de teclado | catálogo, instalação | `tabindex="0"` |
| títulos pulando de h1 para h3 | skills, documentação, licenças, comunidade | h2 de leitura de tela |
| página sem título principal | Quem fez | o nome do fundador virou o h1 |
| itens com nome-modelo ou com o comando no nome | catálogo | limpeza no gerador |
| fonte do Google travava a primeira pintura | todas | fontes servidas pelo site |

## Como foi conferido

- Chromium (Playwright) em 1440×900, 820×1180 com toque e iPhone 13, nas 16 páginas: sem estouro de largura e sem
  erro de JavaScript. Firefox e Safari não estavam disponíveis no ambiente de teste; tudo o que é novo tem
  detecção de suporte e, sem ela, o site se comporta como antes.
- Movimento reduzido e tema claro conferidos na gaveta, no catálogo e no início.
- axe-core (WCAG 2 A/AA e boas práticas) em 8 páginas, computador e celular: nenhuma violação depois das correções.
- Lighthouse, celular simulado, servido com compressão como no GitHub Pages: início 96, skills 91 (antes 75),
  catálogo 100; acessibilidade, boas práticas e SEO 100 nas páginas medidas.
- `python3 -m unittest discover -s tests` e `security/scanner.py site`: ok.
