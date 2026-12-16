---
name: gpu-em-compartilhamento
description: Planejar execução local sem bloquear o computador.
---

# Rodar tarefas pesadas sem travar o computador

Quem usa o próprio computador para IA ou render também precisa usá-lo para outras coisas. Esta skill mede e
escolhe **um perfil de uso** que não trava a máquina.

## Quando usar

- Antes de rodar IA local, render ou conversão grande.

## Passos

1. Meça CPU, RAM e GPU com um teste curto (um minuto).
2. **Perfil compartilhado:** comece com uma tarefa por vez e resolução baixa. A pessoa continua usando o computador.
3. **Perfil dedicado:** aumente o lote em degraus e observe a folga antes de subir mais.
4. Anote a taxa de falha em cada perfil.

## Se… então

| Se… | Então |
|---|---|
| a memória da GPU passa de 90% | reduza o lote ou a resolução |
| o computador esquenta muito | pause e rode à noite em perfil dedicado |
| a máquina não aguenta nem o teste | veja a skill `nuvem-com-teto` |

## Entrega

Medição comparável por perfil, com a taxa de falha.

## Exemplo

Notebook com placa de 6 GB, gerando imagens com um modelo local enquanto a pessoa estuda no mesmo computador.

| Perfil | Lote | Resolução | VRAM | Tempo/imagem | Falhas em 20 | Dá para usar o PC? |
|---|---|---|---|---|---|---|
| compartilhado | 1 | 512 px | 4,1 GB (68%) | 14 s | 0 | sim, navegador e PDF sem travar |
| dedicado | 2 | 768 px | 5,6 GB (93%) | 19 s | 3 (falta de memória) | não |
| dedicado | 1 | 768 px | 4,9 GB (82%) | 11 s | 0 | só à noite |

A decisão foi usar o perfil compartilhado de dia e o terceiro à noite. O lote 2 foi descartado: passa de 90%
e falha.

## Como conferir

- [ ] A mesma tarefa e o mesmo número de itens foram medidos em cada perfil.
- [ ] Ficou anotado o pico de VRAM, não só a média.
- [ ] Nenhum processo seguiu rodando depois do teste (no gerenciador de tarefas ou com `nvidia-smi`).
- [ ] A pessoa sabe qual perfil usar e quando.

## Não faça

- rodar no máximo sem avisar;
- deixar processo rodando depois de terminar;
- mexer em driver sem autorização.
