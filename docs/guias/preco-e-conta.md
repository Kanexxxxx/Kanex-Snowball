# Preço e conta

> Para a IA: este é o roteiro do primeiro portão da seção 5 do [AGENTS.md](../../AGENTS.md). Faça a conta **com** a
> pessoa, uma linha por vez, com os números dela. Rotule cada número: **fato** (ela sabe), **estimativa** (ela
> acha), **hipótese** (ninguém sabe ainda). Um preço só vai para a página depois da auditoria da seção 4.

Errar o preço é a forma mais comum de quebrar trabalhando: vende muito, trabalha muito e o dinheiro não aparece.

---

## 1. Negócio simples (produto ou serviço vendido por unidade)

| Linha | Pergunta para a pessoa | Exemplo (marmita) |
|---|---|---|
| Custo direto por unidade | quanto gasta de material para fazer uma? | ingredientes R$ 7,40 + embalagem R$ 1,10 |
| Taxas por venda | quanto fica com a maquininha, o app ou o Pix? | 3% no cartão |
| Entrega | quem paga a entrega? | cliente paga à parte |
| Tempo por unidade | quantos minutos leva? quanto vale a hora dela? | 12 min, hora de R$ 20 = R$ 4,00 |
| Custo fixo do mês | o que paga mesmo sem vender? | gás, internet, MEI = R$ 190 |
| Preço de venda | | R$ 22 |
| **Sobra por unidade** | preço − (direto + taxas + tempo) | 22 − (8,50 + 0,66 + 4,00) = **R$ 8,84** |
| **Unidades que pagam o mês** | fixo ÷ sobra | 190 ÷ 8,84 ≈ **22 marmitas** |
| **Preço mínimo** | o preço em que a sobra é zero | (8,50 + 4,00) ÷ 0,97 ≈ **R$ 12,90** |

Leia o resultado em voz alta para a pessoa: "Com R$ 22, cada marmita deixa uns R$ 9 depois de pagar o seu tempo.
Vendendo 22 por mês, você paga as contas fixas. Da 23ª em diante é lucro."

**Contar o tempo dela é obrigatório.** Sem essa linha, a conta mente.

---

## 2. Plataforma, marketplace ou app com dois lados

Aqui a conta tem mais linhas, e as que costumam faltar são as que quebram o negócio.

| Linha | O que perguntar |
|---|---|
| Receita por transação | quanto a plataforma fica de cada venda (taxa, porcentagem ou assinatura)? |
| Custo de conseguir cada lado | quanto custa trazer um vendedor e um comprador (anúncio, visita, comissão, tempo)? Os dois lados têm custo. |
| Quanto tempo cada um fica | em quantos meses metade dos clientes para de usar? |
| Imposto sobre a receita | qual o enquadramento? (contador) |
| Taxa do meio de pagamento | por transação, inclusive Pix e estorno |
| Suporte humano | quantos atendimentos por transação, quantos minutos cada, quanto custa a hora? |
| Operação fora do horário | quem atende de madrugada, fim de semana, feriado? quanto custa? |
| Provisão para prejuízo | quanto se perde com fraude, cancelamento, disputa, estorno? |
| Ferramentas | hospedagem, banco de dados, mensagens, e-mail, mapas |
| Dinheiro em caixa | quantos meses o caixa aguenta sem lucro? |
| **Gatilho de parada** | qual número, em qual data, faz a pessoa parar ou mudar de rumo? |

Faça três cenários (pessimista, base, otimista) e mostre qual alavanca mais mexe no resultado. Num teste real de
plataforma de frete, a primeira conta dizia R$ 190 de margem por carga e equilíbrio com 474 cargas por mês. A
auditoria, incluindo custo de aquisição, provisão, imposto e uma central de atendimento realista, chegou a cerca de
R$ 75 por carga e equilíbrio perto de 1.760 por mês, com o cenário pessimista negativo. A primeira conta teria
levado a pessoa a gastar com confiança errada.

---

## 3. Assinatura ou avulso?

Assinatura só faz sentido se o problema acontece **todo mês**. Se acontece três vezes no ano, compare:
"três usos avulsos custam menos que um mês de assinatura?". Se sim, comece avulso. Meça a frequência antes de
fixar o modelo.

---

## 4. Auditoria da própria conta (não pule)

Depois de chegar a um número, refaça procurando o que falta:

1. Contei o tempo de quem faz e de quem atende?
2. Contei taxa de pagamento, imposto e estorno?
3. Contei quanto custa conseguir cada cliente, nos dois lados?
4. Contei perdas: desperdício, cancelamento, devolução, fraude?
5. Usei número que a pessoa **sabe** ou que eu inventei? Troque o inventado por um intervalo.
6. O concorrente cobra quanto? (fonte, não lembrança)
7. O que acontece se o preço subir 20%? E se a venda cair pela metade?

Mostre a conta antes e depois da auditoria. A diferença é o aprendizado.

---

## 5. O que registrar

- `.agente-local/decisoes.md`: preço escolhido, conta usada, o que é fato e o que é hipótese.
- `.agente-local/custos.md`: o que a pessoa já gastou e assinou.
- `PASSAGEM.md`: o gatilho de parada, com número e data.

Os especialistas `gestor-de-orcamento` e `estrategista-de-marketing` ajudam a montar a planilha. Veja também a
seção 5 do [guia de negócios](negocios-e-marketing.md).
