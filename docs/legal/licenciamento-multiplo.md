# ⚖️ Licenciamento múltiplo e respeito à autoria

> Desde a versão seguinte à v2.2.0, o material original do Kanex está sob MIT com Commons Clause (sem revenda). Os avisos de terceiros permanecem intactos.

## O que já existe

O manifesto registra 868 skills: 100 do Kanex sob MIT com Commons Clause e, das trazidas de fora, 538 MIT, 229 Apache-2.0 e uma CC-BY-SA-4.0 (que exige crédito e a mesma licença em obras derivadas dela). São 100 skills do próprio Snowball e 768 trazidas de outros projetos, cada uma com o `LICENSE` da origem na pasta. [Atribuições por skill](../../recursos/atribuicoes-skills.json)

Em 13 de dezembro de 2026 entraram 722 skills do acervo do fundador, copiadas da revisão fixada de cada origem ([lista com links](../../skills/ORIGENS-ACERVO.md)). As 211 encontradas sem licença aberta ou sem origem confirmada **não foram copiadas**: estão só citadas, com o lugar onde foram achadas, em [recursos/acervo-referencias.json](../../recursos/acervo-referencias.json), e o kit tem skills próprias, escritas do zero a partir apenas do propósito, que fazem o mesmo trabalho.

Em 16 de dezembro de 2026, uma conferência do acervo inteiro (969 nomes únicos em 1.763 arquivos) achou seis skills de licença aberta que tinham ficado de fora: quatro de voz da ElevenLabs (MIT), `json-canvas` do Obsidian (MIT) e `caveman`, de Julius Brussee (Apache-2.0, com o `NOTICE` da origem). Entraram do mesmo jeito, da revisão fixada. Outras seis eram etapas internas de pacotes já catalogados (Azure e Dreamina) e foram acrescentadas às referências, o que leva a lista a 217.

Na mesma noite, a conferência de duplicidades tirou três skills que repetiam outra (`ecc-council`, cópia idêntica de `council`, e dois atalhos antigos da Prisma) e trouxe `prisma-orm-setup` (MIT), a skill para a qual um dos atalhos apontava. Os três nomes e duas skills de produto achadas só por coincidência de nome (`automation`, do Google Antigravity, e `setup`, do AWS DevOps Agent) foram para as referências, que passam a 222. Cinco skills tiveram o campo `name` do cabeçalho trocado pelo nome da pasta, para não colidir com outra; a alteração está anotada em [ORIGENS-ACERVO.md](../../skills/ORIGENS-ACERVO.md) e, na de licença Apache-2.0, num `ALTERACOES.md` dentro da pasta, como a licença pede.

## Conferência em 8 de dezembro de 2026

Comparamos 303 arquivos das 36 skills importadas, incluindo referências, scripts e demonstrações em código. Na revisão `ba3c8d8`, 199 arquivos eram idênticos no caminho de origem, 35 eram avisos idênticos copiados de outro caminho na origem e os 69 restantes tinham caminho localizado com diferenças. Destas, 51 se limitavam a espaços e quebras de linha. As 18 diferenças textuais incluíam links fixados, exemplos sanitizados e o hash de integridade do visualizador p5.js. [Revisões e alterações das importações](../../skills/ORIGENS.md)

