# Checklist de segurança do mantenedor

Estado inicial: não verificado. Marque itens somente após confirmar a configuração e, quando possível, testar acesso efetivo. Não publique detalhes privados, códigos de recuperação ou chaves.

- [ ] Conta @Kanexxxxx protegida por autenticação multifator, preferencialmente passkey ou chave física; recuperação guardada offline e e-mail protegido.
- [ ] Revisar colaboradores, GitHub Apps, OAuth, tokens e chaves SSH; remover privilégios desnecessários e usar expiração.
- [ ] Em Settings > Rules / Rulesets ou Branches, impedir force push e exclusão de main; configurar atualização e merge exclusivos do fundador conforme recursos disponíveis. Verificar exceções, bypass e identidade efetiva.
- [ ] Testar que contribuidores e bots não conseguem publicar ou fazer merge; preservar caminho seguro para PRs do próprio mantenedor (não simular segunda aprovação).
- [ ] Desativar auto-merge e conferir permissões de GitHub Actions; padrão somente leitura quando viável.
- [ ] Exigir verificações independentes pertinentes e proteger arquivos de workflow, CODEOWNERS, licenças e instaladores.
- [ ] Restringir aprovação e execução de workflows de forks; não executar código externo com segredos ou runners pessoais.
- [ ] Habilitar detecção de segredos, push protection, alertas de dependências e análise de código conforme disponibilidade e custos; verificar falsos positivos.
- [ ] Habilitar comunicação privada de vulnerabilidades: Settings > Code security (ou Advanced Security conforme interface) > Private vulnerability reporting; conferir a aba Security sem divulgar falhas.
- [ ] Restringir releases e tags oficiais; verificar integridade das versões publicadas.
- [ ] Manter backup independente de Git, metadados relevantes e configurações; testar restauração.
- [ ] Simular incidente, revogação de token e reversão de componente comprometido.
- [ ] Separar credenciais de administração daquelas usadas por agentes de avaliação.

Não aplique configuração que possa bloquear o fundador sem revisar plano de recuperação. CODEOWNERS sozinho não impõe aprovação. A disponibilidade depende do tipo de repositório e plano. Referência: https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository .
