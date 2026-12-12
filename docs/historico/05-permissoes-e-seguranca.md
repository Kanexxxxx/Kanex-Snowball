# Permissões de trabalho

Comece no modo padrão. Leia o caminho e a ação exibidos antes de aceitar. Use o modo de planejamento para avaliar mudanças. O modo de aceitar edições reduz interrupções e exige atenção à pasta aberta. Mantenha confirmação para execução de comandos com efeitos externos.

O arquivo `.claude/settings.exemplo.json` contém regras para bloquear leituras sensíveis e um exemplo de hooks locais. Leia os dois arquivos JavaScript e, com Node disponível, copie o exemplo para `.claude/settings.json` **no canal** se quiser ativá-los. Preserve configurações existentes. Confira regras em `/permissions`.

Não conceda permissão ampla para shell, exclusão recursiva, push forçado ou publicação. Regras de leitura do Claude têm alcance limitado. Guarde segredos e perfis pessoais fora da pasta acessível às ferramentas. Guarde as chaves de serviços no ambiente apropriado do próprio criador. Nunca cole chaves no chat, roteiro, histórico de comandos ou Git. [Configurações por escopo](https://code.claude.com/docs/en/settings)
