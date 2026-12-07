# Passagem — Kanex Snowball

Etapa atual: reconstrução completa do núcleo universal, governança Snowball, adaptadores multi-IA, catálogo de modelos, conhecimento Geração 1, portal estático (`site/`) e suíte de testes concluídos em branch de PR (`feat/reconstrucao-snowball-nucleo-governanca-portal`).
Decisões pendentes exclusivas do fundador (`@Kanexxxxx`):
1. Revisar e aprovar o Pull Request da reconstrução para merge na `main`.
2. Ativar GitHub Pages (`Settings > Pages > Source: GitHub Actions`) quando desejar publicar o portal `site/` em `https://kanexxxxx.github.io/Kanex-Snowball/`.
3. Decidir sobre revisão jurídica da `PROPOSTA-LICENCA.md` e opção DCO/CLA (`security/DCO-E-TERMOS-CONTRIBUICAO.md`).
4. Conferir o guia privado de segurança da conta mantido exclusivamente em pasta privada local (fora do repositório público).
Arquivos relevantes: `docs/AUDITORIA-CONCILIACAO.md`, `core/`, `adapters/`, `security/`, `knowledge/`, `models/`, `site/`, `.github/workflows/ci-seguranca.yml`, `tests/`.
Como validar: executar `python -m unittest discover -s tests -v`, `python ferramentas/gerar_site_dados.py` e `python security/scanner.py knowledge`.
Próxima ação: revisão e decisão do fundador no Pull Request aberto no GitHub.
