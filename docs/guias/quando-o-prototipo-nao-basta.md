# Quando o protótipo não basta

> Para a IA: o primeiro protótipo costuma ser um arquivo único (HTML com JavaScript, planilha, página no Canva).
> Isso é certo para a etapa 2. Este guia diz **quando** ele deixa de servir, **em que ordem** migrar e **como provar**
> que nada se perdeu. Ferramenta que limita o projeto deve ser trocada; ficar preso a ela é falha do processo.

---

## 1. Sinais de que é hora de migrar

Basta um destes:

| Sinal | Por que o arquivo único não aguenta |
|---|---|
| **Dinheiro** entra na conta (preço, taxa, divisão, desconto) | número com vírgula flutuante erra centavos; regra misturada com tela fica impossível de testar |
| **Precisa lembrar** de pedidos, clientes ou estoque entre um acesso e outro | guardar no navegador some quando a pessoa troca de aparelho |
| **Mais de uma pessoa** usa ao mesmo tempo (cliente e dona, motorista e embarcador) | duas pessoas disputando a mesma vaga só são resolvidas por um servidor com banco |
| **Uma trava precisa valer fora da tela** (preço mínimo, limite, permissão) | qualquer pessoa edita a página no próprio navegador e pula a trava |
| **Lote ou simulação** (calcular 1.000 cenários, importar planilha, relatório do mês) | a tela trava e o cálculo fica escondido |
| **Integração** com pagamento, WhatsApp, e-mail ou mapa | chaves de acesso não podem ficar dentro da página |

Se nenhum sinal apareceu, **não migre**. Página simples publicada vale mais que sistema pela metade.

---

## 2. A ordem de migrar

1. **Regra vira módulo testável.** Tire as contas e decisões da tela e ponha num arquivo separado (Python ou
   JavaScript), com testes. A tela passa a só chamar o módulo.
2. **Dinheiro vira centavos inteiros** (ou tipo decimal), com arredondamento escrito.
3. **Trava vai para o banco.** Unicidade, mínimo, uma vaga para um pedido. O banco recusa, não a tela.
4. **Estado vai para o banco**, com idempotência guardada (ver
   [sistema com dinheiro e dados](sistema-com-dinheiro-e-dados.md)).
5. **Tela fala com o servidor** por uma API com contrato escrito (skill `contrato-de-api`).
6. **Volume vira simulação.** Rode o módulo com centenas de casos inventados para ver onde a conta quebra.
7. **Só então** integre pagamento, mensagens e o resto, cada um no seu ambiente de teste.

Um passo por vez, com os testes verdes antes do próximo.

---

## 3. Teste de paridade: a tela e o motor dizem a mesma coisa?

Antes de desligar o protótipo antigo, separe 20 casos reais ou realistas (inclusive os estranhos: valor zero,
número com ponto de milhar, palavra sem acento, data no limite). Rode cada caso no protótipo e no sistema novo e
compare. Diferença tem que ser explicada (bug antigo corrigido) ou corrigida (bug novo). Guarde os 20 casos como
teste automático.

---

## 4. Para onde migrar (escolha pelo problema)

| Situação da pessoa | Caminho sugerido | Custo |
|---|---|---|
| Só celular, quer guardar pedidos simples | planilha do Google com formulário; a página manda para o formulário | grátis |
| Computador, primeiro sistema, poucos usuários | servidor Python ou Node com SQLite, rodando no próprio computador para testar | grátis |
| Precisa ficar no ar com login e banco | banco Postgres gerenciado (skills `postgres-sem-servidor`, `supabase`) e hospedagem com plano gratuito | grátis com limite; pago quando crescer |
| Muito volume, dinheiro de terceiros | o mesmo, mais o profissional técnico responsável | pago |

Diga o custo e o que exige (conta, cartão, computador) antes de escolher, como manda a seção 8 do
[AGENTS.md](../../AGENTS.md).
