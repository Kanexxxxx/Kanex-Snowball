---
name: nota-rapida
description: Registra de forma enxuta uma decisão, fato importante, ideia ou lembrete na memória do projeto, no arquivo certo e sem inflar o contexto. Use quando a pessoa pedir para anotar, registrar, lembrar ou guardar algo, ou quando surgir uma decisão que precise valer nas próximas conversas. Não use para perguntas pontuais.
---

# Nota rápida

Criada pelo fundador do Kanex Snowball para o próprio uso e aberta para todos. Serve para a IA não esquecer
o que já foi decidido e não perguntar a mesma coisa duas vezes.

## Destino

| Conteúdo | Arquivo |
|---|---|
| Decisão sobre o projeto (nome, público, estilo, ferramenta escolhida) | `.agente-local/decisoes.md` |
| Gosto, rejeição, tom, referência da pessoa | `.agente-local/perfil.md` |
| Gasto ou assinatura | `.agente-local/custos.md` |
| Onde parou e qual é o próximo passo | `PASSAGEM.md` (seção do próximo passo) |
| Ideia ou lembrete solto | `.agente-local/ideias.md` (criar se não existir) |

Se não estiver claro a qual arquivo pertence, pergunte em uma linha. Sem pasta de projeto (no celular),
devolva a nota pronta para a pessoa guardar onde quiser.

## Formato

`- AAAA-MM-DD — <o quê> (<por quê, se não for óbvio>)`

- De 1 a 3 linhas. Fato, não narrativa; nada de transcrever a conversa.
- Valores, nomes e datas exatos. "Amanhã" e "semana que vem" viram datas absolutas.
- Nunca registre senha, token, número completo de cartão ou conta, CPF ou dado de cliente.

## Gravar sem gastar contexto

- Acrescente ao fim sem ler o arquivo inteiro (`>>` no Bash, `Add-Content` no PowerShell).
- Antes, procure duplicata buscando a palavra-chave (grep), não abrindo o arquivo todo.
- Nota que substitui outra: registre a nova e marque a antiga com `(substituída em AAAA-MM-DD)`.
- Arquivo com mais de umas 100 linhas: proponha juntar as entradas antigas; reescreva só com autorização.

Ao final, confirme em uma linha o que foi registrado e onde.
