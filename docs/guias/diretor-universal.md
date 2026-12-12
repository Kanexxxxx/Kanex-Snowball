# Diretor Universal

O núcleo guarda decisões e evidências locais por etapa. A IA propõe, pesquisa e executa conforme o ambiente e as autorizações. O diário verifica dependências e detecta alterações nas evidências. Ele não invoca modelos automaticamente e não confirma por si só a autoria de uma aprovação declarada.

## Primeira tarefa

1. Registre em `.agente-local/` o que o criador pediu, o primeiro resultado observável e as restrições. Distingua requisito declarado de hipótese. Confirme a hipótese que mudaria o teste.
2. Compare alternativas de viabilidade. Informe hardware observado, caminho manual e custo da rota automática. Explique como o teste pode falhar sem comprometer todo o trabalho.
3. Registre planejamento, preparação e prova. Escolha recursos pela função, licença, ambiente e teste. Faça uma amostra antes de um lote maior.
4. Produza, verifique pelo caminho normal e peça revisão pertinente. Mantenha a aprovação do criador separada da aprovação técnica e especializada.
5. Entregue arquivos editáveis quando possível. Grave uma aprendizagem privada somente se a pessoa quiser. [Governança](../comunidade/governanca.md)

## Comandos na pasta do projeto

```text
python -m core.diretor estado
python -m core.diretor registrar descoberta concluido --nota "Escopo confirmado" --evidencia .agente-local/perfil-do-projeto.md
python -m core.diretor identificar prontos/piloto.mp4
```

Os estados são persistidos em `.agente-local/fluxo.jsonl`. Uma evidência que mudou coloca a respectiva etapa e suas dependentes em revalidação. Registre um novo evento após corrigir o artefato. É possível registrar `bloqueado` ou `em-correcao` com a causa. Para aprovação humana, use `--responsavel humano` somente depois de registrar a decisão da pessoa sobre aquela versão. Esse campo registra a origem declarada da decisão.

Para vídeo, `piloto_gate.py` confere o contrato técnico do piloto. Para site, API e jogo, escolha testes próprios do fluxo. Um arquivo de roteiro, um pedido concluído ou uma partida têm critérios distintos. [Arquitetura](../tecnico/arquitetura-da-biblioteca.md) · [Modelos de projeto](../../modelos/README.md)

## Planejar com orçamento e recursos locais

Na raiz da biblioteca, use o diagnóstico detalhado quando memória, disco e uso simultâneo mudarem a decisão.

```text
python -m core.orquestrador planejar "conferir agenda CSV offline" --ambiente codex --diagnosticar --orcamento-brl 0 --uso-simultaneo
```

O plano registra a origem da seleção e aponta quando a tarefa precisa de pesquisa. A IA pode informar `--pacote` e `--justificativa` após interpretar a intenção. O diagnóstico mede o que o sistema expõe e sugere uma estratégia. Para iniciar um script do projeto em prioridade reduzida, use `ferramentas/rodar_local.py --perfil compartilhado`. A prioridade de CPU foi conferida no Windows com `GetPriorityClass`. As metas de GPU orientam o planejamento.

Na fila de vídeo, cada item é validado antes da promoção e sai com seu estado em `progresso.jsonl`. Repetir o lote revalida a saída anterior. Se uma saída existente estiver inválida, mova-a para outra pasta ou crie uma nova pasta de saída antes de repetir.
