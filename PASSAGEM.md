# Passagem do Kanex Snowball

## 9 de dezembro de 2026, 21h: v2.1.1 publicada e portal no ar (`main` em `b609218`)

- **PR #16 mesclado** pelo fundador. A `main` tem o portal com a bola de neve, a proposta de marca Rastro, os instaladores sem a API do GitHub, as CLIs que retomam uma conexão parada e o guia de máquina nova.
- **Release `v2.1.1` publicada** e marcada como a mais recente, pelo workflow `release-cli.yml` na `main`. Os testes Go, os quatro builds e os testes nativos sem Node, Python ou Git passaram.
- **Linha de instalação conferida.** O `install.ps1` publicado é idêntico ao `setup/instalar.ps1` da `main`, e o `SHA256SUMS.txt` confere `install.ps1` e `install.sh`. Rodado com a API do GitHub apontada para um endereço morto, o instalador achou a `v2.1.1`, conferiu o SHA-256 e instalou o binário; `snowball version` mostra `2.1.1` e `snowball doctor` responde.
- **Portal republicado.** O Pages passou no teste pós-publicação (HTTP 200). A raiz serve a abertura `bola-de-neve`, e `direcoes.html` mostra a proposta Rastro.
- **Testes locais.** `python -m unittest discover -s tests` passa os 79, e `python -I setup/empacotar_cli_python.py --conferir` confere o pacote.
- **Decisão do fundador ainda aberta:** escolher entre Dobra (em uso) e Rastro e, se aprovar, enviar `assets/brand/banner-rastro.jpg` em Settings → Social preview.
- **Próximo passo.** No PC novo, rodar a linha de instalação do README como usuário comum (Windows e Linux ou WSL) e conferir `snowball doctor`. Depois, escolher a próxima frente com o fundador.
- **Para continuar noutra máquina:** [docs/RETOMAR-EM-PC-NOVO.md](docs/RETOMAR-EM-PC-NOVO.md).

Seções anteriores: [docs/HISTORICO-PASSAGEM.md](docs/HISTORICO-PASSAGEM.md)
