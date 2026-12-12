# Prova de movimento no Blender

## Abertura do README: a bola de neve

Em 9 de dezembro de 2026, a animação do topo do README foi refeita no Blender 5.2.2 LTS. A versão anterior (`assets/brand/ponte.gif`) era um movimento de câmera sobre uma foto parada e continua guardada no repositório.

A abertura atual do README e do portal é a animação 2D da marca, gerada por `ferramentas/animacao-marca/gerar.mjs`. Esta cena em Blender é a versão 3D anterior, guardada como exemplo de cena feita só com código. Ela conta a ideia do projeto. Numa noite de neve, uma bola pequena rola da esquerda para a direita. Ela cresce a cada volta, recolhe pontos dourados e deixa no chão um sulco com um fio dourado. Dois rastros mais antigos, de quem passou antes, chegam do fundo e se juntam ao caminho dela. Geometria, materiais e luz são criados pelo próprio script, sem ativos de terceiros.

```text
blender -b --factory-startup --python-exit-code 2 --python modelos/projetos/bola_de_neve.py -- MinhaAbertura --previa
blender -b --factory-startup --python-exit-code 2 --python modelos/projetos/bola_de_neve.py -- MinhaAbertura
```

A prévia renderiza os quadros 1, 60 e 120 em 640 × 360, em poucos segundos. A sequência inteira tem 150 quadros em 1280 × 720 a 24 fps, em Eevee com desfoque de movimento, e levou cerca de 2 minutos numa RTX 4060. As saídas publicadas são `assets/brand/bola-de-neve.mp4` (H.264), `bola-de-neve.gif` (640 px, 12 fps) e o pôster `bola-de-neve.jpg`, usado quando o sistema pede menos movimento.

O que foi conferido quadro a quadro:

- **Giro coerente com o deslocamento.** O ângulo de cada quadro é a distância percorrida dividida pelo raio, em torno do eixo perpendicular ao caminho. Os pontos dourados deixam o giro visível.
- **Contato com o chão.** A bola afunda 7% do raio na neve. O sulco termina sob ela, sem vão.
- **Leitura sem som.** Começo pequeno e longe, crescimento visível no meio, rastros que se juntam no fim.

Erros que apareceram nas prévias e como foram resolvidos:

- **A cena ficava bege.** A névoa volumétrica do mundo, com sombra volumétrica, absorvia toda a luz da lua, e só as luzes de área quentes chegavam. A névoa virou um céu em degradê.
- **O script caía em Filmic quando o AgX existia.** O script agora tenta AgX direto.
- **A câmera de trás escondia o rastro.** Ela virou um travelling lateral.

## Cena do Snowball pelo MCP

Em 8 de dezembro de 2026, o Codex criou e salvou a cena **O que cada um deixa na neve** no Blender 5.2.2 LTS pelo MCP. A bola facetada ganha um aro a cada passagem. A câmera fixa permite ver se os aros ficam no chão até o contato. A segunda versão corrige a inclinação prematura observada na primeira prova. A cena usa geometria, materiais e iluminação próprios. O render em lote usa a CLI do Blender.

Em uma instância descartável já conectada ao MCP, execute este código pela ferramenta de Python do Blender, trocando os caminhos conforme o ambiente. Escolha uma pasta de destino que ainda não exista.

```python
import runpy
from pathlib import Path

produzir = runpy.run_path("modelos/projetos/neve_em_camadas.py")["produzir"]
produzir(Path("MinhaCenaSnowball"))
```

Renderize com `blender -b MinhaCenaSnowball/neve.blend -a`. Confira os quadros 1, 24 e 48, o contato dos aros com o piso e a silhueta. O método vem da [skill de pré-visualização local](../../skills/blender-previs-local/SKILL.md).

Se o status do conector indicar protocolo desatualizado, compare a versão instalada com a exigida pelo servidor. Use a versão do add-on que acompanha o conector ativo, reinicie o Blender e conecte o servidor pelo painel **MCP for Blender**. A prova usou o protocolo 19 em 8 de dezembro e a conexão ficou restrita a `127.0.0.1:9876`. O número de protocolo depende da versão do conector.

## Ensaio anterior de leitura de movimento

Comece com uma ação que pode falhar de modo visível. Este exemplo usa uma peça quadrada com uma marca azul assimétrica. O desenho permite conferir se o giro revela uma face diferente e se o vínculo da marca ao corpo se mantém.

1. Confira que a câmera ativa enquadra a peça e que o destino está livre.
2. Rode no Blender em segundo plano e examine os três quadros antes de pedir uma animação completa.

```text
blender -b --factory-startup --disable-autoexec --python-exit-code 2 --python modelos/projetos/blender_prova_de_movimento.py -- MinhaProva
```

