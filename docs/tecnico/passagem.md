# Passagem do Kanex Snowball

## 16 de dezembro de 2026, madrugada seguinte: README com cards

Os cards do README são SVG em `assets/brand/readme/`, gerados por `ferramentas/gerar_cartoes_readme.py` (rode depois
de `gerar_vitrine.py` sempre que a contagem de skills, especialistas, pacotes ou itens mudar; o teste
`test_cartoes_do_readme_em_dia` falha se esquecer). O texto vira desenho com as fontes do próprio repositório; os
emojis ficam como texto e saem na fonte de emoji do aparelho.

## 16 de dezembro de 2026, fim da noite: revisão do portal

Feito: menu em gaveta (≤ 960 px), fichas do catálogo com tom por setor e "no kit", esqueleto de carregamento,
toque, `site/rumo.js` (direção da troca de página), fontes locais em `site/fonts/` com as licenças OFL ao lado,
acessibilidade (axe sem violações) e nomes limpos em `gerar_vitrine.py`. Relatório completo, com referências e
medições: `docs/historico/site-revisao-dezembro-2026.md`.

Como conferir: `python3 -m http.server 8765` dentro de `site/` e abrir no celular (ou 390 px) e no tablet (820 px);
tocar em "Menu", arrastar a gaveta para baixo; navegar Catálogo → Instalação → Voltar no Chromium.

Pendente: testar no Safari e no Firefox de verdade (não havia no ambiente); as 21 branches antigas continuam no
GitHub para o fundador apagar.

## 16 de dezembro de 2026: licença MIT com Commons Clause

- Decisão do fundador: o material original passa a `MIT + Commons Clause` (texto padrão da Commons Clause 1.0
  antes da MIT, em `LICENSE`). Proíbe vender o kit ou cobrar acesso a ele; vender o que se cria com ele continua livre.
- Vale para versões publicadas depois da v2.2.0. A v2.2.0 e anteriores seguem MIT pura (não dá para retirar).
- As 100 skills próprias têm o mesmo `LICENSE` da raiz (as 18 que tinham aviso permissivo curto também, por serem
  do fundador). `recursos/atribuicoes-skills.json` e `recursos/indice.json` marcam `MIT + Commons Clause` nelas e
  nos 40 especialistas próprios. Skills e especialistas de terceiros não mudaram.
- `ferramentas/registrar_skill.py` copia o `LICENSE` da raiz para cada skill nova.
- O projeto não se apresenta mais como "open source" (OSI). Guia em `docs/legal/licencas.md`; a minuta de
  licença própria (`docs/legal/proposta-de-licenca.md`) virou estudo para o futuro.
- Na próxima Release, conferir se a página do GitHub mostra a licença como "Other" (esperado: o GitHub não
  reconhece a Commons Clause como licença padrão).

## 16 de dezembro de 2026, madrugada: duplicidades e arquivos soltos

- Cópia idêntica e atalhos saíram: `ecc-council` (= `council`), `prisma-postgres` e `prisma-database-setup`
  (só redirecionavam). `prisma-orm-setup`, para onde um deles apontava, entrou da mesma revisão (MIT). O kit tem
  868 skills; as referências são 222 (inclui `automation` do Antigravity e `setup` do AWS DevOps Agent, que antes
  só "batiam" por coincidência com pastas da Qdrant).
- Nome da pasta = nome do cabeçalho em todas as skills: 16 da Qdrant ganharam o prefixo `qdrant-`,
  `writing-rules` virou `writing-hookify-rules`, e cinco alternativas tiveram o `name` trocado pelo nome da pasta.
  Teste: `tests/test_familias_e_duplicidades.py`.
- `recursos/familias.json`: 15 famílias de skills com o mesmo propósito, cada uma com a recomendada e o porquê.
  A busca das três CLIs e o portal mostram a família uma vez, pela recomendada, com "Outras versões".
  Ao trazer uma skill parecida com outra que já existe, acrescente-a à família certa.
