# Imagem, som e entrega

Registre o arquivo e a versão do roteiro. `ffprobe -v error -show_streams -show_format piloto.mp4` informa duração, resolução, codecs e taxa de quadros. `ffmpeg -v error -xerror -i piloto.mp4 -f null -` decodifica o arquivo inteiro. Um erro deve interromper a entrega.

Use `ffmpeg -hide_banner -i piloto.mp4 -vn -af ebur128=peak=true -f null -` e leia o resumo final. Para este piloto, use −14 LUFS integrados como referência de mix e procure pico verdadeiro abaixo de −1 dBTP. Ouça se a voz continua inteligível sob os efeitos. Ajuste o mix e meça de novo.

Confira quatro quadros a 390 px de largura e assista às transições. Verifique se a última palavra termina antes do corte. Os scripts deste kit medem o sinal. A IA neste fluxo não ouve o áudio. Registre quem ouviu e quais pronúncias, ruídos e sincronismos foram conferidos.
