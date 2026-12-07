# Passagem do Kanex Snowball

**7 de dezembro de 2026.** A [main](https://github.com/Kanexxxxx/Kanex-Snowball/tree/c0574a6da2700135ffc9784dfd08cf14af6c5df6) incorpora o [PR #7](https://github.com/Kanexxxxx/Kanex-Snowball/pull/7). A revisão do início único e da identidade do portal fica na branch `codex/snowball-inicio-portal`, para decisão de Kanex.

| Área | Evidência e retomada |
|---|---|
| Instalação | Comando único em README, guia inicial e portal. Testado no PowerShell com Git fora do PATH e caminho com espaço e acento. A recusa e a interrupção por EOF deixaram o destino livre. A instalação pública em `c0574a6` registrou quatro skills e sete agentes. [Referência](docs/INSTALACAO-UNIFICADA.md) |
| Portal | O [site público](https://kanexxxxx.github.io/Kanex-Snowball/) serve a `main` em `c0574a6`. HTML, CSS, JavaScript e catálogo retornaram 200 em uma sessão anônima. A nova revisão depende de integração e publicação manual. [Publicação](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47886967867) |
| Catálogo e apoio | A prévia passou em busca, filtro, teclado, cópia, API indisponível e telas de 320 a 1.440 px. A página pública do Sponsors ofereceu valor personalizado. [Fontes](docs/SITE-OFICIAL.md) · [Apoio](APOIE.md) |
| Blender | O Blender 5.2.2 renderizou três quadros da cena original pela CLI. A revisão de procedência está no [guia da prova](docs/35-prova-blender.md). O MCP ficou pendente de compatibilidade e o kit externo permaneceu em avaliação de licença. |
| Validação | A [CI da main](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47877975793) passou em Linux, Windows e macOS após reexecução do macOS. A suíte local da revisão do comando passou em 41 testes. |
| Segurança | A [análise CodeQL de c0574a6](https://github.com/Kanexxxxx/Kanex-Snowball/actions/runs/47888053979) passou em JavaScript/TypeScript e Python, sem alertas. O [alerta #1](https://github.com/Kanexxxxx/Kanex-Snowball/security/code-scanning/1) ficou corrigido. O autobuild de Swift falhou nos exemplos distribuídos. |
| Núcleo e comunidade | Diário do Diretor com hashes e busca do conhecimento validado via `python -m core.memoria "termo"`. A [curadoria](docs/34-curadoria-comunitaria.md) e a [reserva de tarefas](docs/36-continuidade-multiagentes.md) mantêm evidências e decisões de integração. |

## Organização da biblioteca

O inventário da base encontrou 453 arquivos Markdown e seis SVGs em `assets/brand/`, sem duplicatas exatas por identidade de blob entre esses arquivos. A revisão preserva os seis banners por finalidade e adiciona uma ilustração própria para o portal. Os links antigos dos guias continuam funcionando como entrada para a referência canônica.

- [Pacotes](pacotes/README.md) selecionam skills e agentes. [biblioteca.py](setup/biblioteca.py) materializa a escolha a partir dos manifestos e [novo_projeto.py](ferramentas/novo_projeto.py) aplica os adaptadores.
- [Modelos de scripts](modelos/README.md) são receitas executáveis que `selecionar_modelo.py` consulta por tarefa. [Modelos de IA](models/README.md) são fichas de hardware, execução e licença consumidas pelo portal.
- O [índice de conhecimento](knowledge/README.md) liga o catálogo ao diário, às evidências e às práticas que passaram por curadoria.
- A [conciliação das auditorias](docs/AUDITORIA-CONCILIACAO.md) preserva a [matriz de auditorias](docs/30-matriz-de-auditorias.md) e a [origem dos procedimentos](docs/33-experiencias-em-procedimentos.md).

Use `python -m unittest discover -s tests -v`, `python ferramentas/gerar_site_dados.py` e `python security/scanner.py knowledge` para revalidar. A integração e a publicação seguem a [governança oficial](GOVERNANCE.md).
