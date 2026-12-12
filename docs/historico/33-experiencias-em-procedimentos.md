# Da experiência ao procedimento

Uma correção vale como aprendizado quando alguém consegue reconhecer o problema em outro projeto e testar a solução. Registre o pedido inicial, a interpretação, o artefato entregue, o retorno da pessoa, a alteração e o resultado conferido. As sessões e os documentos de origem ficam no ambiente autorizado. O [procedimento de curadoria](../comunidade/curadoria.md) descreve como preparar uma proposta pública voluntária.

## Como cruzar uma conversa com o projeto

1. Comece pelo evento que mudou a direção. Pode ser um piloto recusado, uma interface revista no celular ou uma tarefa interrompida entre dois assistentes. Anote o estágio em que aconteceu.
2. Ligue a decisão a um arquivo, uma versão e, se houver, um marcador de tempo. Uma aprovação de voz em WAV só vale para aquela prova. Uma reclamação sobre uma tela deve identificar a rota, tema e tamanho de tela em que surgiu.
3. Diferencie a descrição da pessoa, a alegação do assistente e o que existe no artefato. Uma conversa pode dizer que cinco trechos foram corrigidos. A conferência pede identificação e evidência de cada trecho antes de contar cinco correções.
4. Escreva a reprodução mais curta com dados sintéticos. Informe o resultado esperado, a falha que o teste deve acusar e a situação em que essa regra pode dar falso positivo.
5. Vincule o aprendizado a uma ação. Para uma falha mecânica, acrescente um teste. Para uma divergência de gosto, melhore a entrevista e registre onde a preferência se aplica. Para decisão editorial, prepare uma prova comparável na próxima produção.

## Padrões que viraram procedimento

| Situação encontrada | Como o problema se revela | Procedimento aplicável | Limite |
|---|---|---|---|
| Piloto com referência inacessível | A IA descreve o tema a partir do título e produz outra linguagem visual | Exigir momentos observados, registrar o que está inacessível e produzir uma prova da ação decisiva. [Guia do piloto](../guias/video-piloto.md) | A observação pode depender de material que o criador possa fornecer. |
| Lote de animação com identidade inconsistente | O figurino muda no meio da mesma ação, mesmo quando cada clipe parece utilizável sozinho | Conferir uma ficha vigente, limpar conflitos de instrução, aprovar os pontos que precisam de continuidade e verificar as bordas dos cortes. [QA de continuidade](../../skills/qa-cena-e-continuidade/SKILL.md) | Mudanças narrativas explícitas de figurino podem ser corretas. |
| Resposta de máquina divergente da intenção | O áudio toca e a legenda troca uma palavra que muda a ação | Mantê-los separados, registrar a diferença no tempo observado e ouvir o trecho de novo. [Prova local](../guias/modelos-locais.md) | Um erro de transcrição pode existir mesmo com a fala correta. |
| Serviço externo ainda não exercitado | A simulação produz um evento, mas o fluxo de entrada real ainda não foi observado | Exercitar simulador e integração como evidências distintas. Registrar o evento recebido e o efeito que aparece na interface. [Matriz de aceitação](32-aceitacao.md) | Uma integração externa depende de credenciais autorizadas e do ambiente do provedor. |
| Revisão visual sobre build antiga | Uma foto mostra um problema, e a tela publicada já mudou | Catalogar ambiente, versão, rota, zoom e modo de cor. Reproduzir o defeito antes de editar e rever a tarefa do visitante depois. [Qualidade e gosto](../essencia/gosto-e-identidade.md) | Uma reprodução falha em outro navegador não encerra o caso. |
| Troca de ferramenta no meio do projeto | O assistente retoma pelo título e repete trabalho ou promete uso de uma ferramenta que faltou | Ler a passagem, verificar artefatos e confirmar a disponibilidade, retomando a partir da primeira evidência pendente. [Diretor Universal](../guias/diretor-universal.md) | Algumas referências e permissões continuam dependentes da pessoa. |

## Entender uma preferência que reaparece

“Sem cara de IA” pode indicar que a pessoa percebe roteiro com frases intercambiáveis, cortes que chegam cedo demais, cena sem causa ou efeito, texto que não explica o produto ou imagens com acabamento incoerente. Peça para apontar um exemplo da divergência. Registre a preferência na linguagem da pessoa e transforme em um teste que ela consiga revisar. Uma hipótese sobre gosto entra na prova. A aprovação vem da resposta da pessoa sobre aquela prova.

Quando uma pessoa retorna ao mesmo defeito, mantenha o critério ativo nas próximas revisões. Evite pedir novamente algo disponível na passagem. Se as instruções entrarem em conflito, cite os dois efeitos no resultado e peça a decisão que realmente muda a entrega. [Entrevista de gosto](../../skills/entrevista-de-gosto/SKILL.md) · [Catálogo de aprendizados](../../knowledge/catalogo.json)
