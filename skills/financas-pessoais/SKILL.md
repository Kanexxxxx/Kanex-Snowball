---
name: financas-pessoais
description: Finanças pessoais organizadas numa pasta local — registrar gastos e receitas, analisar extratos e faturas, montar orçamento, acompanhar metas e fazer contas (juros, parcelamento, investimento, IR). Use quando o assunto for dinheiro pessoal, contas, extrato, fatura, orçamento, gastos, economia ou investimentos. Para dúvida conceitual curta, responda direto sem abrir arquivos.
---

# Finanças pessoais

Criada pelo fundador do Kanex Snowball para o próprio uso e aberta para todos. Os dados ficam só no
computador da pessoa; nada vai para a nuvem nem para o GitHub.

## Onde fica

Tudo numa pasta `financas/` escolhida pela pessoa (crie na primeira vez e coloque no `.gitignore` se a pasta
estiver dentro de um repositório).

- `NOTAS.md`: estado atual — contas (apelido + 4 últimos dígitos), orçamento vigente, metas, decisões.
- `lancamentos.csv`: registro das transações.
- `documentos/`: extratos, faturas, comprovantes, com nome `AAAA-MM-DD-<banco>-<tipo>.pdf`.

## lancamentos.csv

Formato que o Excel brasileiro abre direto: separador `;`, decimal com vírgula, UTF-8 com BOM.
Cabeçalho: `data;descricao;categoria;valor;conta;obs`

- `data` em `AAAA-MM-DD`; `valor` em reais, negativo = saída, positivo = entrada.
- Categorias: `moradia`, `alimentacao`, `transporte`, `saude`, `educacao`, `lazer`, `assinaturas`,
  `compras`, `impostos-taxas`, `investimentos`, `renda`, `transferencias`, `outros`.
- Linhas novas sempre ao fim; nunca reescreva o arquivo.
- Analise com código, filtrando período e categoria, sem colar o CSV inteiro na conversa.
  Em pandas: `read_csv(f, sep=';', decimal=',', encoding='utf-8-sig')`.

## Tarefas comuns

- **Extrato ou fatura**: extraia as transações (skill `pdf` se for PDF), categorize, mostre totais por
  categoria e o que chama atenção. Grave no CSV só se a pessoa pedir.
- **Orçamento**: parta dos gastos reais dos últimos meses, não de porcentagens prontas. Registre o
  orçamento aprovado em `NOTAS.md`.
- **Planilha**: `.xlsx` (skill `xlsx`) só quando pedirem; senão, responda na conversa.
- **Contas** (juros compostos, parcelamento, rentabilidade, IR): calcule com código e mostre fórmula e premissas.

## Regras

- Selic, CDI, IPCA, câmbio e rendimentos mudam: busque o valor atual ou pergunte. Nunca invente.
- Investimento: mostre números, premissas, riscos e custos (IR, taxas); a decisão é da pessoa.
- Nunca guarde senha, token, CVV, número completo de cartão ou conta, ou CPF; mascare (`**** 1234`).
- Não faça pagamento, transferência nem ordem em banco ou corretora — só oriente.
- Não apague nem reescreva `lancamentos.csv` ou documentos sem autorização.
