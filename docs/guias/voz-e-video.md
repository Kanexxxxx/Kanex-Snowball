# Escolher voz e imagem para o piloto

Escolha o resultado sonoro ou visual no idioma do público, depois a ferramenta. A mesma síntese pode ler bem uma frase neutra e errar uma gíria, nome ou pausa. Use o trecho difícil para comparar.

## Voz

| Percurso | Quando considerar | O que testar primeiro |
|---|---|---|
| Gravação própria no celular ou microfone | Identidade vocal e orçamento pequeno | Ruído, distância e leitura natural sem cortar o fim da frase |
| Modelo local de síntese | Privacidade, idioma compatível e repetição frequente | Pronúncia PT-BR, latência, requisitos e licença do checkpoint e da voz |
| API de voz | Voz aprovada e orçamento disponível | Custo real de uma amostra, idioma, retenção e termos da saída |
| Voz-guia do sistema | Planejar a duração do corte | Tempo e pausas. Identifique a gravação como guia |

Consulte o catálogo por `voz local`. Kokoro, Qwen3-TTS e Chatterbox são candidatos com variantes diferentes. Identifique o idioma e testa o checkpoint exato. Para transcrição independente, procure Whisper ou o formato aceito pelo editor. Prefira tempos obtidos do áudio do master. [Modelos e fontes](../../recursos/FERRAMENTAS.md) · [Orçamento e créditos](../historico/15-custos-e-creditos.md)

## Imagem e movimento

| O piloto exige… | Experimento antes de decidir |
|---|---|
| Atuação e props 3D | Confira executável, renderize uma reação com Blender e avalie colisão, silhueta e tempo por quadro |
| Cortes sobre voz em imagem própria | Teste um trecho em FFmpeg ou no editor escolhido. Compare cortes, legendas e faixa de som |
| Imagens geradas ou animação por IA | Compare modelos compatíveis no PC ou na nuvem, fixe personagem e faça teste do corte mais difícil antes do lote |
| Captura de tela ou bancada | Grave um movimento real, confira enquadramento e legibilidade. Trate autorização de material e dados visíveis |
| Um arquivo editável | Combine formato do projeto, fontes e mídia de entrada. Confirme abertura numa cópia separada |

Mantenha cada recurso responsável por uma etapa. Rodar um comando local não torna automaticamente todos os serviços locais. Confira qual executável usa a GPU, se dados saem da máquina e qual custo continua depois do piloto. Em ambiente remoto, combine teto, tempo de teste e encerramento dos recursos. [Ambiente e dispositivo](../guias/ia-editor-e-dispositivo.md) · [Licenças por componente](../legal/licencas.md)
