---
name: aws-operacao-assistida
description: Tarefas de operação na AWS que costumam travar quem não é especialista — montar aplicação com blocos prontos de infraestrutura, criar pipeline do EC2 Image Builder para uma AMI própria, apontar domínio do Route 53 para o CloudFront, e usar um agente de DevOps da AWS para investigar incidentes, conversar sobre a conta e coordenar vários espaços. Use quando a pessoa precisar operar ou investigar algo na AWS.
---

# Operação assistida na AWS

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que algumas skills de AWS sem licença conhecida
faziam (veja `recursos/acervo-referencias.json`). O catálogo já tem muitas skills oficiais de AWS com licença
aberta (`snowball search aws`); use esta quando nenhuma delas cobrir o caso.

## 0. Antes de tudo

- Confirme **qual conta e qual região** (`aws sts get-caller-identity`, `aws configure get region`).
  Operar na conta errada é o erro mais caro que existe.
- Use um perfil com permissão mínima; nunca a chave do usuário raiz. Credenciais ficam em `~/.aws/`, não na conversa.
- Ligue um **AWS Budget** com alerta por e-mail antes de criar recursos.
- Prefira infraestrutura como código (CDK, CloudFormation, Terraform) a cliques no console: dá para revisar e desfazer.

## 1. Aplicação com blocos prontos

Quando a pessoa quer "um site com login e banco" sem desenhar arquitetura:
- Amplify Gen 2 (front + autenticação + dados) para apps web e mobile;
- construções de alto nível do CDK (padrões como `ApplicationLoadBalancedFargateService`) para um serviço em contêiner;
- Lambda + API Gateway + DynamoDB para API simples e barata.
Mostre o que será criado (`cdk diff`) antes de `cdk deploy`.

## 2. AMI própria com EC2 Image Builder

1. **Receita**: imagem base (Amazon Linux ou Ubuntu atual) + componentes (instalar pacotes, endurecer, configurar agente).
2. **Configuração de infraestrutura**: tipo de instância para o build, papel IAM com `EC2InstanceProfileForImageBuilder`
   e `AmazonSSMManagedInstanceCore`, sub-rede com saída para a internet ou endpoints.
3. **Distribuição**: regiões e contas que recebem a AMI.
4. **Pipeline**: junta os três, com agendamento (por exemplo, semanal para pegar correções) e testes.
Rode uma vez manualmente e lance uma instância da AMI para conferir antes de agendar.

## 3. Domínio no Route 53 apontando para o CloudFront

1. Certificado no **ACM em us-east-1** (exigência do CloudFront), validado por DNS.
2. Na distribuição: adicione o domínio em "Alternate domain names" e escolha o certificado.
3. No Route 53: registro **A** e **AAAA** do tipo **Alias** apontando para a distribuição (não CNAME na raiz).
4. Se o domínio está registrado fora, troque os nameservers no registrador para os da zona do Route 53.
5. Teste `https://` com e sem `www`; espere a propagação.

## 4. Investigar incidentes com um agente de DevOps

Quando a conta tem o agente de DevOps da AWS (ou outro agente com acesso de leitura) configurado:
- **Configurar**: conecte o agente aos espaços de trabalho e fontes (CloudWatch, CloudTrail, repositório, ferramenta
  de chamados) com permissão **somente leitura**. Teste a conexão com uma pergunta simples.
- **Investigar**: descreva o sintoma com horário e serviço ("erros 5xx na API desde 14h10"), peça linha do tempo,
  mudanças recentes (deploys, alterações de configuração) e hipótese de causa raiz com evidências.
- **Conversar**: perguntas sobre a conta ("quais Lambdas estão com erro acima de 1%?") — confira a resposta com a fonte.
- **Vários espaços**: quando há várias contas ou times, centralize a pergunta e peça que o agente diga de que espaço veio cada evidência.
- Ação corretiva (rollback, escalar, reiniciar) é decisão humana. O agente sugere; a pessoa aprova e executa.

Sem agente, o mesmo roteiro manual: CloudWatch (métricas e logs no horário), CloudTrail (quem mudou o quê),
histórico de deploy, e uma frase de causa provável antes de mexer em qualquer coisa.