3. Compare a orientação e a legibilidade da marca no início, no meio e no fim. Se a posição cair fora do quadro, corrija câmera ou escala e renderize em outra pasta.
4. Abra `prova.blend`, mova o cursor da linha do tempo e verifique a mesma trajetória. Registre o motor e a versão usados.

O exemplo adapta o procedimento de referência, enquadramento e conferência de fotogramas observado no material atribuído a Finn Ardley. Os objetos e o script são originais. Receitas, ativos, exemplos de criadores, dependências e hooks do pacote de origem exigem confirmação individual de procedência antes de redistribuição. O caminho testável usa Blender local, com o MCP como opção para uma cena descartável após escolher uma versão adequada. [Render pela linha de comando](https://docs.blender.org/manual/en/latest/advanced/command_line/render.html) · [Integração MCP de terceiros](https://github.com/ahujasid/mcp-for-blender)

O ensaio no Blender 5.2.2 LTS produziu um arquivo editável e três quadros PNG de 480 × 480. O servidor MCP local não respondeu e o conector apontou divergência de protocolo com o add-on instalado. A prova usa a CLI e preserva o ambiente do Blender aberto.


## Revisão por componente

A coletânea local atribui os guias e as receitas a Finn Ardley e inclui um kit audiovisual separado. A análise encontrou licenças individuais no lockfile de dependências. A titularidade e a licença de redistribuição da coletânea e dos ativos seguem sem confirmação.

| Componente | Origem, dependências e licença | Uso no Snowball e teste |
|---|---|---|
| Fluxo de trabalho e triagem | Guia da coletânea atribuída a Finn. Blender, referências autorizadas e CLI ou integração MCP compatível. Licença do guia sem confirmação. | O [piloto audiovisual](video-piloto.md) define a prova curta. A cena original deste guia aplica o procedimento em três quadros e foi renderizada pela CLI. |
| Receitas de cenas e formatos | Receitas e workflows da coletânea para produto, papel, mapa e letreiros, entre outros. Podem exigir imagens, fontes e modelos com licenças próprias. | As skills de [pré-visualização](../../skills/scenario-blender-previs-storyboard/SKILL.md) e [pipeline de ativos](../../skills/pipeline-de-assets-3d/SKILL.md) orientam cenários por objetivo. As receitas ficaram como referência de estudo. |
| Câmera e luz | Manual técnico e guias de iluminação do kit de estúdio. Blender para o ensaio 3D e WebGL nos exemplos de código. Licença dos textos sem confirmação. | A [skill de luz e render](../../skills/scenario-blender-lighting-rendering/SKILL.md) orienta a iluminação. A prova checou câmera ortográfica, contraste de cor e legibilidade da ação com Workbench. A iluminação de produção exige uma prova própria. |
| Animação e verificação de câmera | Guias de câmera e timing e scripts de checagem de quadro, timeline e lógica. Parte do código depende de Node, TypeScript, Three.js e Remotion. Licença do motor sem confirmação. | A [prova original](../../modelos/projetos/blender_prova_de_movimento.py) testa início, transição e fim. A [skill de QA](../../skills/qa-cena-e-continuidade/SKILL.md) cobre continuidade. O motor externo ficou em análise estática. |
| Biblioteca de personagens, cenários e estilos | Fichas, JSON, rigs e exemplos do kit de estúdio. Fontes e ativos têm termos próprios. A autorização sobre esses ativos segue sem confirmação. | [Pipeline de ativos](../../skills/pipeline-de-assets-3d/SKILL.md) e [ficha de referência](../../skills/ficha-de-referencia/SKILL.md) tratam seleção e origem. A prova usa três objetos primitivos próprios. |
| Integração e render | Integração MCP e lançadores do kit. Os lançadores analisados chamam `npm install` e `npx`. Os marcadores do Markdown exigem recomposição antes de rodar. Licenças das dependências têm escopo individual. | A CLI local do Blender completou o teste. O MCP retornou indisponibilidade e divergência de protocolo na rodada anterior. Os lançadores externos ficaram em análise estática. |
| Ganchos de UGC | Kit de roteiros separado ao fim da coletânea, com exemplos de terceiros e titularidade sem confirmação. | A [skill de voz do criador](../../skills/voz-do-criador/SKILL.md) cobre escrita original. Os ganchos ficaram em análise documental. |

Para aplicar o procedimento a uma cena própria, escolha três instantes que possam mudar a leitura da ação e renderize com a câmera final. Confira a silhueta no quadro inicial, a transição no intermediário e o estado final. Se a luz puder esconder um detalhe essencial, use o mesmo quadro para comparar duas iluminações antes da sequência.
