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

## Exemplo de briefing preenchido

Site de uma escola de natação infantil em Goiânia.

| Item | Resposta |
|---|---|
| Tarefa principal | o responsável marca uma aula experimental e recebe a confirmação no WhatsApp |
| Para quem | mãe ou pai de criança de 3 a 10 anos, morando a até 5 km |
| Sinal de sucesso | 10 aulas experimentais marcadas pelo site no primeiro mês |
| Etapas separadas | página pública → formulário de agendamento → lista no painel da recepção |
| Fora desta versão | pagamento on-line, área do aluno, app |
| Erros a testar | telefone sem DDD, horário que lotou entre abrir e enviar, internet caindo no envio |

## Se… então

| Se… | Então |
|---|---|
| a tarefa principal não cabe numa frase | o site ainda é dois projetos; escolha um |
| há login ou pagamento | veja `login-seguro` e `pagamento-em-sandbox` antes da primeira linha |
| a pessoa só tem o celular | veja `docs/guias/so-com-celular.md` e prefira página estática |
| há foto de criança | só com autorização escrita dos responsáveis |

## Como conferir

- [ ] Alguém de fora fez a tarefa principal no celular e no computador.
- [ ] Os dois erros deliberados mostram uma mensagem que a pessoa entende.
- [ ] Nenhuma chave aparece no código da página (veja o código-fonte no navegador).
- [ ] A navegação funciona só pelo teclado, e o foco é visível.

## Não faça

- começar pelo painel administrativo;
- prometer funcionalidades que estão "fora desta versão";
- publicar sem o teste com alguém de fora.