- Saíram arquivos sem uso: a marca antiga "Dobra", banners genéricos (`guia`, `seguranca`, `licencas`,
  `comunidade`.svg) e o gerador deles, vídeos e imagens do portal que nenhuma página abria (3,3 MB). Um teste
  agora falha se aparecer mídia sem uso em `site/media`. `recursos/VISTORIA.md` foi para `docs/historico/`.
- Cópias que continuam de propósito: `AGENTE.md` e `ATIVAR.md` repetem `AGENTS-CURTO.md` para links antigos
  (teste garante que não divergem), e `site/` tem cópia própria de algumas imagens da marca porque é publicado
  sozinho no Pages.
- `ferramentas/registrar_skill.py --atualizar-sha` agora recalcula também o SHA das skills de `recursos/acervo.json`.
- Portal, segunda camada de movimento (`site/app.js`: `transicao`, `soltarFlocos`, `initBrilho`, `initSulcoDoMenu`;
  CSS no fim de `site/styles.css`): a ficha clicada cresce até virar a gaveta e volta ao fechar; ao trocar de área
  as fichas deslizam; "Ver mais" faz as novas caírem como neve; o sulco do menu desliza entre páginas; o cursor
  deixa um brilho na ficha, que inclina; copiar solta flocos do botão. Tudo desligado com movimento reduzido.
  A cena da abertura ficou mais alta no celular.
- As 20 branches antigas (19 já juntadas na `main` e a da proposta de licença, que já está em
  `docs/legal/proposta-de-licenca.md`) não puderam ser apagadas daqui: o acesso desta sessão não permite apagar
  branches. Apague em GitHub › Branches.

## 16 de dezembro de 2026, noite: conferência do acervo nome por nome

- O acervo `Kanexxxxx/grok` tem 1.763 arquivos SKILL.md e 969 nomes únicos (o resto são cópias repetidas).
  A conferência achou seis skills de licença aberta que não tinham entrado: `sound-effects`, `speech-to-text`,
  `voice-changer`, `voice-isolator` (ElevenLabs, MIT), `json-canvas` (Obsidian, MIT) e `caveman` (Julius
  Brussee, Apache-2.0, com `NOTICE`). Copiadas da revisão fixada; nas quatro da ElevenLabs o instalador
  `curl | sh` virou "baixar, ler, rodar". O kit tem 870 skills.
- Seis etapas internas de pacotes já cobertos (Azure: `deploy`, `prepare`, `scaffold`; Dreamina: três roteiros
  criativos) entraram em `recursos/acervo-referencias.json` (217 registros).
- `ferramentas/conferir_acervo.py <pasta>` refaz a conferência: hoje dá 969 de 969 com destino. A skill do
  cliente é reconhecida pelo campo `pasta_no_acervo`, sem o nome do cliente no repositório.
- Os 71 agentes de `biblioteca/agentes` do acervo estão todos em `recursos/agentes/`.

## 16 de dezembro de 2026, fim do dia: pendências fechadas

- **44 skills próprias aprofundadas.** As mais curtas ganharam um exemplo concreto (cada uma com um caso
  diferente: oficina de moto, brechó, lavanderia, escola de natação…) e uma lista "Como conferir" com critérios
  verificáveis. `contrato-de-api`, `teste-de-mecanica`, `registro-de-aprendizado` e `briefing-de-site` também
  ganharam "Se… então" e "Não faça". SHAs recalculados com `registrar_skill.py --atualizar-sha`.
- **Xinka.** Os montadores abriam fontes direto de `C:\Windows\Fonts` e quebravam fora do Windows. Agora
  passam por `ferramentas/xinka/_fontes.py` (mesmo arquivo nas pastas do sistema, depois fonte livre do repositório,
  com aviso). No Windows nada muda. Teste: `tests/test_xinka_fontes.py`. `compor_paineis.py` continua servindo à
  skill `curadoria-de-quadrinhos`.
