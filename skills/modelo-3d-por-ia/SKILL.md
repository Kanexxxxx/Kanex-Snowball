---
name: modelo-3d-por-ia
description: Gerar modelos 3D a partir de texto ou imagem com serviços de IA (Tripo, Meshy, Rodin e parecidos, pela interface ou pela linha de comando) e deixá-los prontos para jogo, impressão 3D ou Blender — escolher o serviço, preparar a imagem, controlar custo, limpar a malha, reduzir polígonos, texturas, rig e exportação. Use quando a pessoa precisar de um objeto ou personagem 3D sem modelar do zero.
---

# Modelo 3D por IA

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que uma skill de linha de comando de um serviço de
geração 3D fazia (veja `recursos/acervo-referencias.json`). Os serviços mudam rápido; confira preço, limites e
termos de uso comercial antes de prometer.

## 1. Defina o destino primeiro

| Destino | Precisa de |
|---|---|
| jogo (Godot, Unity) | poucos polígonos, textura PBR, escala certa, rig se for personagem |
| impressão 3D | malha fechada ("watertight"), espessura mínima, sem textura |
| render/vídeo | detalhe e textura de alta resolução |
| protótipo para mostrar | qualquer coisa que dê a ideia |

## 2. Gerar

- **De imagem** costuma acertar mais que de texto: objeto centralizado, fundo liso, luz difusa, sem cortes; vistas
  frontal e lateral se o serviço aceitar várias.
- **De texto**: forma, material, estilo e o que não quer ("sem base, sem texto").
- Gere em qualidade de rascunho, escolha, e só então refine. Cada geração consome créditos: diga o custo antes.
- Pela linha de comando ou API: a chave fica em variável de ambiente; baixe o resultado em `.glb`.

## 3. Limpar no Blender

1. Importe o `.glb`; aplique escala e rotação (Ctrl+A); origem no pé do objeto.
2. **Malha**: remova pontos duplicados (Merge by Distance), feche buracos, recalcule normais.
3. **Polígonos**: modificador Decimate ou retopologia (QuadriFlow/remesh) até o orçamento do destino
   (um objeto de cenário de jogo: centenas a poucos milhares de triângulos).
4. **Textura**: se veio com a iluminação "assada" na cor, corrija ou repinte; para jogo, faça bake da versão detalhada na leve.
5. **Rig**: personagem humanoide pode usar auto-rig (Mixamo ou o do serviço) — confira os termos; teste uma animação.
6. Exporte `.glb` para jogos e web, `.stl`/`.3mf` para impressão.

## 4. Direitos

- Não gere personagem ou objeto protegido de outra marca, nem a partir de imagem de terceiros sem permissão.
- Leia os termos do serviço: alguns planos gratuitos tornam o modelo público ou proíbem uso comercial.
- Registre serviço, data e prompt/imagem de origem de cada modelo usado.
