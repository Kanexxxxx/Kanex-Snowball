# Modelos de scripts por tarefa

Escolha a tarefa que o seu projeto precisa resolver. O mesmo comparador CSV pode medir retenção por formato de vídeo ou duração por fase de jogo. O motor de estado pode controlar pares, missões ou checkpoints. Os scripts do Xinka são um exemplo de especialização para um layout concreto.

No terminal da biblioteca, use `python ferramentas/selecionar_modelo.py --buscar jogo` para procurar. Com `--modelo metricas` veja entradas, ajustes e teste. Com `--modelo metricas --destino ../MinhaComparacao` copie os arquivos para uma pasta nova. As dependências opcionais estão indicadas nos scripts e guias.

| Família | Para que serve | O que adaptar | Como verificar |
|---|---|---|---|
| [briefing](../modelos/projetos/briefing.md) | Entrevistar o criador em qualquer projeto | Público, plataforma, recursos, orçamento e primeiro resultado. | Uma pessoa consegue explicar como validar a entrega. |
| [pesquisa](../templates/ficha-de-referencia.md) | Pesquisar referências, classificar evidências e fontes | Substitua o assunto e a unidade de observação. Para jogos, anote a ação do jogador e a resposta do sistema. | Conferir fonte e tempo de três observações. |
| [roteiro](../templates/roteiro.md) | Roteirizar cenas, tutoriais, diálogos e sequências | Altere o tom, tempo e formato do diálogo segundo a audiência. | Cada linha cabe no tempo e tem ação observável. |
| [montagem](../ferramentas/midia.py) | Montar imagens com narração própria ou de qualquer provedor | Forneça imagens, duração por cena, voz, resolução e FPS no plano. | Renderizar, extrair quadros e medir o MP4. |
| [clipes](../ferramentas/fruta_master.py) | Montar sequência de vídeos, gameplay gravado ou animação | Forneça ordem, cortes, duração, fps e enquadramento de destino. Confira se o padrão vertical serve ao projeto. | Conferir primeiro e último corte, orientação e áudio. |
| [continuidade](../ferramentas/fruta_prompt_lint.py) | Revisar prompts e continuidade entre planos | Troque elenco, figurino, idioma e restrições específicas do validador. | Rejeitar cena com troca de personagem e aprovar a corrigida. |
| [audio](../ferramentas/eleven.py) | Voz, transcrição, alinhamento, efeitos e medição | Escolha gravação própria, modelo local ou API conforme orçamento e idioma. | Ouvir um trecho e comparar os tempos de palavras. |
| [composicao](../ferramentas/xinka/acelerar_tomada.py) | Compor painéis, detectar regiões, limpar letreiros e renderizar camadas | Troque o acervo, tipografia, dimensões e layout. Use esta família somente se o projeto precisar de composição por regiões. | Montar uma página e conferir uma prévia a 390 px antes das vozes. |
| [qa](../ferramentas/midia.py) | Conferir duração, fps, decodificação, legibilidade e volume | Defina especificações para vídeo horizontal, vertical ou captura de jogo. | Decodificação limpa e parecer sobre áudio e imagem. |
| [orcamento](../ferramentas/fruta_creditos.py) | Estimar, registrar e comparar consumo de recursos | Use moeda, custo e número de tentativas do projeto. | Um teste rejeitado entra no custo total. |
| [metricas](../modelos/projetos/comparar_csv.py) | Comparar métricas de canal, jogo ou outro projeto | Escolha coluna de grupo e de valor no CSV. Compare períodos equivalentes. | Conferir a mediana de uma amostra de três linhas. |
| [entrega](../modelos/projetos/entregar.py) | Empacotar uma entrega, validar integridade e preparar texto de publicação | Escolha uma pasta de entregáveis e o crédito de cada insumo. | Manifesto confere a cópia e detecta uma alteração posterior. |
| [jogo-web](../modelos/jogos/estado.js) | Prototipar partida, interface, eventos, objetivos e reinício no navegador | Substitua a regra de pares por checkpoints, itens ou desafios. Mantenha a progressão isolada. | Jogar, concluir, repetir um evento e reiniciar. |
| [godot](../modelos/jogos/objetivo.gd) | Gerenciar objetivo por evento e emitir progresso em Godot | Associe o sinal à ação do seu jogo e escolha a meta no Inspector. | Evento duplicado conta uma vez e a última coleta conclui a fase. |
| [roblox](../modelos/jogos/Objetivo.luau) | Gerenciar progresso de rodada em Roblox Studio | Escolha a unidade de progresso e crie uma instância por jogador ou rodada. | Concluir duas rodadas independentes e verificar reinício. |
| [retomada](../PASSAGEM.md) | Retomar uma tarefa sem reabrir o histórico inteiro | Registre caminho, decisão e próxima ação; habilite o hook no projeto se desejar. | Abrir a passagem em nova sessão e encontrar o último arquivo. |
| [blender](../skills/scenario-blender-animation/SKILL.md) | Criar 3D, materiais, rig, animação e iluminação para filme ou jogo | Escolha apenas uma especialidade e trabalhe numa cópia da cena. Instale o pacote 3D para usar mais módulos. | Renderizar três poses e inspecionar enquadramento e continuidade. |

| [curadoria](../modelos/projetos/curar_acervo.py) | Triar acervos locais, artes, vídeos, assets de jogo ou referências por assunto e direitos | Escolha tema, origem e estado de direitos de cada item do CSV. | Um item pendente fica fora da seleção. |

| [lote](../modelos/projetos/fila_render.py) | Executar renders em lote com retomada e registro de falhas por item | Use uma subpasta por episódio e monte planos com imagens e voz local. | Interromper após um item e retomar sem substituir o master existente. |
| [legendas](../ferramentas/qa_legendas.py) | Verificar SRT, duração, velocidade de leitura e divergências em relação à fala esperada | Aponte o SRT e o TXT das falas. Ajuste limites para o formato. | Detectar sobreposição e palavra divergente. |
| [edicao-manual](../modelos/projetos/receitas-editor.md) | Preparar cortes e faixas para um editor | Preencha resolução, timestamp, trilhas e versão. | Importar o primeiro trecho no editor. |
| [site-api](../modelos/projetos/briefing-site.md) | Transformar uma tarefa em página e documentar sua API | Modele jornada, entradas e erros com dados fictícios. | Uma pessoa consegue completar a tarefa e repetir o exemplo de resposta. |
| [checkout](../modelos/projetos/pedidos_demo.py) | Simular confirmação, duplicação e reembolso localmente | Use valores fictícios e IDs de eventos do sandbox quando incorporar um gateway. | O mesmo evento só muda o pedido uma vez. |
| [automacao-email](../modelos/projetos/rascunhos_demo.py) | Produzir rascunhos e conferir duplicações sem envio | Informe CSV fictício e modelo com variáveis. | Uma linha duplicada gera um rascunho e opt-out fica de fora. |
| [execucao-local](../ferramentas/rodar_local.py) | Gravar logs de tarefa leve ou dedicada | Use um ID novo e script da tarefa dentro do projeto. | Verificar código de saída e log sem reabrir toda a sessão. |

A pasta ferramentas/xinka preserva implementações especializadas do projeto de origem. Para ver como cada script histórico está representado, consulte [a correspondência com os scripts de origem](../exemplos/xinka/MAPA-DOS-SCRIPTS.md).
