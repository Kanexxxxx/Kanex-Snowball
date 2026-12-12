---
name: integracao-aws
description: Abrir e usar uma conta AWS com segurança e sem susto na fatura (conta raiz com MFA, usuário próprio, alerta de gastos, região, chaves fora do código) e escolher o serviço certo para hospedar site, API, arquivos ou e-mail.
---

# AWS sem susto

> A AWS é poderosa e cobra por tudo o que fica ligado. O erro mais caro de iniciante é esquecer algo ligado
> ou vazar uma chave. Esta skill põe a proteção **antes** da primeira coisa útil.
> Preços e regras do nível gratuito mudam: confira em https://aws.amazon.com/free

## 1. Pergunte antes

1. **"O que você quer colocar no ar?"**
   - Site estático (HTML, React compilado) → talvez GitHub Pages, Netlify ou Cloudflare Pages resolvam de graça, sem cartão. Ofereça isso primeiro.
   - API ou back-end pequeno → Lightsail (preço fixo) ou Lambda.
   - Arquivos (fotos, vídeos, backup) → S3.
   - E-mail transacional → SES.
   - Modelo de IA → Bedrock (cobra por uso).
2. **"Você tem cartão de crédito internacional (ou com compras online liberadas)?"** A AWS exige um.
3. **"Qual é o máximo que você aceita gastar por mês?"** Esse valor vira o alerta da Etapa C.

## 2. O que a pessoa precisa ter

| Item | Observação |
|---|---|
| E-mail exclusivo para a conta | vira o login da conta raiz; use um que você controle por muitos anos |
| Celular | verificação por SMS ou ligação |
| Cartão de crédito | cobrança em dólar, com IOF |
| App autenticador (Google Authenticator, Aegis, Bitwarden) | para o MFA |
| CPF ou CNPJ | no cadastro de faturamento brasileiro |

## 3. Passo a passo seguro

### Etapa A — Criar a conta
1. https://aws.amazon.com → **Criar uma conta da AWS**.
2. Tipo **Pessoal** ou **Profissional** (com CNPJ). Plano de suporte: **Básico (gratuito)**.
3. Confirme o cartão. Aparece uma cobrança pequena de verificação, que é estornada.

### Etapa B — Trancar a conta raiz (não pule)
1. Entre como raiz → canto superior direito → **Credenciais de segurança** → **Atribuir MFA** (autenticador).
2. **Nunca crie chaves de acesso para a conta raiz.**
3. Guarde o e-mail e a senha da raiz num gerenciador de senhas e não use mais essa conta no dia a dia.

### Etapa C — Alerta de gastos (antes de qualquer serviço)
1. **Billing and Cost Management → Budgets → Create budget → Monthly cost budget**.
2. Valor = o máximo que a pessoa disse (pode ser US$ 5). Alertas em 50%, 80% e 100%, com o e-mail dela.
3. Ative também o **Cost Anomaly Detection**.
- Um budget **avisa**, não desliga nada. Explique isso à pessoa.

### Etapa D — Seu usuário de trabalho
1. **IAM Identity Center** → ativar → criar usuário com o e-mail da pessoa → grupo com permissão adequada.
   - Para aprender: `PowerUserAccess`. Para produção, só as permissões necessárias.
2. No terminal: `aws configure sso` (instale antes a AWS CLI v2 pelo site oficial).
3. Faça login com `aws sso login`. As credenciais são temporárias e somem sozinhas.
- Se precisar mesmo de chave fixa (um servidor fora da AWS, por exemplo), crie um usuário IAM com permissão mínima, só para aquilo, e guarde a chave no gerenciador de segredos do servidor.

### Etapa E — Região
- **us-east-1 (Virgínia)**: mais barata e com todos os serviços. Boa para começar.
- **sa-east-1 (São Paulo)**: menor latência no Brasil, preço maior. Use se a velocidade para o usuário brasileiro importa (loja, jogo online) ou se há exigência de dados no Brasil.
- Crie tudo na mesma região e anote qual é em `PASSAGEM.md`. Recurso esquecido em outra região continua cobrando.

## 4. Qual serviço usar

| Necessidade | Serviço | Custo típico para começar | Cuidado |
|---|---|---|---|
| VPS simples com preço fixo | **Lightsail** | plano mensal fixo e baixo | é o mais previsível para iniciantes |
| API que roda só quando chamada | **Lambda + API Gateway** | perto de zero com pouco uso | limite de tempo por execução |
| Arquivos e imagens | **S3** | centavos por GB | **bloqueio de acesso público ligado**; libere só via CloudFront |
| Site com HTTPS e CDN | **S3 + CloudFront** | baixo | transferência de dados é cobrada |
| Banco Postgres ou MySQL | **RDS** ou **Lightsail Database** | o RDS pode ficar caro rápido | **desligue instâncias de teste** |
| E-mail transacional | **SES** | muito barato | começa em sandbox; peça a saída com descrição do uso |
| IA (Claude, Llama e outros) | **Bedrock** | por token | ative só os modelos que vai usar |
| Servidor completo | **EC2** | varia muito | IP público, discos e snapshots também cobram |

## 5. Chaves e segredos
- Nunca coloque `AWS_ACCESS_KEY_ID` no código, no Git, no chat ou em print.
- Rode o Gitleaks antes de publicar o repositório.
- **Se uma chave vazar:** IAM → desative e apague a chave na hora, depois confira o CloudTrail e a fatura. Robôs varrem o GitHub e criam máquinas para minerar criptomoeda em minutos.

## 6. Desligar o que não usa
Ao fim de cada teste, confira em **Billing → Bills** e no **Tag Editor**, em todas as regiões:
- instâncias EC2, RDS e Lightsail ligadas;
- discos (EBS) e snapshots soltos;
- IPs elásticos sem uso, que são cobrados;
- NAT Gateway, que é caro e costuma ser esquecido.

## 7. Erros comuns

| Sintoma | Causa | O que fazer |
|---|---|---|
| `AccessDenied` | o usuário não tem a permissão | adicione só a permissão que falta, não `AdministratorAccess` |
| Site no S3 dá 403 | bloqueio público (correto) sem CloudFront | sirva via CloudFront com OAC |
| Conta suspensa | pagamento recusado | atualize o cartão no Billing |
| E-mail do SES não sai | conta em sandbox | peça acesso de produção com descrição do uso e da política anti-spam |
| Fatura inesperada | recurso esquecido ou em outra região | Cost Explorer agrupado por serviço e região |

## 8. Entrega mínima verificável
1. MFA ativo na raiz (print da tela sem dados sensíveis, ou a confirmação da pessoa).
2. Budget criado, com o e-mail de alerta.
3. `aws sts get-caller-identity` funcionando com o usuário SSO, e não com a raiz.
4. O primeiro recurso útil no ar, com tag `projeto=<nome>`.
5. `PASSAGEM.md` com a região, os serviços ativos e o custo estimado por mês.
