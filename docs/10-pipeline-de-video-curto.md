# Do briefing ao MP4

1. Preencha perfil, referência e orçamento. Conte a história em uma frase.
2. Faça o roteiro por cena. Anote o segundo em que o público recebe o que o título promete. Compare duas melhorias e peça aprovação.
3. Grave a voz ou importe uma faixa autorizada. Copie `templates/plano.json` para `fila/piloto/`, coloque as duas imagens e a narração ao lado e ajuste os nomes e tempos. A soma das cenas precisa acomodar a fala inteira.
4. Na raiz do canal, execute `python ferramentas/midia.py montar fila/piloto/plano.json prontos/piloto-v1.mp4`. Para clipes animados, consulte `python ferramentas/fruta_master.py --help`.
5. Rode `python ferramentas/midia.py previa prontos/piloto-v1.mp4 fila/quadros-v1` e `python ferramentas/midia.py verificar prontos/piloto-v1.mp4`. Revise o primeiro e o último corte, sincronia, grafia e entendimento no celular.
6. Entregue texto e créditos com o MP4. Para mudar algo, gere v2 e registre o motivo.

Para um canal de gameplay horizontal, use `python ferramentas/fruta_master.py fila/clipes --saida prontos --resolucao 1920x1080 --sem-aparar`. Para um Short, use `--resolucao 1080x1920`. O montador de clipes requer NumPy e Pillow no ambiente do projeto. Use `--simular` para conferir cortes e comando antes da exportação.
