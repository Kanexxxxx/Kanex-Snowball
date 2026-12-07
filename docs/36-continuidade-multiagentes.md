# Continuidade entre agentes

Antes de alterar arquivos, confira a branch, o SHA base e os PRs relacionados. Use um checkout separado quando outro agente estiver editando os mesmos arquivos. Os agentes podem compartilhar um registro de tarefas quando as ferramentas tiverem acesso à mesma pasta.

```text
python ferramentas/continuidade.py --registro registro-local.json reservar portal --agente Codex --workspace revisao-local --base SHA_COMPLETO --branch revisao/portal --objetivo "Testar busca e instalação" --arquivo site/app.js
python ferramentas/continuidade.py --registro registro-local.json atualizar portal --agente Codex --estado em-revisao --proxima "Conferir busca no celular" --teste "Chrome a 390 px"
python ferramentas/continuidade.py --registro registro-local.json listar
```

Use uma pasta privada comum ao grupo para o registro. A reserva expira em quatro horas por padrão e impede outra reserva durante esse período. Registre próximo passo, evidências e bloqueios antes de liberar. Se o processo cair e deixar um arquivo de trava, confirme que a execução terminou antes de remover a trava. Em plataformas sem pasta comum, passe um resumo sanitizado, a revisão Git e os testes pelo chat ou pelo PR.

O registro fornece coordenação. A decisão oficial deve estar vinculada ao PR e à revisão verificada no GitHub. [Curadoria comunitária](34-curadoria-comunitaria.md)
