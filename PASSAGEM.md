# Passagem do Kanex Snowball

## 9 de dezembro de 2026, noite: release publicada e retomada em máquina nova (branch `claude/portal-rastro`, PR #16 aberto)

- **Release `v2.1.0` publicada** com autorização do fundador. O Pages serve `9099508`.
- **Falha achada no instalador publicado.** O `install.ps1` e o `install.sh` da `v2.1.0` dependem da API do GitHub para achar a release e conferir o script. Quando a API limita (403 ou 429), a instalação falha.
- **Correção no PR #16** (commit `caea738`). Os instaladores acham a release pelo redirecionamento de `releases/latest` e a revisão pelo Git. Com a API fora, baixam pelo raw com limite de tamanho e continuam exigindo o SHA-256 informado. A linha de instalação só recebe a correção quando sair uma release nova.
- **CLIs mais resistentes.** Go, Python e Node desistem de uma conexão parada em 25 s (`SNOWBALL_HTTP_IDLE_MS`) e tentam o codeload mais uma vez.
- **Teste pós-publicação do Pages** agora pede a raiz com barra (`e43783b`).
- **Testes.** `python -m unittest discover -s tests` passa os 79, e `python -I setup/empacotar_cli_python.py --conferir` confere o pacote. Na CI do PR, o `go test` (com o teste novo do codeload parado) passou no Ubuntu e no Windows.
- **Máquina nova.** O guia [docs/RETOMAR-EM-PC-NOVO.md](docs/RETOMAR-EM-PC-NOVO.md) traz ferramentas, clone, testes, mapa dos arquivos, regras e a primeira mensagem para a IA. O `CHANGELOG.md` ganhou as entradas da `v2.1.0` e do PR #16.
- **Decisões do fundador:**
  1. Merge do PR #16. A proteção exige revisão do dono do código; só o fundador pode ignorar a regra, na própria caixa de merge do PR.
  2. Release `v2.1.1`, para o instalador corrigido chegar à linha de instalação. O código já diz `2.1.1` (Go, Node, Python e o padrão do workflow). Basta o push da tag `v2.1.1` na `main`, ou **Actions → release-cli.yml → Run workflow** na `main`, com `publicar_release` marcado, `tag` igual a `v2.1.1` e `rascunho` desmarcado.
  3. Reexecutar o Pages depois do merge.
  4. Escolher entre Dobra e Rastro e, se aprovar, enviar `assets/brand/banner-rastro.jpg` em Settings → Social preview.
- **Próximo passo.** Depois do merge e da `v2.1.1`, testar as duas linhas de instalação num PC limpo (o PC novo serve) e conferir o portal publicado.
- **Backup.** Todo o trabalho está no GitHub, na branch e no PR #16. A pasta local guardava só caches e configuração do editor.

Seções anteriores: [docs/HISTORICO-PASSAGEM.md](docs/HISTORICO-PASSAGEM.md)
