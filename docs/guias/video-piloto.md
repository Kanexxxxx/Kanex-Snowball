# Piloto audiovisual com prova de direção

O piloto decide se vale produzir uma série. Ele precisa mostrar a linguagem visual, a atuação e a voz escolhidas em um trecho curto com começo, mudança e consequência. Renderizar a 1080×1920 e tocar sem erro confirma um arquivo. A aprovação editorial depende daquilo que aparece e se ouve.

## 1. Ative a pasta antes de analisar a referência

Leia [o protocolo de ativação](../../AGENTS.md), confira `.agente-local/ativacao.json` e abra o perfil do canal. Os agentes iniciais ficam disponíveis na pasta de projeto. Use a evidência do diagnóstico para decidir por render no ambiente atual, montagem manual ou preparação numa máquina remota. Para Blender, procure o executável instalado antes de considerar um addon. Se for possível abrir e renderizar a cena pelo executável, a ponte ao vivo é opcional.

Registre a versão da biblioteca, o tipo de teste, as ferramentas disponíveis, a duração que pretende testar e o teto do criador. Um programa ausente por estar fora do PATH pode ser instalado ou escolhido explicitamente pela interface. Diferencie ausência, incompatibilidade e caminho ainda indeterminado.

## 2. Observe a referência em vez de adivinhar

Abra o vídeo ou peça um arquivo que o criador possa usar. Use quadros com tempo, fala observada ou transcrição e descrição de cortes. O título identifica o tema. Ele não demonstra animação, imagem, narração ou edição. Se só houver metadados, marque a referência como ainda inacessível. Um roteiro pode avançar se o criador optar por trabalhar sem aquela referência.

1. Veja a abertura, uma ação, a virada e o fecho. Registre tempos reais. Cubra o começo e o final mesmo quando o piloto for bem mais curto.
2. Identifique o recurso visual dominante. Pode ser atuação 3D, gravação de bancada, demonstração de interface, stop-motion ou foto com movimento. Descreva como o personagem ou objeto muda de estado. Se a ferramenta que produziu a referência não for comprovada, registre a aparência e sua hipótese.
3. Descreva o ambiente, a profundidade, materiais, figurino, relação entre plano e ação, desenho de luz e som. Observe legenda pelo tamanho lido em celular e pelo momento em que muda. Confira onde a tela da plataforma pode cobrir texto.
4. Associe a narração ao que a imagem entrega. Identifique o idioma e o registro, pausas que antecedem a consequência e palavras que precisam ser pronunciadas com naturalidade.
5. Preencha [a ficha por tempo](../../templates/referencia-audiovisual.md). Proponha a direção preservando técnicas gerais e mudando assunto, personagem, cenário, decisões de design e desfecho. Material autoral de terceiros não entra no piloto sem autorização.

| Se você observou… | Você pode testar… | Evidência para avançar |
|---|---|---|
| Ação física 3D e reação de um personagem | Cenário simples, personagem com silhueta própria, pose inicial e final, objeto mudando | Acontece algo mesmo com câmera parada |
| Narração com humor e legenda curta | Voz própria ou síntese autorizada no idioma, frase com pausa e três trechos curtos de legenda | As palavras vistas coincidem com a voz |
| Humor em placas e props | Placas que respondem ao evento daquele roteiro | Alguém entende por que a placa aparece sem ouvir a fala |
| Virada que muda o sentido da primeira ação | Gancho que abre uma pergunta e um desfecho que entrega consequência | A primeira e a última imagem contam juntas o que aconteceu |

## 3. Faça uma prova antes do render completo

Escolha o plano mais arriscado. Para 3D, faça o trecho onde o personagem toca, move ou enfrenta algo. Renderize um recorte leve. Compare imagem inicial, gesto, consequência e reação no ritmo de circulação. Se a cena precisa da narração para mascarar a falta de ação, replaneje. Se o tema depende de hipótese científica, dê contexto de ficção ou verifique as afirmações antes de transformá-las em roteiro factual.

Faça uma [prova de voz](../../templates/prova-de-voz.md) com a mesma frase em duas opções viáveis. Registre o que a pessoa pediu, onde a síntese executa, quais direitos e custos se aplicam e o motivo da escolha. Revise vogais, nomes, pausa, fim de frase e entonação. Um TTS pelo navegador ou por biblioteca que chama um serviço é remoto mesmo quando o script roda no PC. Voz-guia tem lugar no teste técnico. Para piloto editorial, faça a melhor amostra possível da voz combinada.

