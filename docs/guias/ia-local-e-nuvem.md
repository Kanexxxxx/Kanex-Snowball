# IA no seu computador ou na nuvem: escolher pelo que você tem

Algumas partes de um projeto (transcrever áudio, gerar voz, imagem, vídeo ou rodar um modelo de texto) podem
acontecer **no seu computador**, de graça e sem mandar nada para a internet, ou **num serviço na nuvem**, mais
rápido e às vezes pago. Este guia ajuda a escolher sem gastar à toa e sem travar o computador.

As palavras técnicas daqui (GPU, VRAM, quantização, pesos) estão explicadas no [glossário](../comecar/glossario.md).

---

## 1. Primeiro, saber o que o seu computador aguenta

Antes de baixar qualquer modelo, rode o diagnóstico:

```bash
python ferramentas/ambiente.py --orcamento 0 --meta-gpu 60 --uso-simultaneo
```

| Opção | O que significa |
|---|---|
| `--orcamento 0` | quanto você pode gastar por mês, em reais. Zero é uma resposta válida. |
| `--meta-gpu 60` | quanto da placa de vídeo você quer ocupar, em porcentagem. É uma meta para planejar, não um limite que o computador obedece. |
| `--uso-simultaneo` | avisa que você vai continuar usando o computador (jogando, trabalhando) enquanto a IA roda. |

O script mostra o sistema, a memória total e livre, a placa de vídeo e quanto ela tem de memória, e quais
aceleradores existem (CUDA na NVIDIA, ROCm na AMD, DirectML no Windows, Metal no Mac). Ele também avisa se você
está num **servidor na nuvem** e não no seu PC, para ninguém confundir a máquina de um serviço com a sua.
Nada é enviado para fora e nenhum dado que identifique você é guardado.

**No celular:** não há o que rodar localmente. Use as versões na nuvem e os planos gratuitos, sempre com
autorização antes de cadastrar cartão.

---

## 2. Escolher o caminho

| O seu cenário | O que fazer | O que esperar |
|---|---|---|
| **Sem dinheiro e computador simples (sem placa de vídeo dedicada)** | ferramentas que não precisam de IA, sua própria voz gravada, modelos pequenos que rodam no processador (até cerca de 4 bilhões de parâmetros, comprimidos em Q4), Kokoro-82M para voz, Tesseract para ler texto de imagem, e serviços gratuitos dentro do limite | funciona, mas devagar. Bom para testar a ideia. |
| **Sem dinheiro e placa de 6 a 8 GB** | uma tarefa pesada por vez, modelos comprimidos (Q4_K_M ou FP8), faster-whisper para transcrever, Blender com EEVEE Next, pausar e retomar quando precisar do computador | dá para produzir de verdade, em fila. |
| **Computador forte (12 GB ou mais na placa, 24 GB ou mais de memória)** | produção local completa: modelos de texto de 7 bilhões de parâmetros ou mais, imagem e vídeo em lotes, Blender em 4K | antes de um lote grande, faça uma prova curta. |
| **Vai usar o computador ao mesmo tempo** | rodar com prioridade baixa (BelowNormal no Windows, `nice` no Linux e no Mac), uma tarefa por vez, pausar durante jogos ou chamadas | o computador continua usável. |
| **Nuvem com placa alugada (Colab, RunPod, servidor com GPU)** | definir antes um teto de gasto, salvar os resultados fora da máquina alugada e **desligar a máquina assim que o lote terminar** | rápido, mas máquina esquecida ligada vira conta alta. |

---

## 3. Antes de baixar um modelo

1. **Licença:** confira em [`models/catalogo.json`](../../models/catalogo.json) a licença do **código** e a dos
   **pesos**. Elas podem ser diferentes, e uma delas pode proibir uso comercial.
2. **Tamanho:** o arquivo cabe no disco e o modelo cabe na memória da placa? O diagnóstico do passo 1 ajuda.
3. **Prova curta:** rode com um exemplo pequeno antes de mandar o lote inteiro.
4. **Registro:** anote em `.agente-local/custos.md` o que foi baixado, assinado ou alugado.

O portal tem uma página de [modelos de IA](https://kanexxxxx.github.io/Kanex-Snowball/modelos.html) com um filtro
por perfil de máquina.

---

## 4. Leia também

- [Modelos locais](modelos-locais.md): instalação e uso dos modelos mais comuns.
- [Voz e vídeo](voz-e-video.md): opções de voz, imagem e movimento.
- [Economia de tokens](economia-de-tokens.md): para quem usa IA por assinatura.
