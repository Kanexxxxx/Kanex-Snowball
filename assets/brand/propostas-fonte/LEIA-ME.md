# Propostas de fonte para o nome e os títulos

O fundador achou a fonte anterior (Charter no banner, Bricolage Grotesque nos títulos) básica e genérica.
A amostra `amostra.png` comparou cinco fontes de licença livre (SIL OFL 1.1), todas baixadas do repositório
oficial do Google Fonts:

| Opção | Fonte | Caráter |
|---|---|---|
| A | Fraunces, eixo macio (`SOFT` 100, `WONK` 1) | serifada calorosa, de pontas arredondadas, como neve compactada |
| B | Caprasimo | gorda e redonda, de cartaz |
| C | Unbounded | redonda e tecnológica |
| D | Instrument Serif | editorial e fina |
| E | Young Serif | clássica, de livro |

**Em uso: C, Unbounded**, escolhida pelo fundador. Ela está nos títulos do portal, no nome que aparece no fim da animação e no banner.
Para trocar, substitua os arquivos em `assets/fonts/` e `site/fonts/`, ajuste o `@font-face` de `site/styles.css`
e rode `node ferramentas/animacao-marca/gerar.mjs`. Registre o crédito da fonte nova em
`ferramentas/gerar_creditos_terceiros.py`.
