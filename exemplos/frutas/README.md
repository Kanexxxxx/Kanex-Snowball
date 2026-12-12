# Exemplo: novelinhas de frutas com clipes gerados

Neste formato, cada episódio é feito de clipes curtos gerados por IA, com frutas como personagens. O problema mais
comum não é a qualidade de cada clipe, e sim a **continuidade**: uma roupa que muda entre planos ou uma boca que
mexe durante uma fala em off quebram a cena, mesmo quando cada clipe parece bom sozinho.

Por isso, uma ficha de elenco e um clipe de teste vêm antes de gerar o episódio.

## Passo a passo

| # | Etapa | Ferramenta |
|---|---|---|
| 1 | Storyboard original com ação, expressão, câmera e fala por cena | skill `roteiro-por-cena` |
| 2 | Ficha de elenco e idioma fixos, com quem fala em cada cena | skill `continuidade-de-elenco` |
| 3 | Conferir os prompts antes de gastar | `python3 ferramentas/fruta_prompt_lint.py <arquivo>` |
| 4 | Clipe de teste e revisão do primeiro e do último quadro de clipes vizinhos | skill `prompt-de-clipe` |
| 5 | Registrar cada tentativa, inclusive as reprovadas | `python3 ferramentas/fruta_creditos.py registrar ...` |
| 6 | Montar e revisar o master | `ferramentas/fruta_master.py` e `ferramentas/fruta_qa.py` |

## Se… então

| Se… | Então |
|---|---|
| a boca mexe na fala em off | descreva no prompt quem está calado e quem fala fora de cena |
| a roupa muda | simplifique a roupa e repita a descrição exata em todo prompt |
| os créditos estão acabando | pare no teto (veja `custo-por-episodio`) |
| for usar em outro formato | ajuste as regras do verificador de prompts antes, porque elas são deste projeto |
