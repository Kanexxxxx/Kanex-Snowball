# Histórico de versões — Kanex Snowball

## Próxima versão

- **Licença nova para o material original: MIT com Commons Clause.** Continua grátis para usar, adaptar e compartilhar, e você pode vender o que criar com o kit; o que fica proibido é vender o próprio kit, uma cópia com outro nome ou cobrar acesso a ele. Vale das próximas versões em diante (a v2.2.0 e anteriores seguem só MIT) e não muda a licença das skills e especialistas de terceiros. As 100 skills e os 40 especialistas do Kanex passam a levar o mesmo aviso.
- Sem duplicidades: saíram uma cópia idêntica (`ecc-council`) e dois atalhos antigos da Prisma; entrou `prisma-orm-setup`. Todas as skills têm nome único, igual ao da pasta. Skills de fontes diferentes com o mesmo propósito foram agrupadas em 15 famílias (`recursos/familias.json`): a busca e o portal mostram a recomendada e guardam as outras em "Outras versões". O kit fica com 868 skills.
- README com cards desenhados na marca (céu de noite, encosta e uma bola que cresce de card em card) para as quatro entradas, as seis etapas do bolo de pote e os números do kit, e emojis nos títulos. Os cards são SVG gerados por `ferramentas/gerar_cartoes_readme.py`, com o texto convertido em desenho para a fonte aparecer igual em qualquer aparelho; um teste avisa se os números ficarem velhos.
- Portal revisto: menu em gaveta que sobe de baixo no celular e no tablet (o topo estourava a tela no tablet), fichas do catálogo com o tom do setor no lugar da logo repetida, esqueleto de carregamento, toque com resposta, troca de página com direção, fontes servidas pelo próprio site (nada mais é pedido ao Google) e acessibilidade sem violações no axe. Detalhes em `docs/historico/site-revisao-dezembro-2026.md`.
- README e abertura do site com voz própria: a frase de entrada fala de quem já largou uma ideia no meio, os atalhos são por situação ("só tenho o celular", "terminei um projeto"), a tabela de etapas segue um exemplo real de bolo de pote, os selos genéricos e os emojis dos títulos saíram, e a licença aparece como "pode / não pode".
- Portal com mais movimento, todo no gesto da bola de neve: a ficha vira a gaveta ao abrir, as fichas deslizam ao filtrar e caem como neve no "Ver mais", o sulco do menu desliza entre páginas, e copiar solta flocos. Nada disso roda com movimento reduzido.
- Arquivos soltos removidos: marca antiga, banners genéricos e 3,3 MB de mídia que o portal não usava.
- Conferência do acervo do fundador nome por nome: seis skills de licença aberta que tinham ficado de fora entraram com crédito (efeitos sonoros, fala para texto, troca de voz e isolar voz da ElevenLabs; `json-canvas` do Obsidian; `caveman`). O kit passa a 870 skills. Seis etapas internas de pacotes já catalogados foram registradas nas referências.

## v2.2.0 (2026-12-16)