A preparação do ambiente e a prova são pequenas e reversíveis. Para uma direção já aprovada, rode sem interromper a cada arquivo. Pergunte se a decisão mudar a linguagem, exigir dinheiro ou usar insumos para os quais ainda não há autorização.

## 4. Alinhe som e legenda

Use timestamps emitidos pelo modelo de voz ou alinhamento do áudio realmente usado no master. Se recortar silêncio, aplique o deslocamento ao mapa temporal. Se substituir uma fala, recalcule. Compare pelo menos início e fim da fala e o momento de cada piada ou efeito crítico. O tamanho do texto serve para estimar duração numa prévia de roteiro. Ele não valida o instante da palavra falada.

Use `qa_legendas.py` no SRT com o texto aprovado. O script detecta tempos inválidos, sobreposições, velocidade de leitura e divergências de texto. Complete essa verificação olhando ou ouvindo os pontos selecionados. Leia no celular com controles da plataforma em mente. Música, efeitos e silêncio devem responder a ações. Confira a voz isolada e com trilha.

## 5. Use o comprovante para renderizar e entregar

Copie [piloto-evidencias.json](../../templates/piloto-evidencias.json) para a pasta do episódio. Preencha com caminhos relativos ao projeto. Inclua pelo menos três quadros distintos da referência observada, a prova visual e a prova de voz. Em caso de referência dispensada, registre a decisão da pessoa.

```text
python ferramentas/piloto_gate.py render fila/piloto/evidencias.json
python ferramentas/piloto_gate.py entrega fila/piloto/evidencias.json
```

A primeira chamada decodifica a prova visual, os quadros e a prova de voz. Reaproveitar uma imagem com nomes diferentes não satisfaz a evidência da referência. A segunda chamada mede o master com ffprobe e decodifica as trilhas com FFmpeg. Confira resolução, FPS, duração, conteúdo de voz e tempos no mesmo arquivo.

1. Rode `python -m core.diretor identificar prontos/piloto.mp4`. Use o `projeto_id`, `artefato` e `sha256` retornados no [modelo de relatório](../../templates/relatorio-piloto.json).
2. Faça um relatório para cada tipo, `visual`, `audio` e `legenda`. Inclua a pessoa responsável, o resultado e pelo menos dois tempos distintos com observação específica. Quando fizer outra exportação, refaça a revisão do arquivo alterado.
3. Para legenda, indique o SRT em `legenda.evidencia`, o texto aprovado em `legenda.falas_esperadas` e o JSON em `legenda.relatorio`. No JSON `legenda`, acrescente `sha256_legenda` e `alinhamento`, uma lista ordenada de objetos com `inicio` e `fim` em segundos observados para cada bloco de fala. O gate exige diferença de até 250 ms nas duas extremidades de cada bloco. O QA também confere texto, sobreposições, leitura e duração. Se a pessoa dispensar legenda, registre a decisão editorial e marque `sem-legenda-aprovado` na ficha.

O resultado `corrigir` pede reparo antes da entrega e tem código 2. `prévia com pendência` tem código 3 e indica audição editorial em aberto. Código 0 indica que o gate encontrou as evidências exigidas. A atuação, o sentido da cena, a pronúncia e o gosto do público continuam sendo decisões de revisão.

## 6. Entregue na versão certa

Abra o master. Analise todas as transições, o plano da virada e o último segundo. Registre o que foi revisto, qual ferramenta produziu o quê, defeitos restantes, duração e tipo de revisão de som. Identifique o arquivo editável quando existir. Inclua roteiro, legenda, ficha de direitos, texto de publicação e próximo teste.

Se faltar uma verificação, entregue como prévia e indique a pendência. Se houver falha, gere uma revisão identificada, faça a mesma comparação e preserve a versão anterior. O vídeo final do piloto só pode ser descrito como conferido depois que o arquivo, a promessa, a imagem, a voz e o alinhamento tiverem evidências correspondentes.

**Continue em** [licenças e plataforma](../historico/17-plataformas-e-riscos.md), [checagem de vídeo](../historico/12-qa-de-video.md), [edição, dispositivo e nuvem](../guias/ia-editor-e-dispositivo.md) ou [a retrospectiva de um piloto](../historico/26-retrospectiva-do-piloto.md).
