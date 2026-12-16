# Avaliações externas e o que mudou

Em 13 e 14 de dezembro de 2026, duas IAs diferentes testaram o Kanex Snowball por uma noite inteira, cada uma com
uma pessoa simulada, seguindo o método do começo ao fim. Nenhuma das duas tinha acesso a este repositório para
escrever: só leram, rodaram e relataram.

| Teste | Pessoa simulada | Projeto | Revisão avaliada |
|---|---|---|---|
| Simples + complexo | caixa de mercado só com celular; ex-dono de transportadora | marmita congelada; plataforma de frete de ida e volta | `main` de 13/12 |
| Prático | dona de ateliê de papelaria para festas | resolver encomenda confirmada que ficou inviável | `b51272f` |

Notas recebidas: repositório **6,8** e **7**; método em projeto simples **8**; método em projeto complexo **6**;
catálogo na prática **6,5**; potencial **8,5** e **9** (condicionado às melhorias abaixo).

Esta página liga cada falha apontada à mudança feita e ao jeito de conferir. Ela serve para quem for avaliar de novo.

---

## Método (AGENTS.md)

| Falha apontada | O que mudou | Como conferir |
|---|---|---|
| Parar de perguntar cedo serve para o iniciante e falha no projeto complexo e irreversível | Seção 4: três perguntas de triagem e modos leve, padrão e profundo; regra de parada (só pergunta que muda preço, contrato, responsável, prazo ou critério); exemplo de entrevista em rodadas intercaladas com provas | `AGENTS.md` §4; `tests/test_metodo_e_busca_leiga.py` |
| Nada manda verificar licença, órgão regulador, dinheiro de terceiro | Portão 3 na seção 5 e o guia [riscos por tipo de negócio](../guias/riscos-por-tipo-de-negocio.md), com tabela por setor e onde conferir | `AGENTS.md` §5 |
| Sem alerta sanitário para comida | Triagem cita vigilância sanitária; tabela do guia de riscos; intenção "comida" na busca | buscar "quero vender marmita congelada" |
| Sem preço, custo e margem no núcleo; conta de plataforma esquecia aquisição, suporte, provisão | Portão 1 e o guia [preço e conta](../guias/preco-e-conta.md), com auditoria da própria conta | `AGENTS.md` §5 |
| O método não manda quebrar o próprio protótipo | Portão 2: tentar quebrar antes de mostrar, com lista do que testar | `AGENTS.md` §5 |
| Não diz quando contratar um responsável técnico | Portão 4, com gatilhos, e a seção "Quem responde" do guia de sistema | `AGENTS.md` §5 |
| Etapa 3 sem ajuda para achar gente de verdade | Guia [mostrar para alguém](../guias/mostrar-para-alguem.md): sinal combinado antes, quem chamar, mensagem, prova manual com pagamento | `AGENTS.md` §5 |
| Arquivo longo para IA gratuita de celular; sem plano B quando a IA não lê o link | [AGENTS-CURTO.md](../../AGENTS-CURTO.md), com 13 regras, e instrução para a IA dizer que não leu; as versões de bolso antigas repetem a curta, conferido por teste | `tests/test_links_e_estrutura.py` |

## Guias novos

| Falha apontada | Guia |
|---|---|
| Sem caminho guiado de sistema transacional seguro nem modelo de ameaças | [sistema com dinheiro e dados](../guias/sistema-com-dinheiro-e-dados.md) |
| Sem critério de quando o arquivo único deixa de servir nem teste de paridade | [quando o protótipo não basta](../guias/quando-o-prototipo-nao-basta.md) |
| Operação com gente e plantão fora da conta | [operação com gente](../guias/operacao-com-gente.md) |
| Publicar pelo celular difícil; trilha "só tenho celular" | [só com o celular](../guias/so-com-celular.md), com passo a passo tocando na tela |
| Perguntas genéricas para tipos diferentes de projeto; checagem de marca e de mercado | [perguntas por tipo de projeto](../guias/perguntas-por-tipo-de-projeto.md) |

## Catálogo, busca e CLI

| Falha apontada | O que mudou | Como conferir |
|---|---|---|
| Buscas em linguagem do dia a dia davam zero no portal | Palavras vazias saem da busca; se nada tem todas as palavras, o portal mostra os mais próximos, ordenados; intenções de `recursos/intencoes.json` mostram um guia como ponto de partida | `catalogo.html?q=acabou o papel depois que a cliente aprovou` |
| Na CLI, os primeiros resultados não davam o próximo passo | As três CLIs leem as mesmas intenções, imprimem "Ponto de partida" com o guia e pontuam por cobertura das palavras | `snowball search "loja celular login cliente pagamento"` |
| "Sandbox" misturava pagamento e execução de código | A intenção de pagamento rebaixa itens de execução isolada | `snowball search "pagamento pix sandbox"` |
| README com números de universos diferentes | Tabela diz o que cada número conta; teste confere com o repositório | `tests/test_contagens_readme.py` |
| `--pasta` confundia; padrão Claude sem aviso | Ajuda de `init` explica `--pasta` e `--ambiente`; ao criar sem `--ambiente`, a CLI avisa como trocar | `snowball init --help` |
| `qa-completo` com nome amplo demais | README dos pacotes diz "QA de mídia"; pacote novo `produto-web-multiusuario` | `pacotes/README.md` |
| Skill de pagamento sem exemplo | Máquina de estados, exemplo em Python que roda (idempotência guardada, aviso assinado e repetido, prazo, estorno único) e tabela por modalidade | `tests/test_exemplo_pagamento.py` |
| Contagem de maturidade N0 em tudo | Nível de 0 a 4 calculado por regra | `ferramentas/calcular_maturidade.py --checar` |

## O que ainda não está provado

- Nenhuma das duas avaliações teve gente real. As melhorias saíram de pessoas simuladas.
- iPhone, Android físico e leitor de tela não foram testados pelos avaliadores.
- Tração (gente usando e contando) não se resolve com código.

Para medir de verdade: repetir os dois testes com a revisão nova e, quando possível, com pessoas reais, usando o
mesmo incidente e conferindo se chegam a um próximo passo viável sem saber o nome de uma skill.
