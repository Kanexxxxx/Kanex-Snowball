---
name: auditoria-de-anuncios-meta
description: Auditar e melhorar campanhas de anúncios na Meta (Facebook e Instagram Ads) focadas em conversão — rastreamento (Pixel e API de Conversões), estrutura de campanhas, público, criativos, orçamento, métricas que importam e um plano de ação priorizado. Use quando a pessoa já anuncia e quer saber por que não vende ou onde está desperdiçando dinheiro.
---

# Auditoria de anúncios na Meta

Escrita pelo Kanex Snowball a partir da função de uma skill de um cliente específico do fundador, **sem nenhum dado
desse cliente** (veja `recursos/acervo-referencias.json`). Para conectar pela API, veja a skill `integracao-meta`.

## 0. Antes de olhar números

- Pergunte: **o que é uma conversão** para este negócio (compra, mensagem no WhatsApp, cadastro), quanto vale em
  média e qual custo por conversão ainda dá lucro. Sem isso, não existe "bom" ou "ruim".
- Peça acesso de leitura ao Gerenciador de Anúncios (ou exportação dos relatórios). Nunca a senha da pessoa.
- Período: últimos 30 dias, comparado aos 30 anteriores, e descarte dias com mudança grande (promoção, site fora).

## 1. Rastreamento (primeiro, porque tudo depende dele)

- Pixel instalado e disparando os eventos certos (confira no Gerenciador de Eventos e na extensão Meta Pixel Helper).
- **API de Conversões** ligada para não perder eventos bloqueados pelo navegador; deduplicação por `event_id`.
- Qualidade da correspondência de eventos razoável; domínio verificado; eventos priorizados configurados.
- Compare as vendas que a Meta diz ter gerado com as vendas reais do período. Diferença enorme = rastreamento quebrado.

## 2. Estrutura

- Campanhas demais com orçamento pequeno cada uma ficam presas em aprendizado. Prefira poucas campanhas, cada uma
  com orçamento suficiente para ~50 conversões por semana no conjunto (orientação da própria Meta; confira a atual).
- Objetivo da campanha igual ao objetivo do negócio (Vendas para venda, não Tráfego).
- Mudanças grandes e frequentes reiniciam o aprendizado: agrupe ajustes.

## 3. Público

- Públicos muito estreitos encarecem; o direcionamento amplo com bom criativo costuma funcionar melhor hoje.
- Exclua quem já comprou quando o objetivo é cliente novo.
- Remarketing com janelas e mensagens próprias (quem viu produto ≠ quem abandonou carrinho).
- Sobreposição entre conjuntos faz você competir com você mesmo.

## 4. Criativos (onde mora a maior parte do resultado)

- Variedade real de ângulos (problema, prova, oferta, bastidor), não cinco versões da mesma imagem.
- Primeiros 3 segundos do vídeo e a primeira linha do texto fazem o trabalho.
- Fadiga: frequência subindo e taxa de clique caindo = criativo cansado; renove.
- Formato nativo de cada posição (vertical para Stories e Reels).
- Nada de promessa que o produto não cumpre; respeite as políticas de anúncios da Meta.

## 5. Métricas que importam

| Métrica | O que indica |
|---|---|
| custo por resultado e ROAS | se dá lucro (compare com a margem real) |
| CTR (link) | se o anúncio chama atenção do público certo |
| custo por mil (CPM) | concorrência e qualidade do público |
| taxa de conversão da página | se o problema está depois do clique |
| frequência | cansaço do público |
Clique alto e venda baixa quase sempre é página, preço, frete ou confiança — não anúncio.

## 6. Entrega

Um relatório curto com: o que está quebrado (rastreamento, estrutura), onde está o desperdício (com valor em reais),
e **três ações priorizadas** com o resultado esperado e como medir em 7 e 14 dias. Mudar orçamento ou pausar campanha
é decisão da pessoa: proponha, não execute sem autorização.