- As 44 skills próprias mais curtas ganharam um exemplo concreto e uma lista "Como conferir".
- Os scripts de quadrinhos (`ferramentas/xinka/`) funcionam também em Linux e Mac: quando a fonte do Windows não existe, usam uma do sistema ou uma fonte livre do repositório.
- Duas avaliações externas longas viraram mudanças: entrevista calibrada pelo custo do erro, quatro portões antes de publicar (conta, quebrar antes de mostrar, regra do setor, quem responde), versão curta do método para colar no chat e oito guias novos (riscos por tipo de negócio, preço e conta, sistema com dinheiro e dados, quando o protótipo não basta, operação com gente, só com o celular, mostrar para alguém, perguntas por tipo de projeto). Detalhes em `docs/tecnico/avaliacoes-externas.md`.
- Busca em linguagem do dia a dia no portal e nas três CLIs: frases como "só tenho celular e não posso gastar" mostram um guia como ponto de partida e os itens mais próximos, em vez de zero resultados.
- Pacote novo `produto-web-multiusuario`; a skill `pagamento-em-sandbox` ganhou exemplo que roda e é testado.
- Cada skill, especialista e ferramenta tem um nível de maturidade calculado por regra (de "só referência" a "testado no projeto"), na busca da CLI e no portal.
- O painel de tokens funciona no terminal do Windows (a saída em JSON não quebra mais com acentos).
- Dependência com falha conhecida atualizada numa skill do acervo (urllib3 2.8.0).
- Portal mais escuro e com movimento: céu com estrelas que cintilam e estrelas cadentes, topo em que a bola rola sob o link, rodapé com o morro, páginas longas divididas em abas e listas que carregam aos poucos.
- Skills que vieram em inglês agora aparecem em português, com o original a um clique ("Ver original em inglês"). A CLI também busca e mostra em português.
- Cards de skills com cor e sinal por área e crédito de quem publicou; especialistas em formato de crachá.
- Seis skills novas com licença aberta: canvas-design, theme-factory, skill-creator, slack-gif-creator, slidev e text-to-speech. Origem e revisão em `skills/ORIGENS.md`.
- Acervo do fundador inteiro no kit: 722 skills de licença aberta copiadas da origem com crédito, 72 especialistas de programação (everything-claude-code, MIT) e 24 skills novas do Kanex — 22 escritas do zero para fazer o trabalho das que não tinham licença aberta (Godot, Figma, hospedagem, Azure, login, direção de arte e outras), mais nota-rapida e financas-pessoais. O kit passa de 116 para 864 skills e de 40 para 112 especialistas, todos com descrição em português. A lista do que não foi copiado e o que substitui cada uma estão em `recursos/acervo-referencias.json`.
- Guias de jogos, sites, negócios, IA local, primeira conversa, economia de tokens e glossário reescritos por etapa, e um índice da documentação por momento.
- Animação de abertura refeita (10 s): um floco pousa no alto da encosta, vira uma bolinha, desce juntando os montinhos do caminho, cresce, balança e para; no fim aparece o nome. A câmera acompanha a bola e o cenário tem profundidade (estrelas, cordilheira, morros com pinheiros). Fonte: `ferramentas/animacao-marca/cena.html`; render: `gerar.mjs`.
- Fonte nova nos títulos do portal, no nome da animação e no banner: Unbounded (OFL), escolhida pelo fundador e servida pelo próprio site. A comparação com as outras quatro candidatas está em `assets/brand/propostas-fonte/`.
- Banner social refeito com a bola nova à esquerda e a frase à direita.
- Página inicial do portal refeita: a animação é o fundo da abertura, em tela cheia e sem controles (com botão de pausa e só a imagem final para quem pede menos movimento); a neve do vídeo vira o chão da página, e o caminho de seis etapas aparece como o sulco da bola, crescendo a cada etapa. As três imagens genéricas saíram. O portal inteiro passou para as cores da cena (noite, neve, sulco e o creme das estrelas).
- A Rastro virou a marca do projeto, com aprovação do fundador. Ela aparece no README, no ícone e no cabeçalho do portal e na prévia social do repositório (`assets/brand/banner-rastro.jpg`). Os arquivos da Dobra continuam em `assets/brand/`.

## v2.1.1 (2026-12-09)

- O portal abre com a animação da bola de neve. A proposta de marca Rastro aparece em `site/direcoes.html`; a Dobra continua sendo a marca em uso até a decisão do fundador.
- Os instaladores encontram a release e a revisão da `main` sem a API do GitHub. Com a API limitada (403 ou 429), baixam o script pelo raw com limite de tamanho e continuam exigindo o SHA-256 quando ele é informado.
- As três CLIs desistem de uma conexão parada depois de 25 s (ajustável em `SNOWBALL_HTTP_IDLE_MS`) e tentam o snapshot do codeload uma segunda vez.
- O teste pós-publicação do Pages pede a raiz do portal com barra.
- Guia para continuar o desenvolvimento numa máquina nova: [docs/tecnico/desenvolver-em-pc-novo.md](docs/tecnico/desenvolver-em-pc-novo.md).

