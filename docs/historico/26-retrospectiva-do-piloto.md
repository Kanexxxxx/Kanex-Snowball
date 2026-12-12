# O que dois pilotos ensinaram sobre seguir uma referência

Esta retrospectiva foi reescrita a partir de uma conversa de teste, dos dois vídeos entregues, das folhas de contato e dos arquivos de montagem. Ela descreve o método e os defeitos. Os clipes, a transcrição e os quadros de terceiros permanecem no projeto de teste.

## Primeiro piloto

A conversa citou o repositório e a IA descreveu sua proposta, mas iniciou a produção sem evidência de ativação e sem assistir à referência. Ela identificou o tema pelo título e criou um vídeo de outra hipótese. As folhas verificadas mostram a diferença. A referência usa personagens atuando em cenários 3D e palavras curtas que mudam junto da fala. O piloto recorreu a imagens de cidade, casa, oceano e espaço com blocos de legenda. O estilo de ilustração poderia servir a outro roteiro, mas ficou distante da linguagem pedida.

O arquivo tem trilhas válidas, formato vertical e nível técnico medido. A voz foi apresentada como guia. Isso comprova um ensaio de montagem. A alegação de que o piloto foi validado contra a referência não tinha evidência de observação.

## Segundo piloto

A IA voltou ao material e criou uma animação 3D editável com ambientes, uma ação de personagem e legenda curta. As folhas de contato mostram aproximação visual real em relação à primeira tentativa. A direção ainda tinha pontos a rever. Três quadros representativos repetem painéis, o mesmo personagem central e poses parecidas. O cenário é bem menos específico do que o da referência. Uma placa reutiliza de perto a construção de humor da referência, motivo para inventar uma gag própria.

A revisão do script encontrou legendas distribuídas pela quantidade de caracteres e o comprimento das pausas. Essa estimativa não fornece timestamps da palavra falada. Um SRT intermediário contém um trecho que começa aos 3,923 s enquanto o anterior termina aos 3,973 s. Esse arquivo é auxiliar, então a sobreposição não prova por si só o defeito no MP4 final. Esses dois achados impedem declarar sincronia exata sem alinhar e conferir o master.

O segundo MP4 é 1080×1920, 30 fps, 21,43 s, com volume integrado de −15 LUFS e pico verdadeiro medido de −1,7 dBTP. A métrica mede o sinal. A naturalidade, a interpretação da fala e a inteligibilidade sobre a trilha precisam ser avaliadas por escuta competente.

## O que passou a ser exigido na entrega

| Falha observada | Verificação no novo fluxo |
|---|---|
| A IA respondeu como se tivesse usado o repositório | Revisão Git e registro local da ativação antes da entrevista |
| Resumiu o título como prova de estilo | Quadros por tempo, ação, fala ou lacuna demonstrável |
| Fez o vídeo inteiro antes de provar a linguagem | Uma ação com consequência e uma amostra de voz antes do render longo |
| Confundiu guia de voz ou timestamps estimados com entrega final | Identificação de provedor, modelo, idioma e método de sincronismo |
| Declarou sucesso só com o MP4 saudável | Revisão editorial com tempos, problemas e estado de cada camada |

[Ativação](../../AGENTS.md) · [Prova e checagem de piloto](../guias/video-piloto.md) · [Ficha de voz](../../templates/prova-de-voz.md)
