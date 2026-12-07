# Guia de Sites, SaaS, Lojas e APIs — Kanex Snowball

Este guia consolida práticas validadas em projetos reais de sites comerciais, agendamento com PIX, e-commerce, CRM, verificação explicável e APIs.

## Fluxo recomendado (da ideia à prova real)
1. **Ative com o pacote adequado:**
   - Site institucional / landing / SaaS: `--tipo geral --pacote sites`
   - Backend / integrações / checkout: `--tipo geral --pacote apis`
2. **Defina 1 tarefa principal verificável** antes de escolher framework (ex.: "visitante agenda horário no celular e vê confirmação clara").
3. **Divida em etapas isoladas:** interface pública → contrato de API → autenticação/segurança → pagamentos em **SANDBOX** → painel administrativo.
4. **Critérios obrigatórios de validação (além de "compilou"):**
   - Responsividade mobile (360–430 px) e desktop.
   - Contraste acessível no tema claro e escuro.
   - Navegação por teclado e foco visível.
   - Estados reais de carregamento, lista vazia, campo inválido e falha de rede/API.
   - Contratos HTTP corretos (ex.: `DELETE` sem exigir corpo JSON obrigatório; `/health` respondendo 200 sem expor segredos).
   - Pagamentos (PIX, Stripe, Asaas) sempre testados primeiro em **SANDBOX**, com bloqueio contra vendas reais acidentais em ambiente local.
5. **Explicabilidade:** em qualquer resultado exibido ao usuário final (análise, erro, preço, status), explique o **motivo** em linguagem simples.
