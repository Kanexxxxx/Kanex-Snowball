---
name: interface-sem-desleixo
description: Tirar o "jeitão de rascunho" de uma interface já feita — espaçamento, hierarquia, tipografia e estados; corrigir acessibilidade (rótulos, teclado, foco, contraste); metadados de compartilhamento e SEO; animação que trava; revisar contra diretrizes de interface web; escrever um DESIGN.md do produto; fazer várias versões diferentes de um mesmo pedaço; e mapear interações a partir de um vídeo de tela. Use ao revisar ou polir UI existente.
---

# Interface sem desleixo

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que várias skills de qualidade de UI sem licença
aberta faziam (veja `recursos/acervo-referencias.json`). Complementa a Lei 2 do `AGENTS.md`: nada genérico.

## 1. Comece pela evidência do próprio produto

Antes de "melhorar", leia o que já existe: cores, fontes, espaçamentos e componentes usados. Melhorar é deixar
**coerente com o produto**, não trocar pelo seu gosto. Se não houver padrão, proponha um (seção 6) e peça aprovação.

## 2. Passada básica (15 minutos, maior ganho)

- **Espaçamento** numa escala só (4, 8, 12, 16, 24, 32, 48…). Valores quebrados (13px, 27px) denunciam desleixo.
- **Hierarquia**: um título claro por tela, no máximo três tamanhos de texto na mesma área; peso e cor fazem o resto.
- **Alinhamento**: tudo alinhado a uma grade; nada "quase" alinhado.
- **Comprimento de linha** de texto entre 45 e 75 caracteres.
- **Estados**: hover, foco, ativo, desabilitado, carregando, vazio, erro. Tela vazia diz o que fazer em seguida.
- **Consistência**: o mesmo botão primário em todo lugar; um só estilo de cantos e sombras.

## 3. Acessibilidade (não é opcional)

- Todo campo com `<label>`; todo botão só com ícone com nome acessível (`aria-label`).
- Navegável só pelo teclado: Tab em ordem lógica, foco **visível**, Esc fecha modal, foco volta ao botão que abriu.
- Contraste mínimo 4,5:1 para texto normal e 3:1 para texto grande e ícones (WCAG AA).
- Use o elemento certo (`button` para ação, `a` para navegação) antes de pensar em ARIA.
- Imagens com `alt` que diz o que importa (decorativas com `alt=""`).
- Alvo de toque com ao menos 44×44 px no celular.
- Teste com o leitor de tela do sistema por 5 minutos; você vai achar o que nenhuma lista pega.

## 4. Metadados

- `<title>` e `<meta name="description">` únicos por página.
- Open Graph (`og:title`, `og:description`, `og:image` 1200×630) para o link ficar bonito no WhatsApp e redes.
- `lang` no `<html>`, `viewport`, favicon, `canonical` quando houver URLs duplicadas.
- Confira colando o link num validador de prévia ou mandando para si mesmo no WhatsApp.

## 5. Animação que não trava

- Anime só `transform` e `opacity`. Animar `width`, `height`, `top`, `left` ou sombra força recálculo de layout.
- Evite ler e escrever layout alternadamente em laço (layout thrashing); agrupe leituras, depois escritas.
- `will-change` só no elemento que vai animar, e tire depois.
- Duração entre 150 e 300 ms para interface; curvas de saída suaves.
- Respeite `prefers-reduced-motion`.
- Verifique no painel Performance do navegador: quadros longos em vermelho são o problema.

## 6. DESIGN.md do produto

Um arquivo na raiz que qualquer pessoa ou IA lê antes de mexer na interface:
cores (com nome e uso), tipografia (fontes, tamanhos, pesos), escala de espaçamento, raio e sombra, componentes
principais com quando usar, tom de voz dos textos, e **o que não fazer**. Extraia do código e das telas existentes;
não invente uma marca nova.

## 7. Várias versões de verdade

Quando a pessoa pede "uma tela de preços", ofereça **três direções realmente diferentes** (por exemplo: tabela densa
para comparar, cartões com uma recomendação em destaque, página de uma oferta só), não três cores do mesmo layout.
Explique para quem cada uma funciona e deixe a pessoa escolher.

## 8. Mapear interação a partir de um vídeo de tela

Assista quadro a quadro e anote: o gatilho (clique, rolagem, hover), o que se mexe, de onde para onde, duração
aproximada, curva, e o estado final. Uma tabela com uma linha por interação vira a especificação para implementar.

## 9. Revisão contra diretrizes

Ao revisar código de UI, aponte cada problema com arquivo:linha, o que a pessoa vê de errado e a correção.
Agrupe por gravidade: impede uso → atrapalha → acabamento.
