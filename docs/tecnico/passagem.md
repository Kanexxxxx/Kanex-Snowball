# Passagem do Kanex Snowball

## 13 de dezembro de 2026: portal novo, guias expandidos e skills do acervo (branch `claude/pensive-cannon-k1qr59`, sem PR)

- **Onde ver:** prévia privada do portal no Claude (artefato "Kanex Snowball — prévia do portal"). O GitHub Pages só muda quando o fundador juntar na `main` e rodar `pages-portal.yml`.
- **Portal.**
  - Noite como padrão; topo com estrelas e links em que a bola rola no hover.
  - Céu vivo nas aberturas (`initCeu`), rodapé novo com o morro e "Subir o morro".
  - Páginas longas viram abas (`initAbasSecoes`, rótulo em `data-aba` ou no `h2`); listas grandes paginam com "Ver mais" (`initMaisRolar`).
  - O catálogo mostra um setor por vez, como abas.
  - Cards de skill com tom e sinal por área (`AREAS` em `site/app.js`); especialistas em crachá (`ARQUETIPOS`).
- **Português com original em inglês.**
  - `recursos/traducoes-pt.json` guarda as descrições traduzidas (42 skills).
  - `ferramentas/aplicar_traducoes.py` grava a tradução em `uso` no índice e o original em `uso_en`. Rode antes dos geradores. A CI confere com `--checar`.
  - O portal mostra o botão "Ver original em inglês".
  - **Não rode `ferramentas/conciliar_inventario.py`**: ele está desatualizado e reescreveria o índice inteiro a partir dos cabeçalhos em inglês.
- **Guias expandidos:** jogos, sites, negócios, primeira conversa, economia de tokens, contexto e rotina, IA local e nuvem, glossário, créditos, mantenedor e identidade. `docs/README.md` virou um índice por momento.
- **Acervo `grok`.** Entraram seis skills com licença aberta, baixadas de novo da origem pública e fixadas em `skills/ORIGENS.md`: canvas-design, theme-factory, skill-creator, slack-gif-creator, slidev e text-to-speech.
  - Ficaram de fora:
    - as "All rights reserved" (docx, pdf, pptx, xlsx e as de navegador);
    - as de marca alheia (brand-guidelines, internal-comms);
    - as que não têm licença;
    - os 71 agentes de `biblioteca/agentes`, voltados a programadores e fora do formato dos especialistas do kit.
- **Segurança.** Links quebrados da política de segurança e do código de conduta corrigidos. O scanner (`security/scanner.py`) acusa os `LICENSE.txt` das skills de terceiros por regra, e os e-mails dos autores dentro das licenças OFL das fontes. Os dois são esperados.
- **Testes:** 87 em Python (5 pulados) e `go test`, todos passando.
- **Falta, por decisão do fundador:**
  - juntar na `main` e rodar `pages-portal.yml`;
  - nova release, se quiser.
- **Falta de trabalho:**
  - a maturidade aparece como N0 em todas as skills na busca da CLI, porque o índice não tem `nivel_maturidade`; decidir a regra e preencher;
  - as 44 skills próprias mais curtas ainda podem ser aprofundadas;
  - revisar o que sobrou do Xinka (`ferramentas/xinka/`, `exemplos/xinka/`), com o fundador, porque `compor_paineis.py` é usado pela skill `curadoria-de-quadrinhos`.

## 12 de dezembro de 2026: reorganização pela essência (branch `claude/pensive-cannon-k1qr59`, sem PR)

- **Essência.** `AGENTS.md` novo e universal, com a regra zero (a primeira resposta é uma pergunta sobre a ideia), quatro leis, árvore de decisão, entrevista, seis etapas e contra a desistência. `CLAUDE.md` só importa o `AGENTS.md`.
- **Raiz limpa e `docs/` por assunto:** comecar, essencia, guias, comunidade, legal, tecnico e historico.
- **Sem dinheiro.** Doações, Sponsors e "apoie" foram removidos. A contribuição é só de conhecimento: `CONTRIBUTING.md` e o formulário `conhecimento.yml`, com crédito por nome, codinome ou anônimo.
- **Instalação.** Comando universal de uma linha (`site/l.txt` e `site/w.txt`) e pacote Android/Termux na release. O CI `instalacao-universal.yml` passou em bash, sh, PowerShell 5.1 e pwsh.
- **Catálogo.** 815 itens em 24 setores (`catalogo/`), gerados por `ferramentas/gerar_vitrine.py` para `site/data/vitrine.json` e `recursos/catalogo-externo.json`. A busca das três CLIs também lê o catálogo externo.
- **Skills novas** de integração: WhatsApp, Meta, AWS, Mercado Pago e Google. Para registrar skills, use `ferramentas/registrar_skill.py`.
- **Créditos de terceiros** gerados por `ferramentas/gerar_creditos_terceiros.py` (com `--checar`).
- **Portal.** `site/catalogo.html`, `site/sobre.html`, menu de acessibilidade (Aa, contraste), VLibras e fontes Atkinson Hyperlegible (texto) e Unbounded (títulos, servida pelo próprio site, escolhida pelo fundador).
- **Painel de tokens local** em `ferramentas/painel-tokens/`.
- **CLI.** `--help` nos subcomandos não executa mais o comando.
- **Teste do Gemini (CRM pessoal).** Ele abriu com um diagnóstico porque o `ATIVAR.md` antigo da `main` mandava fazer isso. O `AGENTS.md` foi reforçado (no máximo 5 linhas e uma pergunta, sem jargão nem tecnologia antes do público), e `ATIVAR.md` e `AGENTE.md` viraram versões de bolso. A correção só vale para quem usa a `main` depois do merge.
- **Especialistas e skills.** Os 36 especialistas de `recursos/agentes/` seguem o formato completo: roteiro, se/então, entrega e não faça. As 13 skills mais usadas pelos pacotes também foram reescritas.
- **Logo.** Há cinco propostas em `assets/brand/propostas-logo/`, com `prancha.png`. A `rastro.svg` continua oficial até a escolha.
- **Testes.** 87 em Python (5 pulados), mais `go test`, todos passando.
- **Falta, por decisão do fundador:**
  - abrir e mesclar o PR;
  - rodar `pages-portal.yml` (sem isso, o comando universal e as páginas novas não estão no ar);
  - gerar uma nova release com o binário Android;
  - preencher o computador em `site/sobre.html`;
  - logo escolhida (proposta 1, Rolando), já oficial em `assets/brand/rastro.svg`; falta só refazer o banner social e o GIF com a bola nova, se o fundador quiser.
- **Falta de trabalho:**
  - expandir as 44 skills curtas restantes, citadas por até dois pacotes (para ordenar, conte quantos `pacotes/*.txt` citam cada uma), e os demais documentos curtos (lista: `for f in $(git ls-files '*.md'); do [ $(wc -l < $f) -le 10 ] && echo $f; done`);
  - importar o material com licença do acervo `Kanexxxxx/grok`, onde 1.674 skills não têm LICENSE e por isso só podem ser citadas como referência.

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
