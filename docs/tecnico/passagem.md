# Passagem do Kanex Snowball

## 9 de dezembro de 2026, 22h: marca Rastro (PR #18 mesclado, `main` em `9c6ae38`)

- **Pausa.** O fundador mesclou o PR #18 e pediu para salvar o projeto e parar aqui. A pasta está sincronizada com o Drive.

- **Marca escolhida.** O fundador autorizou a escolha, e a Rastro substituiu a Dobra. Ela aparece no logo do README (transparente no tema escuro, com fundo escuro no claro), no ícone das páginas do portal, no cabeçalho (`site/styles.css`) e em `site/direcoes.html`, que agora chama a Dobra de marca anterior. Os arquivos da Dobra continuam em `assets/brand/`.
- **Prévia social no ar.** `assets/brand/banner-rastro.jpg` foi enviado em Settings → Social preview. A API do GitHub confirma `usesCustomOpenGraphImage: true`.
- **Licença.** `docs/legal/licenciamento-multiplo.md` ganhou a linha da Rastro e do banner.
- **Teste.** `tests/test_cli_universal.py` confere o ícone de cada página, o cabeçalho e o logo do README. A suíte passa os 79, e o scanner não bloqueia nenhuma pasta.
- **Falta.** Rodar o workflow `pages-portal.yml`, só com autorização do fundador. Até lá, o portal publicado continua com o ícone da Dobra.
- **Próximo passo.** No PC novo, rodar a linha de instalação do README (Windows e Linux ou WSL) e conferir `snowball doctor`. Para continuar noutra máquina, siga [docs/tecnico/desenvolver-em-pc-novo.md](desenvolver-em-pc-novo.md).

## 9 de dezembro de 2026, 21h: v2.1.1 publicada e portal no ar

- PRs #16 e #17 mesclados. A release `v2.1.1` foi publicada, e a linha de instalação foi conferida com a API do GitHub fora do ar. O Pages foi republicado e passou no teste pós-publicação.
- O teste da release nativa montava o zip com a hora atual e falhava de vez em quando. Agora usa data fixa (`8513cea`).

Seções anteriores: [docs/historico/passagens-anteriores.md](../historico/passagens-anteriores.md)
