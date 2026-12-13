---
name: documentos-com-marca
description: Produzir documentos, apresentações e planilhas com a identidade da marca e escrever junto com a pessoa — Word, PowerPoint e Excel com cores, fontes e modelo da empresa; documentos vivos para compartilhar e comentar; coautoria em etapas; guia de escrita e de marca; e um modelo de skill para começar a sua. Use quando a pessoa precisar de um documento para entregar, apresentar ou circular.
---

# Documentos com marca

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que algumas skills de documentos com marca e de
escrita sem licença aberta faziam (veja `recursos/acervo-referencias.json`). Para a parte técnica de cada formato,
o catálogo tem `docx`, `pptx`, `xlsx` e `doc-coauthoring` com licença aberta.

## 1. Pergunte para quem é e o que a pessoa precisa decidir ou fazer depois de ler

Um relatório para o sócio, uma proposta para cliente e um manual para funcionário têm formas diferentes.
Pergunte também **onde** vai ser lido (celular, impresso, telão) e se existe modelo da empresa.

## 2. Marca aplicada de verdade

- Use o **modelo oficial** (`.dotx`, `.potx`, planilha modelo) se existir; senão crie um com: cores (com códigos),
  fontes (com licença para o uso), logo em boa resolução, margens e estilos de título.
- Aplique por **estilos**, não formatação manual: Título 1/2/3, Corpo, Legenda no Word; layouts mestres no PowerPoint;
  estilos de célula e tabela no Excel. Assim a marca muda em um lugar só.
- Nada de cor fora da paleta, nada de fonte que o computador do cliente não tem (incorpore ou use fonte segura).

## 3. Por formato

- **Word**: sumário automático, numeração de páginas, cabeçalho com logo, tabelas com estilo, imagens com legenda.
  Revise com controle de alterações quando outras pessoas forem mexer.
- **PowerPoint**: uma ideia por slide; título que já diz a conclusão ("Vendas cresceram 18% com o delivery");
  texto grande; gráfico simples com destaque na série que importa; notas do apresentador com o que falar.
- **Excel**: uma aba de entrada, uma de cálculo, uma de resultado; fórmulas, não números colados; validação nos campos
  de entrada; congelar cabeçalho; formato de moeda e data brasileiros quando for para o Brasil.
- **Documento vivo** (Google Docs, Notion, documento compartilhado): quando várias pessoas vão comentar. Seções com
  dono, data de atualização no topo, decisões marcadas.

## 4. Escrever junto, em etapas

1. **Contexto**: a pessoa despeja o que sabe (anotações, áudio transcrito, e-mails). Você organiza, sem escrever ainda.
2. **Esqueleto**: proponha títulos das seções e uma frase do que cada uma diz. Aprovação.
3. **Rascunho por seção**: escreva uma seção, a pessoa reage, ajuste. Não escreva tudo de uma vez.
4. **Teste com o leitor**: releia como quem vai receber — o que fica confuso? o que falta para decidir?
5. **Acabamento**: marca, revisão ortográfica, links funcionando, exportação no formato pedido.

## 5. Guia de escrita

- Frase curta, voz ativa, palavras do leitor. Jargão só com explicação.
- Comece pela conclusão; detalhe depois.
- Números exatos com unidade e data. Nada de "muito" e "vários" quando há número.
- Corte: "no mundo de hoje", "solução inovadora", "vale ressaltar que".
- Se a empresa tem guia de marca (tom de voz, palavras proibidas), ele vence este.

## 6. Modelo para criar uma skill própria

```markdown
---
name: nome-em-minusculas-com-hifen
description: O que a skill faz e quando usar, numa frase que uma IA reconheça.
---

# Nome legível

## Quando usar
## Passo a passo
## O que não fazer
## Como conferir que deu certo
```
Depois rode `python -I ferramentas/registrar_skill.py <nome> "<para que serve>"` para entrar no catálogo.