## v2.1.0 (2026-12-09)

- Instalação de uma linha: a release anexa `install.ps1` e `install.sh` e inclui os dois no `SHA256SUMS.txt`.
- As três CLIs (Go, Python e Node) buscam pelo Git por HTTP e pelo codeload quando a API do GitHub responde 403 ou 429.
- Nova animação de abertura do README (`modelos/projetos/bola_de_neve.py`).

## Correções obrigatórias da auditoria pós-PR #9 (2026-12-07)

- **CLI Universal Canônica (v2.1.0):** unificação completa de Go (`cli/go/`), Node.js (`cli/snowball.mjs`) e Python (`snowball_cli/motor.py`, `cli.py`) com materialização real multi-arquivo (`SKILL.md`, `LICENSE`, `references/`, `scripts/`), adaptadores por ambiente, cache verificado por Git blob SHA-1, `remove`, `revert`, `update` e `verify` por SHA-256 de recibos.
- **Pipeline de Releases (`.github/workflows/release-cli.yml`):** `go vet` + `go test`, empacotamento `.zip`/`.tar.gz` + `.sha256` em 6 alvos, testes reais dos binários em Linux/Windows/macOS sem Node/Python/Git no `PATH`, e publicação de Release + `SHA256SUMS.txt` estritamente bloqueada à autorização do fundador.
- **Segurança dos Instaladores (`setup/instalar.ps1` e `setup/instalar.sh`):** validação de versões mínimas (`Node >= 18`, `Python >= 3.9`), preferência por Release oficial com `SHA256SUMS.txt`, limite de tamanho, verificação Git blob SHA-1 + SHA-256, staging atômico, proteção contra symlinks/path traversal e recusa de sobrescrita não gerenciada.
- **Aprovação Humana Real (`core/assinatura.py`, `core/diretor.py`):** verificação criptográfica real via OpenSSH `ssh-keygen -Y verify` e confirmação externa por revisão `APPROVED` em Pull Request do GitHub; classificação honesta `aprovacao_declarada_nao_autenticada` para JSON local (ignorando campos falsos de assinatura) e bloqueio via `--exigir-autenticacao`.
- **Orquestrador Operacional Fechado (`core/orquestrador.py`):** ciclo completo planejamento → materialização → execução → diagnóstico e recuperação limitada de falhas → validação independente → parada antes de `aprovacao-humana`.
- **Compatibilidade Multi-IA Real, Arte Algorítmica & Suítes Categorizadas:** testes ao vivo em Antigravity e Claude Code documentados honestamente (`docs/tecnico/compatibilidade-multi-ia.md`), manifesto `Crystallization Accretion` + demonstrador ao vivo e slot da logo oficial em `site/direcoes.html`, e executor categorizado `ferramentas/executar_suites.py` + `docs/historico/39-checklist-aceitacao-humana.md`.

## Reconstrução crítica: Portal Multi-Página, CLI Universal, Cards Animados e Governança Real (2026-12-07)

