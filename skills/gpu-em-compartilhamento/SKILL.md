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

## Não faça

- rodar no máximo sem avisar;
- deixar processo rodando depois de terminar;
- mexer em driver sem autorização.