A revisão `9b20964e32f07f8ac7e2948cd175746fa4a7712f` de Rossark corresponde a 17 dos 18 arquivos distribuídos, incluindo licença, código e documentos. O README foi adaptado para apontar para as mídias na origem. A coletânea Finn × Blender MCP é referência de estudo, com licença geral e termos dos ativos ainda sem confirmação. [Rossark na revisão conferida](https://github.com/rossark0/rossark-motion-skill/tree/9b20964e32f07f8ac7e2948cd175746fa4a7712f) · [Prova de Blender](../guias/blender.md)

Os hashes desatualizados dos manifestos foram corrigidos. `python ferramentas/gerar_catalogo.py` confere se cada skill tem registro e aviso e se o SHA-256 do `SKILL.md` com quebras de linha LF corresponde aos dois índices usados pelo catálogo. Os avisos Apache foram preservados, e as cópias modificadas receberam indicação no próprio arquivo.

## Outros insumos

| Insumo | Evidência e escopo |
|---|---|
| Dobra em K e sequência da ponte | Os SVGs e a imagem-fonte foram produzidos para o Snowball na recuperação. A imagem da ponte foi gerada com ImageGen. O render usa a imagem-fonte e o script FFmpeg versionados. [Fontes da marca](../../assets/brand) · [Script de render](../../ferramentas/render_ponte.py) |
| Rastro, animação e banner | Os SVGs da Rastro são gerados por `assets/brand/gerar_marca.py`. A animação e o banner são geometria desenhada em `ferramentas/animacao-marca/cena.html` e renderizada por `gerar.mjs` (Playwright e FFmpeg); o único elemento de terceiros é a fonte Unbounded do título. [Fontes da marca](../../assets/brand) · [Cena](../../ferramentas/animacao-marca/cena.html) |
| Mídias legadas do portal | A introdução no Git está em `eb6c5db`, que descreve a produção 3D no Blender. A trajetória das mídias pode ser consultada no Git. O commit, por si só, não declara titularidade de insumos eventualmente incorporados. [Composição visual](../historico/37-diario-reconstrucao-portal.md) |
| Fontes do portal e da marca | Unbounded (© 2022 The Unbounded Project Authors, OFL 1.1) é a fonte dos títulos, do nome na animação e do banner. O arquivo completo está em `assets/fonts/Unbounded-variavel.ttf` e um recorte só com os caracteres do português em `site/fonts/unbounded.woff2`, cada um com o `OFL-Unbounded.txt` ao lado; o nome da fonte não foi mudado, e o recorte é permitido pela licença. Atkinson Hyperlegible (© 2020 Braille Institute of America) e JetBrains Mono (© 2020 The JetBrains Mono Project Authors), ambas OFL 1.1, ficam em `site/fonts/` só com os caracteres latinos (recortes do pacote Fontsource), cada uma com a licença ao lado (`OFL-Atkinson-Hyperlegible.txt`, `OFL-JetBrains-Mono.txt`); os nomes não foram mudados. [Unbounded](https://github.com/googlefonts/unbounded) · [Atkinson Hyperlegible](https://github.com/google/fonts/blob/main/ofl/atkinsonhyperlegible/OFL.txt) · [JetBrains Mono](https://github.com/google/fonts/blob/main/ofl/jetbrainsmono/OFL.txt) |
| p5.js 1.7.0 | O visualizador algorithmic-art carrega a biblioteca no CDN com integridade SHA-384. A licença da biblioteca é própria. [Licença do p5.js](https://github.com/processing/p5.js/blob/v1.7.0/license.txt) |
| Modelos, pesos e vozes | O repositório mantém fichas e referências. Antes de baixar ou redistribuir, confira licença do código, pesos, voz, saída e avisos de cada variante. [Guia de modelos](../../models/README.md) |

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

1. Vincular cada proposta de relicenciamento aos caminhos e revisões efetivamente cobertos. Confirmar a titularidade dos materiais próprios e os direitos de insumos incorporados.
2. Conferir avisos nas revisões de origem e direitos de cada titular; revisar compatibilidade de material misto.
3. Implementar manifesto por arquivo/componente, textos efetivos em LICENSES/ e cabeçalhos SPDX ou REUSE.toml. Para futura licença própria, considerar LicenseRef-Kanex-Snowball-1.0 (não significa aprovação SPDX/OSI).
4. Revisar a minuta com profissional jurídico, incluindo direitos anteriores, exceções e contribuições futuras. [Minuta de licença](proposta-de-licenca.md)
5. Somente após autorização de Kanex e dos demais titulares pertinentes, publicar a licença definitiva, revisão de vigência e avisos de distribuição. Executar verificação REUSE e testes de empacotamento; não alegar conformidade antes dos testes.

A restrição anti-revenda não deve ser anunciada como open source no sentido da OSI. Não restringe fatos, ideias ou desenvolvimento independente. Este plano não muda direitos atuais.

Referências: [REUSE](https://reuse.software/spec/) · [SPDX](https://spdx.org/licenses/) · [OSI](https://opensource.org/osd) · [Licenças atuais](licencas.md).
