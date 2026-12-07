# Contribuir com um aprendizado — Kanex Snowball

Criado por um. Aprimorado por muitos. Construído para todos.

Qualquer pessoa pode contribuir voluntariamente, mesmo sem saber programar. Uma descoberta, um erro bem documentado, uma melhoria de comunicação, um teste ou uma redução de custos podem ajudar outras pessoas. Não é necessário fornecer acesso ao computador ou ao histórico completo de conversas.

## Como enviar

Se quiser preparar a proposta na pasta do seu projeto, use o [modelo de contribuição voluntária](templates/contribuicao-publica.json) e rode `python -m core.conhecimento proposta.json --preparar-rascunho`. O rascunho fica local em `.agente-local/contribuicoes-em-revisao/`. Envie só a versão que revisou e pode compartilhar. [Procedimento de curadoria](docs/34-curadoria-comunitaria.md)

Abra uma issue para descrever uma experiência ou proposta. Para alterações em arquivos, utilize um fork e abra um pull request. Prefira uma melhoria por vez. Não envie vulnerabilidades ou segredos por canais públicos: consulte [SECURITY.md](SECURITY.md).

Inclua:

- Problema, contexto e objetivo.
- Tentativa, resultado observado, falhas e correções.
- Solução reutilizável, condições de aplicação e limitações.
- Exemplo fictício ou autorizado, evidência e modo de reproduzir.
- Ferramentas, versões, dependências, ambiente e custos, quando relevantes.
- Autoria, fontes, licença e autorização para compartilhar.
- Arquivos afetados e testes realizados, se houver código.

Distinga observação, hipótese, opinião e evidência confirmada. Não apresente experiência individual como regra universal. Não envie resultados de testes que não executou.

## Privacidade e procedência

Remova nomes, e-mails, credenciais, caminhos pessoais, dados de clientes e informações confidenciais. Reconstrua demonstrações com dados sintéticos. Confirme os direitos sobre código, imagens, modelos e textos de terceiros. Ao enviar uma skill, inclua licença e origem. Ao propor ferramenta externa, indique versão, dependências e requisitos; não execute instaladores desconhecidos.

A publicação em issues, PRs ou forks pode criar cópias públicas que não são integralmente recuperáveis. Revise o conteúdo antes de publicar. Consulte [LICENCAS.md](LICENCAS.md).

## Testes

Para atualizar uma política, informe fonte oficial e data. Rode o teste do caminho de entrada e confirme o isolamento do pacote em uma pasta nova, quando aplicável. Gere o catálogo de skills com `python ferramentas/gerar_catalogo.py` quando a alteração o exigir. Relate os testes não executados e os motivos.

## Avaliação e decisão

Contribuições são propostas, não atualizações oficiais automáticas. Podem passar por triagem, revisão de segurança, verificação de direitos, testes isolados e análise de utilidade. Agentes podem recomendar decisões; somente Kanex decide a incorporação oficial. Mudanças posteriores à revisão exigem nova avaliação.

O fundador pode aprovar, pedir alterações, adiar ou recusar. A participação não concede autoridade administrativa, remuneração prometida ou direito a merge. Consulte [GOVERNANCE.md](GOVERNANCE.md).

Ao enviar, confirme que tem direito de compartilhar o material sob os termos aplicáveis e que identificou conteúdo de terceiros. Essa declaração não substitui a verificação de procedência.
