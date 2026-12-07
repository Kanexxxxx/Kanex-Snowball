# 🌐 Portal oficial Kanex Snowball — especificação

**Estado: planejamento, não publicado.** Hospedar o código do site no mesmo repositório. Coordenar com a reconstrução em andamento.

## Produto e identidade

Criar uma porta de entrada gratuita, com descoberta de skills inspirada na experiência de catálogos como Find Skill (sem copiar marca, código ou ativos). Identidade própria: azul gelo, fundos profundos, SVGs locais, cards, temas claro/escuro, animações discretas, responsividade, teclado, contraste e prefers-reduced-motion. Não esconder conteúdo essencial em efeitos.

| Página | Conteúdo |
|---|---|
| Início | Missão, exemplos, fluxo de trabalho, status real |
| Instalação | Windows/macOS/Linux, terminal e chats; adaptadores, comandos copiáveis, pré-requisitos, diagnóstico, simulação e reversão |
| Biblioteca | Busca e filtros por capacidade, licença, origem, maturidade, plataforma, idioma, hardware e custo; página por recurso |
| Guias | Projetos, IA local, nuvem, segurança, orçamento e solução de problemas |
| Licenças | Direitos vigentes, autores, créditos, proposta futura separada |
| Segurança | Uso responsável, riscos, permissões, comunicação privada de vulnerabilidades |
| Comunidade | Formulários, contribuições, feedback e casos reais autorizados |
| Atualizações/status | Revisão publicada, changelog, releases, testes, incidentes e manutenção |
| Apoie | Doações voluntárias, finalidade e transparência, sem acesso condicionado |

## Arquitetura

Usar GitHub Pages para conteúdo estático gratuito (ver limites e termos atuais). Proposta: site/ para fontes e build estático; publicação por workflow oficial somente após aprovação do fundador, com permissões mínimas. Avaliar gerador estático leve ou HTML/CSS/JS; não exigir servidor, banco ou login no MVP. Tratar Markdown e dados comunitários como não confiáveis, sanitizar HTML, evitar execução de código externo, fixar dependências. Não expor tokens no cliente. Testar base path /Kanex-Snowball/ e links relativos. O endereço esperado após ativação é https://kanexxxxx.github.io/Kanex-Snowball/; não anunciar como ativo antes de testar.

Gerar o catálogo a partir dos manifestos reais do repositório (recursos/indice.json e atribuições), vinculado a SHA e data. Diferenciar referências, recursos instaláveis e recursos testados. Não duplicar manualmente contagens. Instalação: conferir scripts e documentação na revisão publicada, inclusive migração do nome antigo e suporte real por assistente. Não divulgar comandos novos ainda não validados.

## Indicadores honestos

| Indicador | Fonte / regra |
|---|---|
| Estrelas, forks, issues | API pública GitHub, cache e data da coleta |
| Downloads | Downloads de assets de releases, não total de usuários |
| Usuários/instalações | Desconhecido até medição voluntária legítima; não inferir de estrelas, clones ou visitas |
| Avaliações | Feedback voluntário moderado, tamanho da amostra e método; incluir críticas |
| Resultados | Estudos de caso autorizados, distinguindo relato de verificação independente |
| Estado | Últimos testes e deploy observáveis, data, manutenção/incidente registrado; não inventar uptime |
| Doações | Valores agregados confirmados, taxas e despesas; sem dados privados |

Se a API falhar, mostrar último dado com data ou indisponível. Não fabricar testemunhos, estrelas, número de usuários ou avaliações. Telemetria opcional e desativada por padrão; sem envio de histórico pessoal. Qualquer medição persistente exige revisão de privacidade e consentimento adequado.

## Doações e comunidade

GitHub Pages permite links de doação e financiamento coletivo, mas não é hospedagem para comércio eletrônico/SaaS comercial. Usar link externo de provedor autorizado (avaliar GitHub Sponsors, Pix via provedor, alternativas), não receber dados de cartão no site nem criar conta financeira sem autorização. Configurar FUNDING.yml apenas com destinos reais aprovados. Enquanto não configurado, mostrar estado transparente. Ver [APOIE.md](../APOIE.md).

MVP: encaminhar feedback para issues e contribuições existentes; avaliar Discussions quando habilitado. Não publicar depoimento sem consentimento, moderar spam, preservar avaliações negativas legítimas. Vulnerabilidades em canal privado. Backend futuro somente se necessário, com autenticação, proteção contra abuso, retenção e custos aprovados.

## Fases e critérios de aceite

1. Validar identidade e navegação; publicar documentação estática com links testados.
2. Integrar catálogo, pesquisa e instruções de instalação comprovadas.
3. Integrar métricas reais, feedback e estudos de caso; validar consentimento.
4. Ativar doações após escolha do fundador; testar links sem cobrança não autorizada.
5. Testar mobile/desktop, teclado, contraste, movimento reduzido, desempenho, links, falha de API, deploy e rollback. Registrar revisão, evidência e pendências.

Somente o fundador aprova publicação oficial. Não declarar site, integração de pagamento, monitoramento ou métricas funcionando antes de validação.

Referências: [Termos do GitHub Pages](https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features) · [Documentação Pages](https://docs.github.com/en/pages).
