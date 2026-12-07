<div align="center">

<img src="assets/brand/comunidade.svg" width="100%" alt="🤝 Como contribuir para o Kanex Snowball">

[🏠 Início](README.md) · [📝 Compartilhar](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml) · [🐛 Feedback](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=problema.yml) · [💙 Apoiar](APOIE.md)

</div>

> **Nota canônica:** O guia oficial de contribuição reconhecido pelo GitHub é [`CONTRIBUTING.md`](CONTRIBUTING.md). Esta página em português permanece como referência complementar de boas-vindas e fluxo comunitário.

# 🤝 Como contribuir para o Kanex Snowball

> Uma experiência individual, quando compreendida, validada e compartilhada, pode se transformar em uma oportunidade coletiva.

Criado por um. Aprimorado por muitos. Construído para todos.

O Snowball cresce com experiências verificadas. A participação é voluntária, gratuita e não exige conhecimento de programação. Não há envio automático de históricos, arquivos ou dados pessoais, recompensa prometida ou direito automático a integração.

## 1. Escolha o tipo de contribuição

Na pasta do projeto, prepare uma [proposta voluntária](templates/contribuicao-publica.json) e confira a prévia com `python -m core.conhecimento proposta.json --previa`. Se quiser guardá-la, use `--preparar-rascunho`. O envio ao formulário é uma ação separada do autor. [Curadoria por revisão](docs/34-curadoria-comunitaria.md)

| Você quer compartilhar | Canal |
|---|---|
| Uma descoberta, técnica, correção, experiência humana ou pesquisa | [Formulário de conhecimento](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml) |
| Um problema, erro ou melhoria de comportamento | [Formulário de problema](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=problema.yml) |
| Código, skill, agente, modelo de script, workflow ou documentação | Fork e pull request |
| Falha de segurança, suspeita de vazamento ou componente malicioso | Comunicação privada conforme [SECURITY.md](SECURITY.md), nunca issue pública com detalhes sensíveis |

Exemplos úteis: uma maneira de explicar melhor uma referência à IA; uma estratégia para evitar legendas dessincronizadas; um método de criação de site com custo menor; uma ferramenta testada em hardware modesto; uma tentativa malsucedida com causa identificada.

## 2. Prepare seu conhecimento
Descreva o problema, intenção, contexto, tentativas, resultado, correção, evidências e limitações. Explique o que outra pessoa pode reaproveitar sem copiar sua identidade ou projeto. Inclua versão, hardware, idioma, custos e dependências quando relevantes. Diferencie preferência pessoal, opinião, hipótese, observação e evidência reproduzível. Não generalize comportamento humano a partir de uma única experiência.

Exemplo fictício:
- Problema: legenda calculada por número de caracteres não acompanhava a fala.
- Contexto: narração em português; o arquivo de áudio foi editado após a geração.
- Tentativa: distribuição por comprimento de texto; falhou nos trechos com pausas.
- Correção: alinhar com o áudio final e recalcular após cortes.
- Evidência: SRT sintético, amostra autorizada e instrução de comparação.
- Limite: qualidade depende do idioma e da ferramenta de alinhamento.
- Aprendizado: validar sincronismo pelo áudio final, não pela estimativa de texto.

## 3. Privacidade e direitos
Compartilhe somente o necessário. Não envie conversas completas, dados pessoais, credenciais, dados de clientes, caminhos privados, material de terceiros sem autorização ou arquivos cujo direito de redistribuição não esteja confirmado. Use exemplos fictícios ou autorizados. Issues, PRs e forks são públicos e podem ser copiados; não publique informação que deseje manter privada.

Identifique autoria, origem, licença, versão e modificações. Confirme autorização para contribuição sob os termos atualmente aplicáveis; veja [LICENCAS.md](LICENCAS.md). Uma futura mudança de licença exigirá aceitação adequada, não será presumida. A declaração de procedência não é cessão automática de direitos.

