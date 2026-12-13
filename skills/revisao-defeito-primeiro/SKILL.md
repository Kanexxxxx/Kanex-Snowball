---
name: revisao-defeito-primeiro
description: Revisar uma mudança de código procurando primeiro os defeitos reais (o que quebra, para quem, em que caso), sem alterar nada — com desenvolvimento guiado por testes, testes de ponta a ponta estáveis no Playwright e auditoria de suíte de testes e CI que passam sem testar de verdade. Use antes de aprovar um PR, ao escrever lógica nova ou quando os testes parecem não pegar nada.
---

# Revisão com defeito primeiro

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que algumas skills de revisão e testes de origem não
confirmada faziam (veja `recursos/acervo-referencias.json`).

## 1. Revisar sem mexer

- A revisão é **somente leitura**: não edite os arquivos revisados. Entregue achados; quem decide é o autor.
- Leia a descrição do PR, depois o diff, depois o código ao redor que o diff chama ou é chamado por ele.
- Procure, nesta ordem:
  1. **Correção**: entrada vazia, nula, enorme, repetida, fora de ordem; erro de um a mais; concorrência; fuso horário; arredondamento de dinheiro.
  2. **Segurança**: entrada do usuário chegando a SQL, shell, HTML ou caminho de arquivo; segredo no código; permissão não checada no servidor.
  3. **Dados**: migração que apaga ou trava tabela grande; mudança incompatível com clientes antigos.
  4. **Erros**: exceção engolida, falha silenciosa, mensagem que não ajuda.
  5. Só depois: legibilidade e estilo.
- Cada achado com: arquivo:linha, **cenário concreto** que falha ("se o carrinho estiver vazio, `total[0]` estoura"),
  gravidade e sugestão. Sem cenário, é opinião — marque como tal.
- Diga também o que está bom e foi conferido. Revisão sem nenhum achado é válida; não invente problema.

## 2. Teste antes do código (TDD)

Para lógica nova ou correção de bug:
1. Escreva um teste que descreve o comportamento e **veja falhar** pelo motivo certo.
2. Escreva o mínimo de código para passar.
3. Melhore o código com os testes verdes.
Para bug: o primeiro teste reproduz o bug. Se você não consegue escrever o teste, ainda não entendeu o bug.

## 3. Playwright sem testes instáveis

- Localize elementos como o usuário vê: `getByRole('button', { name: 'Salvar' })`, `getByLabel`, `getByText`.
  Evite seletores CSS frágeis e XPath.
- Use as asserções que esperam sozinhas (`await expect(locator).toBeVisible()`); **nunca** `waitForTimeout` fixo.
- Cada teste independente: cria os próprios dados, não depende da ordem; login reaproveitado por `storageState`.
- Simule a rede (`page.route`) para serviços externos instáveis.
- Teste instável: rode com `--repeat-each=20` para reproduzir, grave trace (`--trace on`) só para investigar.

## 4. Auditar uma suíte que "passa"

Sinais de testes que não testam:
- asserção ausente ou só `expect(true)`; teste que só confere que "não lançou erro";
- mock que devolve exatamente o que o teste espera, sem passar pelo código real;
- fixtures desatualizadas que não refletem o formato atual dos dados;
- testes pulados (`skip`, `xit`) esquecidos; CI que ignora o código de saída;
- cobertura alta concentrada em código trivial.
Teste rápido de verdade: quebre de propósito uma regra importante e veja se algum teste falha. Se nenhum falhar, achou um buraco.
