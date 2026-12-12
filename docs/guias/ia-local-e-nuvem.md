# Guia de IA Local, Hardware Limitado e Execução em Nuvem — Kanex Snowball

## Passo 1 — Diagnóstico real antes de baixar modelos
Execute:
```bash
python ferramentas/ambiente.py --orcamento 0 --meta-gpu 60 --uso-simultaneo
```
O script detecta SO, RAM total e disponível, GPU/VRAM, backends (`CUDA`, `ROCm`, `DirectML`, `Metal`) e **se o ambiente atual é local ou remoto/virtualizado** (para nunca confundir hardware de um servidor na nuvem com o PC pessoal do usuário).

## Passo 2 — Escolha a rota conforme seu cenário

| Cenário | Estratégia recomendada |
|---|---|
| **Orçamento R$ 0 + PC fraco (sem GPU dedicada)** | Ferramentas determinísticas sem IA, gravação própria de voz, modelos leves em CPU (`<= 4B Q4`, `Kokoro-82M`, `Tesseract`), edição enxuta e serviços gratuitos respeitando cotas. |
| **Orçamento R$ 0 + GPU intermediária (6–8 GB VRAM)** | Fila sequencial (1 tarefa pesada por vez), quantização `Q4_K_M`/`FP8`, `faster-whisper`, Blender EEVEE Next, pausa/retomada. |
| **PC potente local (12+ GB VRAM, 24+ GB RAM)** | Produção local completa (LLM 7B+, geração de imagem/vídeo em lotes com prova curta prévia, Blender 4K). |
| **Uso simultâneo (jogando ou trabalhando no mesmo PC)** | Prioridade baixa de processo (`BelowNormal`/`nice`), 1 job por vez e pausa durante atividades interativas. *Nota: a meta percentual de GPU orienta o planejamento, mas não é um limitador rígido de hardware.* |
| **Computação em nuvem (Colab, RunPod, VPS GPU)** | Definir teto rígido de gasto antes de subir a instância, salvar artefatos fora da máquina efêmera e **encerrar a instância imediatamente** após o lote. |

Consulte [`models/catalogo.json`](../../models/catalogo.json) para verificar licenças de código vs pesos antes de baixar qualquer modelo.
