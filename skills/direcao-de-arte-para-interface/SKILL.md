---
name: direcao-de-arte-para-interface
description: Dar direção de arte de verdade a sites e apps para fugir do visual genérico de IA — escolher um estilo com intenção (editorial minimalista, brutalista, suave e acolhedor, técnico), redesenhar algo existente, transformar uma imagem de referência em código, gerar imagens de direção para web e mobile, montar kit visual de marca e criar sistema de design para ferramentas como o Google Stitch, sempre entregando código completo. Use quando a pessoa quiser uma interface com cara própria.
---

# Direção de arte para interface

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que várias variações de skills de "gosto" sem
origem confirmada faziam (veja `recursos/acervo-referencias.json`). O catálogo também tem a `taste-skill`
original com licença MIT; esta é a versão Kanex, ligada à Lei 2.

## 1. Gosto vem da pessoa, não de você

Peça 2 ou 3 sites, apps, revistas, lojas ou objetos de que ela gosta e 1 de que não gosta, e pergunte **por quê**.
"Gosto do site da padaria X porque parece feito à mão" vale mais que qualquer tendência.

## 2. Escolha uma direção e assuma

| Direção | Quando serve | Como se reconhece | Cuidado |
|---|---|---|---|
| Editorial minimalista | escritório, consultoria, portfólio, texto longo | tons quentes quase monocromáticos, serifa nos títulos, muito espaço, grade clara | virar "vazio" sem conteúdo forte |
| Brutalista | arte, música, moda, tecnologia com atitude | grade exposta, tipografia grande e crua, poucas cores chapadas, bordas duras | sacrificar legibilidade e acessibilidade |
| Suave e acolhedor | saúde, infantil, bem-estar, comunidade | cantos arredondados, cores pastel com um destaque, ilustração, sombras macias | ficar infantilizado |
| Técnico e preciso | ferramenta, painel, produto para desenvolvedor | fonte monoespaçada em detalhes, densidade alta, contraste forte, cor só para estado | parecer frio para leigos |
| Artesanal / local | comércio de bairro, comida, feito à mão | fotos reais da pessoa, textura, tipografia com personalidade, cores do lugar | fotos de banco estragam tudo |

Misturar duas direções sem intenção é o caminho mais curto para o genérico.

## 3. Decisões que tiram o "cheiro de IA"

- **Tipografia**: troque a fonte padrão por um par com contraste (serifa + sem serifa, ou uma display forte + uma
  de texto). Fontes com licença aberta (Google Fonts, Fontshare). Tamanhos com escala, não chutados.
- **Cor**: parta de uma cor que tenha sentido para a pessoa (da fachada, da embalagem, da cidade). Nada de gradiente
  roxo-azul por padrão.
- **Layout**: quebre os "três cards iguais"; use assimetria, uma seção que ocupa a tela, listas reais.
- **Conteúdo real**: textos, fotos e números da pessoa. Placeholder mascara problema de design.
- **Detalhe**: um gesto memorável (uma animação de entrada, um cursor, um selo, uma textura) — um só, bem feito.
- **Movimento**: com intenção (GSAP ou CSS), discreto, e respeitando `prefers-reduced-motion`.

## 4. Redesenhar algo existente

1. Capture as telas atuais e liste o que funciona (não jogue fora o que o público já reconhece, como logo e cor).
2. Aponte os 5 maiores problemas visuais com exemplo.
3. Proponha a direção (seção 2) com uma tela de amostra antes de refazer o site todo.
4. Refaça mantendo conteúdo, links e SEO.

## 5. De imagem para código

Quando a pessoa manda um print ou imagem gerada como referência: descreva a grade, a tipografia aproximada, as cores
(extraia os valores), os espaçamentos, e implemente com componentes reais e responsivos. Diga o que é inspiração e
não copie marca, ilustração ou texto de terceiros.

## 6. Imagens de direção e kit de marca

Para explorar antes de codar, gere imagens de direção (tela de celular, página web, peças de marca) com a ferramenta
de imagem disponível, usando a direção escolhida e o conteúdo real. Elas são esboço: o produto final é código e
arquivos editáveis. Kit de marca mínimo: logo em fundo claro e escuro, paleta com códigos, par de fontes, 3 aplicações.

## 7. Sistema para ferramentas de geração de tela

Para ferramentas que geram telas a partir de texto (como o Google Stitch), escreva um bloco de sistema de design
descritivo — cores com nome e uso, tipografia, espaçamento, raio, tom, exemplos do que fazer e não fazer — e reutilize
em todo pedido para as telas saírem coerentes.

## 8. Entregue inteiro

Não abrevie código com "// resto igual" ou "...". Entregue arquivos completos que rodam, ou diga claramente quais
partes ficaram de fora e por quê. Abra a página e confira em celular e computador antes de dizer que está pronto.
