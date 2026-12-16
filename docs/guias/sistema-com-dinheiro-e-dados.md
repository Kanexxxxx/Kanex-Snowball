# Sistema com dinheiro e dados

> Para a IA: use este guia quando o projeto passa de "página" para "sistema que guarda pedidos, pagamentos,
> documentos ou dados de outras pessoas". Ele dá a **ordem** de construir, não só as peças. As skills citadas
> (`login-seguro`, `pagamento-em-sandbox`, `contrato-de-api`, `postgres-sem-servidor`, `integracao-whatsapp`)
> detalham cada parte. Antes de começar, confira se o protótipo já precisa migrar:
> [quando o protótipo não basta](quando-o-prototipo-nao-basta.md).

---

## 1. A ordem de construir

Cada passo termina com um teste que prova o passo. Não avance com o anterior vermelho.

| # | Passo | Prova de que está pronto |
|---|---|---|
| 1 | **Quem é quem.** Liste os papéis (cliente, vendedor, operação, administrador) e o que cada um pode ver e fazer. | tabela de permissões escrita; um teste por papel tentando fazer o que não pode |
| 2 | **Estados do pedido e do pagamento.** Desenhe a máquina de estados: criado → aguardando pagamento → pago → em andamento → entregue → encerrado, mais cancelado, estornado, em disputa. Diga quais passagens são proibidas. | teste que tenta pular estado e é recusado |
| 3 | **Dinheiro em centavos inteiros**, nunca em número com vírgula flutuante. Arredondamento escrito. | teste com 0,1 + 0,2 e com divisão de 10 por 3 |
| 4 | **Travas no banco, não só na tela.** Unicidade, valores mínimos, uma vaga para um pedido. | teste com dois pedidos ao mesmo tempo disputando a última vaga |
| 5 | **Idempotência guardada no banco.** O mesmo pedido enviado duas vezes (botão apertado duas vezes, internet que reenvia) gera um resultado só, mesmo depois de reiniciar o servidor. | teste que envia duas vezes, reinicia e envia de novo |
| 6 | **Aviso do meio de pagamento (webhook) assinado e repetível.** Confira a assinatura, aceite o mesmo aviso repetido sem erro e sem duplicar. | teste com assinatura errada (recusa) e com aviso repetido (aceita uma vez) |
| 7 | **Login seguro.** Senha com hash forte, sessão que expira, bloqueio após tentativas, recuperação que não revela se o e-mail existe. | skill `login-seguro`; testes de tentativa repetida |
| 8 | **Registro de auditoria.** Quem mudou o quê, quando, de que valor para que valor. Ninguém apaga. | teste que confere o registro depois de cada ação de dinheiro |
| 9 | **Limite de pedidos por minuto** nas rotas de login, cadastro e pagamento. | teste que passa do limite e recebe recusa |
| 10 | **Cópia de segurança e restauração testadas.** Cópia que nunca foi restaurada não é cópia. | restaurar num banco vazio e conferir os totais |
| 11 | **Erro honesto.** Se o banco cair, a resposta diz "não foi possível salvar, tente de novo" e não finge sucesso. Nunca mostre detalhe interno. | teste com o banco desligado |
| 12 | **Ambiente de teste do pagamento** com cartões e Pix de teste, cobrindo aprovado, recusado, expirado, estornado. | skill `pagamento-em-sandbox` |

---

## 2. Modelo de ameaças por tipo de projeto

Pergunte "o que alguém mal-intencionado tentaria aqui?" e escreva a trava correspondente.

| Tipo | Ameaças típicas | Travas |
|---|---|---|
| Loja e pedidos | pedido duplicado, preço alterado na página, cupom reaproveitado, estoque negativo | preço calculado no servidor; idempotência; trava de estoque no banco |
| Marketplace de dois lados | vendedor falso, comprador que nega ter recebido, combinar por fora para fugir da taxa, avaliação comprada | verificação de cadastro; prova de entrega; pagamento retido por parceiro autorizado; avaliação só depois de transação |
| Dinheiro de terceiros | saque para conta de outra pessoa, conta invadida, estorno em massa | ver [riscos por tipo de negócio](riscos-por-tipo-de-negocio.md#3-dinheiro-de-terceiros-o-risco-que-mais-mata-projeto); segundo fator para saque; aviso de mudança de conta |
| Dados pessoais | vazamento, acesso de funcionário sem motivo, guardar mais do que precisa | coletar o mínimo; separar dado sensível; registro de quem acessou; prazo para apagar |
| Mensagem encaminhável (WhatsApp, e-mail, link) | dado de um cliente aparecendo na mensagem para outro; link que expõe pedido | **sigilo por construção**: a mensagem é montada a partir de um modelo que não tem campo para o dado proibido; links com código aleatório e prazo |
| Agendamento e vagas | duas pessoas na mesma vaga, reserva fantasma para bloquear concorrente | trava no banco; prazo para confirmar; limite por pessoa |
| Conta de usuário | senha vazada de outro site, robô criando contas | limite por minuto; verificação de e-mail; senha forte com hash |

---

## 3. Dados pessoais (LGPD) por entidade

Para cada tabela que guarda pessoa, escreva uma linha:

| Entidade | Campos | Para quê | Quem vê | Quanto tempo fica | Como apagar |
|---|---|---|---|---|---|
| Cliente | nome, telefone, bairro | entregar pedido | cozinha, entregador | 12 meses depois do último pedido | botão "apagar meus dados" e pedido por WhatsApp |

Se não souber responder "para quê", não guarde.

---

## 4. Contingência

- O que acontece se o meio de pagamento cair? (fila de pendentes, aviso ao cliente, nada de cobrar duas vezes)
- O que acontece se o servidor cair no meio de um pagamento? (o webhook repetido resolve, passo 6)
- Quem é avisado, por qual canal, e quem decide?
- Escreva o roteiro em `PASSAGEM.md`, na seção "se der errado".

---

## Quem responde

Uma IA monta, testa e explica. Ela não assina responsabilidade. Diga à pessoa, **na etapa de publicar**, que ela
precisa de um profissional técnico responsável (contratado, sócio ou consultoria) quando acontecer qualquer um destes:

- o sistema vai guardar ou movimentar dinheiro de terceiros em volume;
- vai guardar dados sensíveis (saúde, documentos, localização) de muita gente;
- surgiu um problema que ninguém consegue explicar;
- há compromisso de atendimento 24 horas ou prazo de resposta em contrato.

O que vier primeiro. Até lá, dá para prototipar e até operar em pequena escala com acompanhamento.
