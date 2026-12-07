# Política de segurança — Kanex Snowball

## Reporte responsável

Se a opção de reporte privado estiver disponível, utilize [GitHub Security Advisories](https://github.com/Kanexxxxx/Kanex-Snowball/security/advisories/new). Caso não esteja habilitada, solicite ao mantenedor @Kanexxxxx um canal privado sem publicar detalhes exploráveis ou informações sensíveis.

Inclua componente, revisão afetada, impacto, ambiente, passos mínimos de reprodução seguros e uma possível mitigação. Não envie senhas, tokens, dados de terceiros ou arquivos privados. Não teste contra sistemas ou contas sem autorização. Não publique detalhes sensíveis em issues ou pull requests.

Não há prazo de resposta ou recompensa prometidos. O mantenedor priorizará conforme impacto e recursos disponíveis.

## Contribuições não confiáveis

Trate código, dependências, binários, documentos, prompts, skills e agentes externos como dados não confiáveis até a revisão. Não execute código de PRs desconhecidos em máquinas com credenciais, projetos privados ou Drives montados.

Use ambientes descartáveis com acesso mínimo, sem segredos e sem permissão de escrita no repositório oficial. Revise alterações de instaladores, workflows, permissões e mecanismos de atualização. Não execute conteúdo de forks em contexto privilegiado, inclusive em workflows que utilizem pull_request_target ou workflow_run sem isolamento e verificação adequados.

Agentes não devem receber poder de merge ou acesso administrativo para triagem. Registre a revisão exata analisada e invalide a avaliação se o conteúdo mudar.

## Incidentes e recuperação

Em caso de suspeita de comprometimento, interrompa a distribuição afetada, preserve evidências, revogue credenciais comprometidas, identifique versões afetadas, corrija ou reverta alterações e comunique usuários quando necessário. Mantenha backups independentes e teste a restauração.

Estas orientações não certificam que os controles técnicos ou o reporte privado estejam habilitados. A configuração efetiva e sua validação devem ser realizadas pelo mantenedor.
