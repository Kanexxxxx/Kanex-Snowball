---
name: pr-do-comeco-ao-merge
description: Levar uma mudança de código do branch até o merge sem perder trabalho — sincronizar com o principal, resolver conflito de merge ou rebase, abrir pull request (rascunho ou pronto) com descrição útil, atualizar, corrigir CI que falhou, responder feedback, fazer o merge, escrever changelog e notas de versão, configurar comandos de execução e investigar quando a sessão do agente se comporta estranho. Use em qualquer etapa de um PR.
---

# PR do começo ao merge

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que um conjunto de skills de sessão de agente de
código de origem não confirmada fazia (veja `recursos/acervo-referencias.json`).

## Regras que valem em todas as etapas

- **Nunca perca trabalho.** Antes de qualquer operação que reescreve histórico ou descarta mudanças
  (`reset --hard`, `checkout -- .`, `clean -fd`, `push --force`, `rebase`), rode `git status`, mostre o que seria
  perdido e confirme. Na dúvida, crie um branch de segurança: `git branch backup/$(date +%s)`.
- Prefira `git push --force-with-lease` a `--force`, e só no seu próprio branch.
- Não faça push para `main` sem pedido explícito. Merge, tag e release são decisão de quem mantém o projeto.
- Permissões: use o acesso que a pessoa deu ao repositório; se faltar permissão, diga qual e peça — não contorne.

## 1. Sincronizar

- Atualizar com o principal: `git fetch origin && git merge origin/main` (seguro, mantém histórico) ou
  `git rebase origin/main` (histórico linear, reescreve seus commits — só em branch só seu).
- Publicar um branch novo: `git push -u origin <branch>`.

## 2. Conflitos

1. `git status` lista os arquivos em conflito.
2. Em cada um, leia os dois lados (`<<<<<<<`, `=======`, `>>>>>>>`) e entenda **a intenção** de cada mudança antes
   de escolher; muitas vezes a resposta é juntar as duas.
3. Rode os testes depois de resolver; conflito resolvido que compila ainda pode estar errado.
4. `git add` nos arquivos e `git merge --continue` ou `git rebase --continue`. Para desistir: `--abort`.
5. Arquivos gerados (lockfiles, builds): regenere em vez de editar à mão.

## 3. Abrir o PR

- **Rascunho** quando ainda falta coisa ou você quer opinião cedo; **pronto** quando os testes passam.
- Se o repositório tem modelo de PR, preencha as seções dele.
- Descrição útil: o que muda e por quê (uma ou duas frases), como testar (passos), riscos, prints se for visual,
  issue relacionada. Título curto no imperativo.
- PR pequeno é revisado; PR de 2.000 linhas é aprovado sem ler. Divida quando der.

## 4. CI falhou

1. Abra o log do job que falhou e ache **a primeira** mensagem de erro, não a última.
2. Reproduza localmente com o mesmo comando do CI.
3. Corrija a causa. **Nunca** desative, pule ou apague teste para ficar verde; não aumente timeout sem entender.
4. Falha intermitente (passa ao rodar de novo): registre como instável e investigue; não ignore.

## 5. Feedback de revisão

- Leia todos os comentários antes de mudar algo. Agrupe por tema.
- Concorde quando estiver certo, explique com evidência quando não estiver (veja a skill `receiving-code-review`).
- Responda cada comentário dizendo o que foi feito ("corrigido em abc123") ou por que não.

## 6. Merge e depois

- Confira: aprovações exigidas, CI verde, branch atualizado. Escolha a estratégia do projeto (squash, merge, rebase).
- Apague o branch remoto depois do merge, se o projeto fizer assim.
- **Changelog / notas de versão**: agrupe por "Novidades", "Correções", "Mudanças que quebram"; escreva para quem usa,
  não para quem programou ("Agora dá para exportar em PDF", não "refactor do ExportService").

## 7. Comandos de execução

Deixe registrado no README ou num arquivo de tarefas como instalar, rodar, testar e fazer build
(`npm run dev`, `make test`). Se o ambiente do agente aceita comandos de execução configuráveis, gere-os a partir
do que o projeto já usa (package.json, Makefile, pyproject), não invente.

## 8. Sessão estranha

Se o agente "esquece", repete trabalho ou age diferente do esperado: confira o branch e o diretório atuais, leia o
último erro completo, veja se o contexto foi resumido (decisões podem ter se perdido — releia `PASSAGEM.md`), e
registre o que aconteceu antes de tentar de novo.
