# Curadoria comunitária do Kanex Snowball

Este procedimento aplica a [governança oficial](governanca.md). **Kanex é o fundador e o único responsável pela governança.** A participação é voluntária e cada proposta permanece em revisão até a decisão do fundador.

1. Um projeto pode registrar aprendizagens em sua própria pasta privada. Use o [modelo](../../templates/aprendizagem-privada.json) e `python -m core.conhecimento caminho/proposta.json` depois de obter o consentimento da pessoa.
2. Antes de propor um caso público, extraia o problema, a tentativa, o resultado e a correção. Reproduza com dados sintéticos quando o original pertence a alguém ou inclui mídias privadas.
3. A curadoria registra origem, direitos, escopo, limitação e teste. O material bruto fica no ambiente autorizado. Os índices públicos levam só a versão permitida.
4. O fundador decide sobre distribuição e permissões. O histórico Git documenta o que foi aceito. O diário local não faz transferência de arquivos nem altera a biblioteca de outros usuários.

O pacote `curadoria-comunitaria` separa três responsabilidades. A avaliação confirma consentimento e utilidade. A auditoria examina dados, direitos e comportamento de código. A curadoria reduz a proposta ao aprendizado reproduzível e aponta divergências. Cada parecer deve identificar a proposta avaliada e seu resultado. O fundador recebe os três pareceres e decide se a contribuição passa a integrar uma revisão pública.

`ferramentas/avaliar_contribuicao.py` gera triagem consultiva e digest SHA-256. Para registrar uma decisão, o módulo de quarentena confere um comentário público de Kanex no PR oficial. A linha de decisão segue o formato `snowball aprovar SHA_DO_PR SHA256_DO_CONTEUDO`. O registro de incorporação também confere que o merge foi realizado por Kanex. Mudança de SHA exige nova avaliação. Uma proposta continua fora do carregamento de conhecimento enquanto estiver armazenada na quarentena.

O catálogo oficial fica em `knowledge/indice.json`. Use `python -m core.memoria "termo" --limite 3` para obter poucos resultados do índice revisado. A distribuição é versionada pelo histórico Git.

```text
python -m security.quarentena receber proposta-revisada.json
python -m security.quarentena avaliar ID
python -m security.quarentena situacao ID
```

O comando de avaliação registra a triagem. O parecer especializado considera o diff, os testes, o contexto e as limitações da proposta. A decisão autenticada e o registro do merge podem ser conferidos com `python -m security.quarentena decidir --help` e `python -m security.quarentena incorporacao --help`.

Para conferir arquivos da proposta, use uma cópia isolada daquela revisão e informe os caminhos relativos. O parecer registra o SHA-256 dos bytes que foram inspecionados. Binários, arquivos grandes e caminhos sem inspeção exigem avaliação adequada ao formato.

```text
python ferramentas/avaliar_contribuicao.py proposta.json --raiz-revisao revisao-isolada --arquivos skills/minha-skill/SKILL.md
```

O catálogo inicial reúne aprendizados de vídeo, animação, voz local, checkout e jogos. [Registros de conhecimento](../../knowledge/catalogo.json) · [Como contribuir](../../CONTRIBUTING.md)