- **Histórico.** `docs/historico/README.md` diz que a pasta é arquivo e aponta a versão atual de cada texto antigo.
  Os outros arquivos com poucas linhas são modelos para preencher (`templates/`), curtos de propósito.
- **Banner e animação.** Já tinham sido refeitos com a bola nova (`d4a4802`, `0790102`); a nota antiga estava
  desatualizada. A prévia social do GitHub foi trocada pelo fundador em 16/12 para o
  `assets/brand/banner-rastro.jpg` atual (Settings → Social preview).
- **Decisões do fundador aplicadas:** a tabela "Em que computador" saiu de `site/sobre.html` (ficou "De onde") e
  a versão subiu para 2.2.0 nas três CLIs, com release publicada pela tag `v2.2.0`.

## 16 de dezembro de 2026: melhorias vindas de duas avaliações externas

- **Origem:** duas IAs testaram o kit uma noite inteira com pessoas simuladas (marmita, frete, ateliê). Notas e o
  mapa falha → mudança → como conferir estão em [avaliacoes-externas.md](avaliacoes-externas.md).
- **Método:** `AGENTS.md` ganhou triagem com modos leve/padrão/profundo, regra de parada, exemplo em rodadas e
  quatro portões (conta, quebrar antes de mostrar, regra do setor, quem responde). Nova `AGENTS-CURTO.md`;
  `ATIVAR.md` e `AGENTE.md` repetem a curta (teste confere).
- **Guias novos:** riscos por tipo de negócio, preço e conta, sistema com dinheiro e dados, quando o protótipo não
  basta, operação com gente, só com o celular, mostrar para alguém, perguntas por tipo de projeto.
- **Busca:** `recursos/intencoes.json` é lido pelas três CLIs e pelo portal (via `gerar_vitrine.py`). Para mudar
  uma intenção, edite o JSON, rode `gerar_vitrine.py` e os testes de `test_metodo_e_busca_leiga.py`.
- **CLI:** ajuda de `init` com `--ambiente` e `--pasta`; aviso quando o ambiente não foi escolhido. Rode
  `setup/empacotar_cli_python.py` depois de mudar `snowball_cli/`.
- **Catálogo:** pacote `produto-web-multiusuario`; exemplo testado na skill `pagamento-em-sandbox`; README com
  contagens conferidas por `tests/test_contagens_readme.py`.
- **Limpeza:** três capturas de tela soltas na raiz (`tr-*.png`) saíram.
- **Falta:** repetir as avaliações com a revisão nova; testes com gente real e em aparelho físico.

## 13 de dezembro de 2026: portal novo, guias expandidos e acervo completo (juntado na `main` em 13/12, sem PR; portal publicado)

- **Onde ver:** o portal no GitHub Pages, publicado pelo `pages-portal.yml` a partir da `main`.
- **Portal.**
  - Noite como padrão; topo com estrelas e links em que a bola rola no hover.
  - Céu vivo nas aberturas (`initCeu`), rodapé novo com o morro e "Subir o morro".
  - Páginas longas viram abas (`initAbasSecoes`, rótulo em `data-aba` ou no `h2`); listas grandes paginam com "Ver mais" (`initMaisRolar`).
  - O catálogo mostra um setor por vez, como abas.
  - Cards de skill com tom e sinal por área (`AREAS` em `site/app.js`); especialistas em crachá (`ARQUETIPOS`).
- **Português com original em inglês.**
  - `recursos/traducoes-pt.json` guarda as descrições traduzidas (764 skills).
  - `ferramentas/aplicar_traducoes.py` grava a tradução em `uso` no índice e o original em `uso_en`. Rode antes dos geradores. A CI confere com `--checar`.
  - O portal mostra o botão "Ver original em inglês".
  - **Não rode `ferramentas/conciliar_inventario.py`**: ele está desatualizado e reescreveria o índice inteiro a partir dos cabeçalhos em inglês.
