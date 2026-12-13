# Áudio

- `AudioStreamPlayer` (sem posição: música, interface), `AudioStreamPlayer2D/3D` (som que vem de um lugar).
- Formatos: `.ogg` para música (loop marcado no import), `.wav` para efeitos curtos.
- **Barramentos** (aba Áudio na parte de baixo do editor): crie `Musica` e `Efeitos`, aponte cada player para o seu.
  Volume nas configurações vira uma linha:
  ```gdscript
  AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Musica"), linear_to_db(0.6))
  ```
- Som repetido (passos, tiros) soando robótico: varie `pitch_scale` entre 0,9 e 1,1 a cada toque,
  ou use `AudioStreamRandomizer`.
- Música que continua entre fases: um player dentro de um autoload.
- Som que precisa tocar enquanto o nó some (moeda coletada): toque num player do autoload ou reparente o
  player antes do `queue_free()`.
- Licença: efeitos e músicas de terceiros só com licença conferida e crédito registrado.
  Fontes comuns com licença clara: CC0 (domínio público) e CC-BY (exige crédito).