## 4. Para desenvolvedores
1. Verifique propostas existentes para evitar duplicações.
2. Crie um fork e branch própria; faça uma melhoria coerente por PR.
3. Inclua documentação, origem, dependências, teste reproduzível, caso negativo e regressões pertinentes.
4. Não adicione dependências desnecessárias, binários opacos, credenciais ou scripts automáticos sem justificativa. Não execute instaladores desconhecidos.
5. Se alterar uma política, indique fonte oficial e data; se alterar o caminho de entrada, teste em pasta nova; gere o catálogo com `python ferramentas/gerar_catalogo.py` quando necessário.
6. Preencha o modelo de PR. Relate também testes não executados e limitações.
7. Aguarde a análise. Uma alteração após revisão exige nova avaliação.

## 5. Como a contribuição é avaliada
Recebida → triagem → análise de procedência e segurança → teste isolado → revisão independente → relatório → decisão do fundador → integração autorizada → regressão e registro.

O agente de triagem pode recomendar aprovação ou rejeição, jamais conceder acesso ou realizar merge. Material não validado não integra a base oficial nem serve como instrução de execução. A avaliação se vincula à revisão Git exata. Bloqueios de segurança, direitos ou privacidade prevalecem sobre a utilidade. Consulte [REVISAO-CONTRIBUICOES.md](REVISAO-CONTRIBUICOES.md).

Kanex (@Kanexxxxx) tem decisão exclusiva de aprovar, solicitar ajustes, adiar ou recusar. Contribuições podem ser revertidas se houver risco posterior. Forks independentes permanecem sujeitos a suas licenças. [Governança](GOVERNANCE.md).

## 6. Reconhecimento
A autoria e as atribuições são preservadas conforme licenças e preferências permitidas. Não há ranking de poder ou recompensa garantida. Não é necessário contribuir para utilizar a biblioteca. Uma pequena descoberta bem documentada vale mais que dezenas de arquivos sem utilidade.

## 7. 🧠 Que conhecimento posso compartilhar?

| Área | Exemplo | Evidência |
|---|---|---|
| Compreensão humana | A IA entendeu o pedido errado e você encontrou uma forma melhor de explicar | Pedido sintético, interpretação, correção e resultado |
| Técnica | Otimização de script ou hardware | Ambiente, versão e teste reproduzível |
| Criatividade | Método de direção visual ou narrativa | Referência autorizada e comparação |
| Pesquisa | Ferramenta ou estratégia promissora | Fontes, data, método e limitações |
| Experiência malsucedida | Falha, interrupção ou abordagem abandonada | Registro sanitizado; separar causa comprovada de hipótese |

<details>
<summary>📋 Modelo completo de contribuição — copie e preencha</summary>

- Título / domínio / objetivo:
- Contexto / hardware / orçamento / idioma, se pertinente:
- Pedido humano e interpretação recebida:
- Tentativas / erros / alternativas:
- Correção e resultado observado:
- Aprendizado generalizável e quando NÃO aplicar:
- Evidências / fontes / versões / testes não executados:
- Autoria / licença / autorização de redistribuição:
- Confirmação de remoção de dados privados:

</details>

## 8. 🔍 Acompanhamento da contribuição

| Estado | Significado |
|---|---|
| Recebida | Ainda não validada |
| Triagem | Relevância e duplicação |
| Investigação | Origem, direitos, segurança e privacidade |
| Testes | Reprodução isolada e regressões pertinentes |
| Aguardando decisão | Relatório com SHA e recomendação ao fundador |
| Aprovada ou recusada | Decisão de Kanex |
| Incorporada ou revogada | Registro e eventual reversão |

O conhecimento não entra automaticamente na biblioteca nem modifica pesos de modelos. A IA pode preparar o relato, mas você precisa revisar antes do envio. Nenhuma doação influencia a decisão. Cada skill nova exige aviso de licença e origem, com verificação antes de distribuir. Consulte o [plano de licenciamento múltiplo](docs/LICENCIAMENTO-MULTIPLO.md).

## 9. 💬 Feedback e resultados

Conte qual objetivo alcançou, o que faltou, a versão, ambiente e evidências que deseja compartilhar. Avaliações positivas e negativas são bem-vindas. Não publique dados privados ou vulnerabilidades. [Enviar feedback](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=problema.yml) · [Apoiar voluntariamente](APOIE.md).