- **Guias expandidos:** jogos, sites, negócios, primeira conversa, economia de tokens, contexto e rotina, IA local e nuvem, glossário, créditos, mantenedor e identidade. `docs/README.md` virou um índice por momento.
- **Acervo `grok` (tudo entrou, de um jeito ou de outro).**
  - 6 skills com licença aberta em `skills/ORIGENS.md` (canvas-design, theme-factory, skill-creator, slack-gif-creator, slidev, text-to-speech).
  - **722 skills** de licença aberta copiadas da revisão fixada de cada origem, cada uma com `LICENSE` e link em `skills/ORIGENS-ACERVO.md`. Ficam em `recursos/acervo.json` (fora do `indice.json`, que continua só com o núcleo); CLIs Python, Node e Go, catálogo, créditos e portal leem os dois.
  - **72 especialistas** do everything-claude-code (MIT) em `recursos/agentes/`, com aviso de origem no topo e a licença em `recursos/agentes/LICENSE-everything-claude-code`.
  - **211 sem licença aberta ou sem origem confirmada**: catalogadas em `recursos/acervo-referencias.json` (propósito, onde achamos, motivo) e cobertas por **22 skills Kanex escritas do zero** a partir só do propósito (godot-do-zero-ao-jogavel, figma-com-ia, hospedagem-de-site, azure-sem-susto, login-seguro, direcao-de-arte-para-interface…). A tabela "substitui" está no fim de `skills/ORIGENS-ACERVO.md`.
  - nota-rapida e financas-pessoais, do fundador, entraram como skills Kanex, sem caminhos nem dados pessoais. A skill de anúncios de um cliente virou `auditoria-de-anuncios-meta`, genérica, sem nome nem dado do cliente.
  - As 722 descrições foram traduzidas; `aplicar_traducoes.py` grava nos dois arquivos.
  - Segurança: instaladores `curl | sh` dentro das skills copiadas (agents-debug, aws-transform, rds-db2) viraram "baixar, ler, rodar"; links bit.ly ganharam aviso. O scanner nas 722 só acusou texto defensivo de skills de segurança, e-mails de exemplo e um placeholder de chave.
  - O repositório cresceu: `skills/` tem cerca de 55 MB de arquivos (a taste-skill entrou sem a pasta `assets/` de 38 MB). Os instaladores baixam o repositório inteiro; se ficar pesado, dá para mover o acervo para um pacote opcional.
- **Segurança.** Links quebrados da política de segurança e do código de conduta corrigidos. O scanner (`security/scanner.py`) acusa os `LICENSE.txt` das skills de terceiros por regra, e os e-mails dos autores dentro das licenças OFL das fontes. Os dois são esperados.
- **Testes:** 87 em Python (5 pulados) e `go test`, todos passando.
- **Mudança no scanner, autorizada pelo fundador:** a linha universal de instalação (w.txt/l.txt do próprio Pages) entrou em `INSTALADORES_OFICIAIS`, e a regra de `pull_request_target` só vale em `.yml`/`.yaml`. Sem isso a CI acusava a própria documentação.
- **Depois da junção:** o teste do painel de tokens quebrava só no Windows (saída com acento em cp1252); o `--json` agora sai em ASCII. A urllib3 da skill processing-s3-uploads subiu para 2.8.0 (três falhas conhecidas na 2.7.0), com os hashes do PyPI.
- **Maturidade (0 a 4) preenchida.** `ferramentas/calcular_maturidade.py` grava `nivel_maturidade` no índice e no acervo com regras que qualquer um confere (0 referência, 1 analisado, 2 instalável, 3 com instruções de 900+ caracteres, 4 citado em teste). A CI confere com `--checar`; rode antes dos geradores do site. O portal mostra o nível em palavras ("Pronto para instalar", "Testado no projeto").
- **Falta, por decisão do fundador:** nova release, se quiser.
- **Falta de trabalho:**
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
