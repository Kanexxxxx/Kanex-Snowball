# Alternativas de Declaração de Autoria e Contribuição (DCO vs CLA)

**Estado:** Material informativo para decisão do fundador (`@Kanexxxxx`). Não adota automaticamente instrumento jurídico definitivo sem revisão jurídica e aprovação expressa do fundador.

## Por que precisamos de declaração de autoria?
Para proteger o Kanex Snowball e seus usuários contra incorporação acidental de código proprietário, cursos fechados ou materiais de terceiros sem permissão.

## Comparação das alternativas

| Mecanismo | Como funciona | Prós para o Snowball | Limitações / Atenção |
|---|---|---|---|
| **DCO (Developer Certificate of Origin)** | O contribuidor declara (ex.: `Signed-off-by:` no commit ou checkbox no formulário) que escreveu o material ou tem direito de enviá-lo sob a licença vigente do projeto. | Muito simples para iniciantes e desenvolvedores; amplamente adotado no ecossistema open source; não exige cadastro jurídico pesado. | Concede direitos sob a licença vigente na data do envio; se o projeto mudar para uma licença restritiva no futuro (`PROPOSTA-LICENCA.md`), contribuições anteriores sob MIT continuam sob MIT salvo acordo específico. |
| **CLA (Contributor License Agreement)** | O contribuidor assina um termo permitindo ao mantenedor relicenciar ou distribuir a contribuição sob a licença atual e futuras licenças oficiais do Snowball (mantendo crédito e gratuidade). | Necessário caso o fundador queira unificar contribuições futuras sob a futura licença *source-available* anti-revenda (`PROPOSTA-LICENCA.md`). | Exige redação jurídica profissional e gera mais fricção para contribuidores casuais. |
| **Modelo Híbrido (Recomendado para avaliação jurídica)** | DCO leve para correções e documentação MIT + termo de autorização explícito quando a licença *source-available* versão 1.0 entrar em vigor após revisão jurídica. | Equilibra facilidade de entrada hoje com segurança jurídica para a transição planejada. | Requer separação clara por componente/diretório (ver `docs/legal/licenciamento-multiplo.md`). |

## Regras invariáveis em qualquer modelo
1. Nenhuma contribuição gera automaticamente direito a remuneração, participação societária ou poder administrativo.
2. Materiais de empresas privadas, cursos pagos ou terceiros sem permissão são recusados.
3. Atribuições e licenças obrigatórias de terceiros são preservadas.
