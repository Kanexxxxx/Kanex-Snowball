---
name: criativos-por-ia
description: Produzir imagens e vídeos com plataformas de geração por IA (Higgsfield, Dreamina, Kling, Runway e parecidas) mantendo identidade — kit de marca, ensaio de produto, cards de marketplace, miniatura de YouTube, vídeo explicativo, personagem consistente e página simples — com controle de custo e de direitos. Use quando a pessoa quiser criar material visual com IA para um produto, canal ou marca.
---

# Criativos por IA

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que as skills de uma plataforma de geração
de imagem e vídeo faziam (veja `recursos/acervo-referencias.json`). Vale para qualquer plataforma; os nomes
de modelos e presets mudam toda semana, então confira na plataforma antes de prometer um resultado.

## 0. Custo primeiro

- Quase toda plataforma cobra por crédito. Antes de gerar, diga **quanto custa** cada tentativa e quantas
  tentativas você pretende fazer. Vídeo custa muito mais que imagem.
- Faça rascunho barato (imagem, resolução menor, modelo rápido) e só depois a versão final.
- Nunca gere em lote sem a pessoa aprovar o orçamento. Registre o gasto em `.agente-local/custos.md`.

## 1. Kit de marca antes de qualquer peça

Sem isso, cada imagem sai de um jeito e a marca some. Reúna:
- 3 a 5 referências visuais que a pessoa ama e 1 que ela detesta (com o porquê);
- paleta (2 cores principais + 1 de destaque) e a fonte, se existir;
- o produto real fotografado com luz de janela, fundo liso, vários ângulos — vale mais que qualquer prompt;
- uma frase de tom ("artesanal e quente", "técnico e limpo").

Gere uma **folha de estilo** (uma imagem com paleta, texturas e exemplos) e use-a como referência em tudo depois.

## 2. Peças e como pedir cada uma

| Peça | O que importa | Armadilha |
|---|---|---|
| Ensaio de produto | o produto idêntico ao real (use a foto como referência, não só texto) | IA "melhora" o rótulo e inventa letras |
| Cards de marketplace | fundo branco ou cenário simples, produto grande, sem texto inventado | regras de cada marketplace (fundo, proporção) |
| Miniatura de YouTube | um rosto ou objeto grande, contraste, no máximo 3 palavras (adicione o texto depois, num editor) | texto gerado pela IA sai com erro |
| Vídeo explicativo | roteiro de 15 a 30 s primeiro, cena por cena; depois gere cada cena | gerar tudo de uma vez e não conseguir ajustar |
| Personagem consistente | uma imagem de referência aprovada, reutilizada em toda geração (ou treino de identidade se a plataforma oferecer) | mudar roupa e rosto a cada cena |
| Página simples | conteúdo e oferta escritos pela pessoa; a IA só monta | página bonita sem informação de contato ou preço |

Escreva prompts com: sujeito, ação, cenário, luz, lente/enquadramento, estilo e o que **não** quer.
Mas a referência visual pesa mais que dez adjetivos.

## 3. Depois de gerar

- Olhe de perto: mãos, texto, logotipo, proporção do produto. Corrija ou gere de novo só a parte errada (edição/inpainting).
- Coloque texto, preço e logotipo num editor (Canva, Photopea, CapCut), nunca peça para a IA escrever.
- Teste com uma pessoa do público: "o que você entende desta imagem em 2 segundos?".

## 4. Direitos e honestidade

- Não gere rosto de pessoa real, celebridade, marca de terceiros ou personagem protegido.
- Para usar o rosto da própria pessoa (avatar, identidade treinada), confirme que é ela e que ela autoriza.
- Leia os termos da plataforma sobre uso comercial do que foi gerado; alguns planos gratuitos não permitem.
- Em anúncio, não mostre resultado que o produto não entrega. Algumas plataformas de anúncio exigem marcar conteúdo gerado por IA.
- Guarde o prompt e a plataforma usada de cada peça final (em `.agente-local/decisoes.md`), para refazer e para provar origem.
