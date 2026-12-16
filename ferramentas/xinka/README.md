# Bancada avançada de quadrinhos

Trabalhe em uma **cópia do episódio**, com imagens e vozes próprias, em uma pasta privativa de cada render. Os scripts históricos atualizam arquivos intermediários e alguns substituem a saída de mesmo nome. O caminho simples para o primeiro projeto é `ferramentas/midia.py`.

Para a bancada, crie um ambiente virtual e instale Pillow, numpy e opencv-python nele. FFmpeg e ffprobe ficam no PATH. Os renderizadores históricos pedem fontes do Windows; fora dele, `_fontes.py` procura o mesmo arquivo nas pastas de fontes do sistema e, se não achar, usa uma fonte livre do próprio repositório (avisando no terminal). Os de alta resolução exigem espaço livre para quadros de trabalho.

| Etapa | Arquivos e uso |
|---|---|
| Preparar imagens | `empilhar_paginas.py <episodio> <pagina1> <pagina2>` gera material/tirinha.png. `detectar_baloes.py <episodio>` mede regiões. `compor_paineis.py detectar <imagem>` identifica quadros. |
| Planejar | `planos.py` fornece funções de composição para um roteiro Python. `limpar_letreiros.py` aplica máscaras especificadas pelo criador em arte autorizada. |
| Conferir voz | `stt_de_alinhamento.py` agrupa tempos de caracteres em palavras. `medir_expressividade.py`, `analisar_tomada.py` e `sinais_emocao.py` indicam trechos para audição. `acelerar_tomada.py` cria variante quando a direção editorial permite. |
| Escolher montagem | `montar.py` usa um painel com falas. `montar_tirinha.py` e `montar_tira_autentica.py` trabalham com tiras. `montar_memes.py` e a família `montar_meme_v2/v2b/v3.py` preservam variações de layout e contornos. Use a versão que corresponde ao esquema do roteiro. |
| Prévia | `previa.py`, `previa_tirinha.py`, `previa_sem_audio.py`, `previa_sem_audio_v3.py` e `ver_quadros.py` usam o layout do respectivo montador. Consulte a primeira linha de cada script para os parâmetros. |

Os montadores especializados leem roteiro.json, materiais e tempos de fala do episódio. Antes de importar um, leia as chaves de ROT usadas na versão escolhida. Arquivos da produção original, tipografias e acervo de terceiros ficam com os respectivos titulares.
