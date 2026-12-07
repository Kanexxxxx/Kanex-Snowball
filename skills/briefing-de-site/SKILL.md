---
name: briefing-de-site
description: Planejar e validar sites, landing pages, lojas ou SaaS com foco em tarefa real do usuário, mobile, acessibilidade, estados de erro e segurança.
---

# Briefing e validação de site ou sistema web

## Quando usar
- Antes de escrever a primeira página de um site institucional, agendamento, CRM, loja virtual ou SaaS.

## Procedimento passo a passo
1. **Tarefa principal verificável:** defina em 1 frase o que um visitante real precisa conseguir fazer (ex.: agendar horário e receber confirmação; buscar uma skill e copiar o comando; fechar um pedido em sandbox).
2. **Arquitetura por etapas isoladas:** separe interface pública, API/dados, autenticação, pagamentos/sandbox e painel administrativo para evitar acoplamento.
3. **Requisitos obrigatórios de experiência:**
   - Responsividade mobile (360–430 px) e desktop sem quebra horizontal.
   - Contraste acessível (WCAG AA) nos temas claro e escuro.
   - Navegação por teclado e respeito a `prefers-reduced-motion`.
   - Estados reais de **carregamento, vazio, erro de rede e validação de formulário**.
4. **Segurança básica no cliente e servidor:** nunca expor tokens/chaves privadas no frontend, sanitizar entradas HTML/Markdown externas e separar ambiente de preparação do ambiente de produção.

## Critério de conclusão
- Testar a tarefa principal completa em desktop e mobile + pelo menos 2 casos de erro deliberados (campo inválido e falha de API/rede).