- **CLI Universal e Instalação Limpa:** substituição do comando inline longo em Python por CLI Node.js 18+ zero-dependências (`cli/snowball.mjs`), entry point Python/`uvx` (`snowball_cli/`, `pyproject.toml`), código-fonte Go + workflow de release multiplataforma (`cli/go/`, `.github/workflows/release-cli.yml`), instaladores auditáveis sem pipe (`setup/instalar.ps1`, `setup/instalar.sh`) e protocolo Chat/Celular sem pasta.
- **Portal Oficial Multi-Página (15 páginas):** reconstrução completa em `site/` usando as próprias skills do Snowball (`frontend-design`, `rossark-motion-skill`, `webapp-testing`), com Núcleo Snowball animado, busca por intenção e gaveta lateral (`skills.html`), 5 arquétipos de especialistas (`agentes.html`), comparador de VRAM/RAM/orçamento (`modelos.html`) e 3 direções visuais distintas para decisão do fundador (`direcoes.html`).
- **README Completo & Cards SVG Animados:** `README.md` e `COMECE-AQUI.md` reconstruídos com 11 cards/pills SVG glassmorphic animados (`assets/brand/`), sumário navegável e tabela clara de requisitos obrigatórios vs. opcionais.
- **Fim da Autoaprovação, Avaliador 8D & Benchmark de Contexto:** `core/diretor.py` exige comprovante humano com hash SHA-256 (rejeita bots/agentes); `core/avaliacao.py` implementa avaliação em 8 dimensões com bloqueadores rígidos; `ferramentas/medir_contexto.py` mede redução empírica de 81,41% no contexto bruto.
- **Validação Completa:** 50/50 testes automatizados aprovados, 0 achados críticos/altos no scanner de segurança, prova real em Blender 5.2.2 LTS e inspeção visual/interativa em navegador real (desktop e mobile).

## Conciliação do núcleo, governança e portal (2026-12-07)

- Diário do Diretor com 11 etapas, pré-condições, evidências vinculadas por hash e retomada. Adaptadores por projeto em core/adaptadores.py.
- Instalação seletiva via Git ou HTTPS e comprovante de ativação. O diagnóstico de RAM e VRAM orienta a escolha do perfil de produção.
- Fluxo de contribuição voluntária, triagem estática, quarentena e verificação da decisão de Kanex por comentário público do PR e revisão Git.
- Portal estático com busca, catálogo gerado a partir de manifestos, formulário voluntário de experiências e fontes das métricas. O deploy depende de configurar Pages.
- Correção de integridade no viewer p5.js, prova de movimento em Blender pela CLI e registro de reservas entre agentes.
- Catálogo com 105 skills, 40 especialistas, 44 pacotes e 14 fichas de modelos. A matriz de testes distingue instalações, simulações de perfil e validação nativa.

## Reconstrução Kanex Snowball

- Identidade e URLs do repositório atualizadas. `ATIVAR AGENTE`, `AGENTE.md` e a configuração de cache existente continuam disponíveis.
- Ativação por ambiente, relatório de disponibilidade e diário local com evidências vinculadas à revisão.
- Pilotos com decodificação efetiva, conferência de legendas e hashes dos arquivos avaliados.
- Busca unificada, prova local de voz e transcrição, regras de curadoria voluntária e documentação da cobertura dos testes.

## Biblioteca consultada pelo agente

- Ativação obrigatória antes da entrevista e da análise da referência em pedidos iniciados pelo protocolo.
- Piloto editorial com evidências pré-render, teste de voz, relatório visual e verificação de entrega. Acrescentada uma retrospectiva dos dois pilotos que motivaram os testes.
- Entrada portátil em AGENTE.md, com início no navegador ou em uma IA com terminal.
- Busca pública por revisão do GitHub e instalação por pacote ou por recurso. Recibos registram instalações e permitem desfazer arquivos intactos.
- Vistoria local por manifesto, com agrupamento por nome e hash de conteúdo.
- Perfis locais de usuário, projeto, direção criativa e orçamento.
- Novos pacotes de direção, pós-produção, plugins, interface, Vue, testes, documentação, jogos e comércio.

## Biblioteca por projeto

- Pacotes para conteúdo, plataformas, IA local e em nuvem, QA, sites, APIs, jogos e automações.
- Instalação seletiva no Windows, modelos de legenda, execução local e checkout de teste.

## Versão inicial

- Agentes de produção, scripts audiovisuais, exemplos de jogos e catálogos de skills.
