# Conhecimento da comunidade (validado)

Aqui ficam **só** os conhecimentos, estudos de caso e métodos enviados pela comunidade que passaram por todas as
etapas de revisão. O que ainda está em análise fica fora desta pasta e **nunca** é carregado pelos agentes.

## O caminho até aqui

| Etapa | O que acontece | Ferramenta |
|---|---|---|
| 1. Quarentena | o material é isolado e limpo de dados pessoais e credenciais | `ferramentas/contribuir.py`, `security/scanner.py` |
| 2. Segurança | revisão de riscos de execução, dados e direitos | especialista `auditor-de-seguranca-comunitaria` |
| 3. Utilidade | comparação com o que já existe, com teste reproduzível | `ferramentas/avaliar_contribuicao.py`, especialista `avaliador-de-contribuicoes` |
| 4. Decisão | o fundador (Kanex) aprova, vinculado ao SHA exato do arquivo | `security/quarentena.py` |

## Se… então

| Se… | Então |
|---|---|
| você quer contribuir | veja `CONTRIBUTING.md` e `docs/comunidade/contribuir-com-conhecimento.md` |
| o arquivo mudou depois da aprovação | ele volta para a quarentena |
| você quer ser creditado de outro jeito | o crédito pode ser nome, codinome ou anônimo (`docs/comunidade/creditos.md`) |

Senhas, chaves, documentos pessoais e dados de clientes nunca fazem parte de uma contribuição. Se aparecerem, são removidos antes de qualquer etapa.
