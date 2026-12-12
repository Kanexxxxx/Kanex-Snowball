---
name: blender-previs-local
description: Testar câmera e leitura da ação em Blender.
---

# Testar câmera e leitura da ação em Blender

Antes de caprichar em material e luz, confira se **a ação se entende e a câmera mostra o que importa**. Previs é
isso: uma versão feia e rápida para decidir o enquadramento.

## Quando usar

- Antes de qualquer render demorado em Blender.
- Quando a cena tem movimento, contato com o chão ou objetos caindo.

## Passos

1. Use silhuetas e materiais cinza. Nada de textura.
2. Monte uma cena descartável com câmera e uma luz.
3. Renderize em 25% da resolução final só as **três poses-chave**.
4. Veja a 390 px de largura (tamanho de celular): a ação se lê?
5. Confira contato com o chão (nada flutuando) e se objetos não somem entre quadros.
6. Só depois de aprovar o movimento, aplique materiais e aumente as amostras.

## Se… então

| Se… | Então |
|---|---|
| a ação não se lê pequena | aproxime a câmera ou simplifique o fundo |
| o objeto flutua | ajuste a altura ou a física antes de seguir |
| o render de previs já é lento | reduza amostras e resolução mais ainda |
| não há Blender instalado | veja `docs/guias/blender.md` e peça autorização para instalar |

## Entrega

Os três quadros e a lista de ajustes de câmera ou pose. Salve o caminho na passagem do episódio.

## Não faça

- texturizar antes de aprovar o movimento;
- render em resolução cheia para testar enquadramento;
- usar modelos 3D de terceiros sem licença registrada.
