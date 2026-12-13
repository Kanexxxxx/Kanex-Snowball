---
name: azure-sem-susto
description: Levar uma aplicação para a Microsoft Azure e cuidar dela sem surpresa na fatura — preparar e validar o projeto (azd, Bicep), publicar em App Service, Container Apps ou AKS, implantar modelos do Azure OpenAI/Foundry com cota e região certas, ajuste fino, consultar recursos, custo, cotas, diagnóstico, confiabilidade, conformidade, armazenamento, Kusto e migração de outra nuvem. Use quando a pessoa usa ou quer usar Azure.
---

# Azure sem susto

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que um conjunto de skills de Azure distribuído
sob termos de produto fazia (veja `recursos/acervo-referencias.json`). Os nomes de SKU, regiões e modelos mudam;
confirme sempre em https://learn.microsoft.com/azure e com `az` na conta da pessoa.

## 0. Antes de criar qualquer recurso

- Pergunte **quem paga** e se existe crédito (estudante, startup, assinatura da empresa).
- Crie um **alerta de orçamento** na assinatura (Cost Management → Budgets) antes do primeiro recurso.
- Tudo do projeto num **grupo de recursos** próprio (`rg-<projeto>-<ambiente>`): para apagar tudo, apaga-se o grupo.
- Login: `az login` (e `azd auth login`) no computador da pessoa. Nunca cole chave ou connection string na conversa;
  prefira identidade gerenciada e Key Vault.

## 1. Escolher onde rodar

| A aplicação é… | Serviço | Por quê |
|---|---|---|
| site estático ou SPA | Static Web Apps | grátis no plano básico, HTTPS e domínio inclusos |
| API ou site em Python/Node/.NET/Java sem contêiner | App Service (Linux) | publica o código direto |
| um ou poucos contêineres | Container Apps | escala até zero, paga pelo uso |
| muitos serviços, equipe que já conhece Kubernetes | AKS | poder máximo, custo e manutenção máximos |
| tarefa disparada por evento ou horário | Functions | barato para uso esporádico |

Não recomende AKS para quem está começando sem uma razão concreta.

## 2. Preparar, validar e publicar

1. **Preparar**: com o Azure Developer CLI, `azd init` gera `azure.yaml` e a pasta `infra/` (Bicep ou Terraform).
   Confira se a infraestrutura descreve só o necessário.
2. **Validar antes de gastar**: `az bicep build`, `azd provision --preview` (ou `az deployment group what-if`)
   mostram o que será criado. Leia com a pessoa: quantos recursos, que SKU, que região.
3. **Publicar**: `azd up` (provisiona e publica) ou `azd deploy` (só o código). Para Python no App Service sem azd:
   `az webapp up --runtime PYTHON:3.12 --sku B1` e configure o comando de inicialização (gunicorn/uvicorn).
4. **Conferir**: abra a URL, veja os logs (`az webapp log tail` ou o Log Stream do portal).

Para AKS: crie o cluster com `az aks create` no modo Automatic quando possível (menos coisa para administrar),
publique com manifests ou Helm, e confira se a carga é compatível (sem privilégios elevados, com requests/limits).

## 3. Modelos de IA (Azure OpenAI / Foundry)

- **Capacidade e cota**: cada modelo tem cota por região e por tipo de implantação (Standard, Global, Provisioned).
  Consulte as cotas e a disponibilidade antes; escolha a região que tem o modelo e cota livre.
- Implante com o nome do modelo, a versão e a capacidade (tokens por minuto) explícitos. Comece pequeno.
- **Ajuste fino** (SFT, DPO, reforço) só depois de tentar prompt e exemplos; custa treino + hospedagem por hora.
  Separe dados de treino e de validação e nunca use dados pessoais sem base legal.
- Agentes no Foundry: avalie com um conjunto de perguntas fixo antes e depois de cada mudança.

## 4. Operar

- **Achar recursos**: `az resource list -g <grupo> -o table` ou Azure Resource Graph (`az graph query -q "..."`).
- **Custo**: Cost Management por grupo e por serviço; desligue o que não está em uso (App Service B1 cobra mesmo parado).
- **Cotas**: `az vm list-usage --location <região>`; peça aumento pelo portal antes do lançamento, não durante.
- **Diagnóstico**: Application Insights (erros e tempo de resposta), Azure Monitor (métricas), o diagnóstico do
  App Service para erros 5xx. Procure a mudança mais recente antes de procurar o bug.
- **Confiabilidade**: zonas de disponibilidade, ao menos duas instâncias para produção, health check configurado,
  backup do banco testado.
- **Conformidade e segurança**: Microsoft Defender for Cloud e Azure Advisor apontam o básico; segredos e
  certificados no Key Vault com alerta de expiração.
- **Upgrade de plano/SKU**: veja métricas de 2 semanas antes de subir; muitas vezes o problema é código, não máquina.

## 5. Dados

- **Storage**: Blob para arquivos (imagens, backups), com acesso privado por padrão e link temporário (SAS) para compartilhar.
- **Data Explorer (Kusto/KQL)**: ótimo para logs e séries temporais. Comece com `tabela | where Timestamp > ago(1h) | take 10`.

## 6. Migrar de outra nuvem

Inventário do que existe (serviços, tamanhos, dados), mapeamento para o equivalente na Azure, estimativa na
calculadora de preços, migração de um serviço pequeno primeiro, e só então o resto. Mantenha a origem ligada até validar.

Ao terminar, registre em `.agente-local/custos.md` o que ficou ligado e quanto custa por mês.
