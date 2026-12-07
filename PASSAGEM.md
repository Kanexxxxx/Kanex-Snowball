# Passagem do Kanex Snowball

**7 de dezembro de 2026.** A conciliação local preserva a revisão publicada `ad12d44` e o trabalho do [PR #6](https://github.com/Kanexxxxx/Kanex-Snowball/pull/6) em `b255378`. O histórico do merge local identifica ambas as origens. Confira a posição da `main` e o SHA do PR antes de continuar.

| Área | Evidência e retomada |
|---|---|
| Núcleo | Diário do Diretor com hashes, adaptador selecionado por projeto e recuperação do índice comunitário por `python -m core.memoria "termo"`. |
| Instalação | Transporte seletivo HTTPS, cache de consulta, verificação de identidade Git e comprovante. Confira o [guia de instalação](docs/INSTALACAO-UNIFICADA.md). |
| Comunidade | Prévia voluntária, triagem, quarentena e verificação da decisão do fundador por comentário do PR. O registro de incorporação exige confirmação do merge. [Curadoria](docs/34-curadoria-comunitaria.md) |
| Portal | Site em `site/`, catálogo gerado por `python ferramentas/gerar_site_dados.py`, teste Chrome em três tamanhos. O ambiente de Pages depende de configuração e execução autorizadas. |
| Blender | Prova com três quadros renderizados em Blender 5.2.2 pela CLI. [Procedimento](docs/35-prova-blender.md) |
| Segurança | Renderizador p5.js com SRI. O alerta do GitHub depende de uma nova análise após integração. A governança de mantenedor único exige decisão sobre a regra de aprovação da própria contribuição. |
| Coordenação | A [reserva de tarefas](docs/36-continuidade-multiagentes.md) registra responsável, escopo, data, revisão, evidências e expiração da reserva. |

Use `python -m unittest discover -s tests -v`, `python ferramentas/gerar_site_dados.py` e `python security/scanner.py knowledge` para revalidar. Registre o resultado e a próxima decisão no PR ou no registro privado de continuidade. A publicação, o merge e as alterações administrativas seguem a [governança oficial](GOVERNANCE.md).
