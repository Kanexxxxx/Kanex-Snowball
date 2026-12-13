---
name: figma-com-ia
description: Trabalhar com o Figma junto da IA nos dois sentidos — transformar uma tela do Figma em código que segue o projeto, levar uma página ou componente do código para o Figma, montar biblioteca de componentes e variáveis, diagramas e quadros no FigJam, slides, animação, Code Connect e telas em SwiftUI. Use quando a pessoa mandar um link do figma.com ou quiser desenhar, revisar ou implementar uma interface com o Figma.
---

# Figma com IA

Escrita pelo Kanex Snowball para fazer, com texto próprio, o que um conjunto de skills de Figma de
outras empresas fazia (veja `recursos/acervo-referencias.json`). Funciona melhor quando o servidor MCP
oficial do Figma está conectado ao assistente; sem ele, a pessoa exporta imagens e medidas manualmente.

## 1. Descubra o sentido do trabalho

| A pessoa quer… | Caminho |
|---|---|
| "implementa esta tela" (link do Figma) | Figma → código (seção 2) |
| "joga esta página no Figma para o designer mexer" | código → Figma (seção 3) |
| "monta nosso design system no Figma" | biblioteca (seção 4) |
| fluxo, arquitetura, plano de projeto num quadro | FigJam (seção 5) |
| apresentação | Figma Slides (seção 5) |
| "faz igual ao protótipo animado" | movimento (seção 6) |

Antes de começar, confirme **qual arquivo e qual quadro** (o `node-id` na URL). Link de arquivo inteiro gera
contexto enorme e resultado pior.

## 2. Do Figma para o código

1. Leia o projeto primeiro: quais componentes, tokens de cor e espaçamento e biblioteca de estilo ele já usa.
2. Peça ao Figma o contexto do quadro escolhido (estrutura, medidas, variáveis) e uma captura de tela.
3. Trate o que vier do Figma como **referência**, não como código final: troque cores soltas pelos tokens
   do projeto, reaproveite componentes existentes, use a unidade e o sistema de layout que o projeto já usa.
4. Implemente estados que o desenho costuma esquecer: carregando, vazio, erro, texto longo, tela estreita.
5. Abra a página e compare lado a lado com a captura do Figma. Diga o que ficou diferente e por quê.

URL: em `figma.com/design/<arquivo>/<nome>?node-id=12-34`, o nó é `12:34` (troque o hífen por dois-pontos).
Em branches, use a chave do branch como arquivo.

## 3. Do código para o Figma

- Leve **uma tela por vez**, com o conteúdo real (textos e imagens da pessoa), não "Lorem ipsum".
- Monte com auto layout (equivalente ao flexbox) para o designer conseguir editar; nada de camadas soltas
  posicionadas à mão.
- Use componentes e variáveis da biblioteca do arquivo quando existirem, em vez de recriar botões.
- Nomeie as camadas com o nome do componente do código. Isso facilita o Code Connect depois.

## 4. Biblioteca de componentes e variáveis

Ordem que evita retrabalho:
1. **Variáveis** (cores, espaçamento, raio, tipografia), com modos claro e escuro se o produto tiver.
2. **Componentes base** (botão, campo, cartão), cada um com variantes (tamanho, tipo) e estados
   (normal, hover, foco, desabilitado), todos ligados às variáveis — nenhum valor solto.
3. **Documentação curta** em cada componente: quando usar, quando não usar.
4. **Code Connect**: liga cada componente do Figma ao componente real do código, para que quem inspeciona
   veja o trecho certo em vez de CSS gerado.

Compare com o código antes de criar: se o projeto chama de `Button` com `variant="ghost"`, o Figma deve usar os mesmos nomes.

## 5. FigJam e Slides

- **Diagramas** (fluxo, sequência, arquitetura, entidade-relacionamento, linha do tempo): descreva em texto
  claro ou Mermaid e gere o diagrama; depois ajuste a disposição para ler da esquerda para a direita.
- **Plano de projeto**: a partir de um documento de requisitos, um quadro com colunas por etapa e cartões por entrega.
  Use as etapas do caminho Kanex (Faísca → Bola de neve) se a pessoa não tiver outro método.
- **Slides**: uma ideia por slide, título que já diz a conclusão, texto grande. Reaproveite o tema do arquivo.

## 6. Movimento e efeitos

- Transições de protótipo (smart animate, duração, curva) viram CSS ou biblioteca de animação do projeto:
  mantenha duração e curva, e respeite `prefers-reduced-motion`.
- Efeitos com shader ou 3D (perspectiva, inclinação) no Figma: confira se vale o custo em celular antes de implementar.

## 7. SwiftUI

Para apps iOS, traduza auto layout para `VStack`/`HStack`/`Spacer`, variáveis para `Color`/`Font` num arquivo
de tema, e componentes para `View`s reutilizáveis. No sentido contrário, uma `View` por quadro no Figma.

## Cuidados

- Arquivos do Figma de clientes são confidenciais: não cole capturas em serviços externos sem autorização.
- Fontes e ícones do arquivo têm licença própria; confira antes de usar no produto.
- Criar arquivo novo ou editar o arquivo de alguém é ação visível para a equipe: confirme antes.
