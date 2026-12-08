# ⚖️ Licenciamento múltiplo e respeito à autoria

> Estado: inventário preliminar. A licença MIT vigente e os avisos individuais permanecem intactos. A minuta anti-revenda não está em vigor.

## O que já existe

Na revisão `2afbc2ffea2bb2a8feb3a797965443089efad8d6`, o [manifesto](../recursos/atribuicoes-skills.json) registra 105 skills: 80 MIT, 7 Apache-2.0 e 18 com aviso permissivo próprio. As origens declaradas são 69 Kanex, 15 Scenario Labs, 7 antfu, 4 Obsidian, 4 HyperFrames, 3 Anthropic, 2 Superpowers e 1 Rossark. São metadados, não uma certificação de titularidade ou auditoria individual. A árvore Git consultada nessa revisão não estava truncada: 692 arquivos; os 105 caminhos de aviso de licença declarados no manifesto estavam presentes (105/105). Este teste comprova presença, não validade, conteúdo ou autorização de cada aviso. Recalcular após a reconstrução.

## Conferência em 8 de dezembro de 2026

Na base `40d34ae`, conferimos que os 105 manifestos e avisos apontados no catálogo existiam. Os avisos das 35 skills com URL e revisão fixada coincidiram com o texto na origem, desconsiderando diferenças de espaços e quebras de linha. A conferência cobre o aviso. A procedência dos arquivos auxiliares, imagens e dependências precisa de evidência própria.

O aviso da skill Rossark identifica `rossark0`. A revisão de origem ainda precisa ser vinculada ao acervo local. A coletânea Finn × Blender MCP continua como referência de estudo. Sua licença geral e a dos ativos anexados seguem sem confirmação. Consulte a [prova de Blender](35-prova-blender.md).

## Arquitetura recomendada

| Material | Tratamento |
|---|---|
| Núcleo original elegível | Futura licença própria, após revisão e confirmação de direitos |
| Skills de terceiros | Preservar licença, copyright, NOTICE e demais condições originais |
| Skills próprias | Aviso individual; verificar titularidade e histórico antes de qualquer mudança |
| Contribuições comunitárias | Termos explícitos aceitos pelo autor; não presumir cessão |
| Modelos, pesos, assets | Licença de cada variante e direitos dos resultados |
| Origem ou direitos não confirmados | Quarentena; somente referência quando apropriado |

Usar licença por componente, não oferecer MIT OU licença restritiva para o mesmo material se o objetivo é restringir revenda. Não impor novas restrições a componentes alheios ou revogar permissões válidas de versões antigas. Preservar créditos e links para os autores, inclusive em futuras páginas do portal.

## Portão de entrada de cada skill

Antes de distribuir uma skill, registrar caminho, titular, origem, revisão exata, licença SPDX (ou LicenseRef quando apropriado), arquivo de aviso, modificações, dependências, hash e evidência de permissão. Ler os termos reais e verificar arquivos adicionais, fontes, exemplos e imagens. Um repositório público não é autorização automática de redistribuição. Não inventar licença para material sem aviso. Se houver incerteza, bloquear nova distribuição até esclarecimento; não excluir arquivos existentes silenciosamente.

Manter estados: descoberto, origem confirmada, licença revisada, distribuição autorizada, testado. Licença revisada não implica teste técnico. Agradecer autores sem sugerir parceria ou endosso.

## Transição

1. Inventariar toda a árvore após integração da reconstrução, incluindo recursos novos e dependências.
2. Conferir avisos nas revisões de origem e direitos de cada titular; revisar compatibilidade de material misto.
3. Implementar manifesto por arquivo/componente, textos efetivos em LICENSES/ e cabeçalhos SPDX ou REUSE.toml. Para futura licença própria, considerar LicenseRef-Kanex-Snowball-1.0 (não significa aprovação SPDX/OSI).
4. Revisar a [minuta](../PROPOSTA-LICENCA.md) com profissional jurídico, incluindo direitos anteriores, exceções, doações voluntárias e contribuições futuras.
5. Somente após autorização de Kanex e dos demais titulares pertinentes, publicar a licença definitiva, revisão de vigência e avisos de distribuição. Executar verificação REUSE e testes de empacotamento; não alegar conformidade antes dos testes.

A restrição anti-revenda não deve ser anunciada como open source no sentido da OSI. Não restringe fatos, ideias ou desenvolvimento independente. Este plano não muda direitos atuais.

Referências: [REUSE](https://reuse.software/spec/) · [SPDX](https://spdx.org/licenses/) · [OSI](https://opensource.org/osd) · [Licenças atuais](../LICENCAS.md).
