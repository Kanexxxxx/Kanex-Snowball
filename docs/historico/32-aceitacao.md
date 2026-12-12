# Aceitação da reconstrução

As primeiras reproduções usaram a base pública `bc5d6ea`. A reconstrução preserva também a revisão `5ec0078`, com os documentos oficiais de licenças, segurança e governança. Rode `python -m unittest discover -s tests -v` no checkout a validar. Testes audiovisuais usam FFmpeg e ffprobe. `Prévia com pendência` é um resultado esperado quando falta a revisão de audição.

| Perfil solicitado | Evidência nesta rodada |
|---|---|
| Computador fraco e orçamento zero | Rota manual e benchmark pendente em máquina fraca |
| Canal faceless em PC com GPU | Diagnóstico NVIDIA no Windows, mídia local e verificação de provas. Render editorial real no novo fluxo pendente |
| Animação infantil | Rota de preparação e voz local PT-BR testada. Episódio completo pendente |
| Primeiro site | Pasta e modelo criados. Tarefa com pessoa externa e acessibilidade pendentes |
| Jogo | Jogo web e reinício exercitados no Chrome. Instalações Godot e Roblox sem transação no motor nesta rodada |
| Sistema de vendas | SQLite com pagamento repetido e reembolso exercitados com dados de teste |
| Outro idioma | Teste atual em PT-BR. Outro idioma pendente |
| Computador em nuvem | Escopo do diagnóstico documentado. Execução remota pendente |
| Projeto interrompido | Retomada com artefato alterado reabre etapa e dependências |
| Ideia fora do catálogo | Busca equivalente e caminho de pesquisa. Produção representativa pendente |
| Computador usado ao mesmo tempo | Registro de RAM e VRAM disponíveis. Medição concorrente pendente |
| Ideia vaga e pessoa iniciante | Modelos de conversa e de perfil. Sessão ao vivo com iniciante pendente |

As 11 regressões passaram no Windows com Python 3.12 e 3.14. A [matriz de CI](../../.github/workflows/validacao.yml) inclui Linux com Python 3.9, Windows e macOS. Os resultados remotos ficam pendentes enquanto a branch estiver local. Os modelos reais foram executados sem chamada paga. Energia, preparação de dependências e desempenho em planos comerciais continuam sem medição.
