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

## Exemplo

Cena: uma bola de futebol cai de uma prateleira, quica na mesa e para nos pés de uma criança.

1. Bola, prateleira, mesa e criança como formas cinza simples (esfera, cubos, cápsula).
2. Câmera a 1,20 m de altura, lente de 35 mm, e uma luz de área.
3. Três poses renderizadas a 25% (480 × 270): a queda, o quique na mesa e a bola parada nos pés.

| Pose | Problema a 390 px | Ajuste |
|---|---|---|
| queda | a bola se confunde com a prateleira escura | câmera 20° mais baixa, contra a parede clara |
| quique | a bola atravessa 2 cm da mesa no quadro 34 | colisão ajustada e chave corrigida |
| pés | a criança fora do quadro | lente de 28 mm |

Cada render de previs levou 8 s. Só depois da aprovação entraram os materiais e as 256 amostras.

## Como conferir

- [ ] As três poses foram vistas no tamanho do celular.
- [ ] Nenhum objeto flutua nem atravessa outro.
- [ ] Os renders de teste estão em resolução e amostras baixas.
- [ ] Modelos de terceiros, se houver, têm licença registrada.

## Não faça

- texturizar antes de aprovar o movimento;
- render em resolução cheia para testar enquadramento;
- usar modelos 3D de terceiros sem licença registrada.
