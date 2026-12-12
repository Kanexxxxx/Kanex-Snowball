---
name: integracao-google
description: Conectar um projeto aos serviços do Google (login com Google, Maps, Sheets, Drive, Gmail, YouTube) pelo Google Cloud Console, com projeto, tela de consentimento OAuth, chaves restritas, cota e verificação do app, sem vazar credenciais nem tomar cobrança surpresa.
---

# Integração com Google (Cloud Console)

> As telas do Google Cloud mudam de nome com frequência. Confira em https://console.cloud.google.com e na
> documentação de cada API. Diga à pessoa quando algo estiver diferente do descrito aqui.

## 1. Pergunte antes

1. **"O que você quer do Google?"** Cada objetivo tem um tipo de credencial:

| Objetivo | Credencial | Precisa de cartão? |
|---|---|---|
| "Entrar com Google" no site ou app | **ID do cliente OAuth** | não |
| Mapa, busca de endereço, rota | **Chave de API** do Maps | **sim** (faturamento ativo, com crédito mensal gratuito) |
| Ler ou gravar a SUA planilha ou o SEU Drive num robô | **Conta de serviço** | não |
| Ler ou gravar dados de quem usa o seu app (Gmail, Drive, Agenda) | **OAuth** com escopos | não, mas escopos sensíveis exigem verificação |
| Publicar ou ler dados do YouTube | **OAuth** (envio) ou chave (leitura pública) | não; há cota diária |

2. **"Isso é só para você, ou outras pessoas vão fazer login?"** Só você: o app pode ficar em modo de teste. Outras pessoas: precisa publicar a tela de consentimento.
3. Alternativa sem código para planilhas: **Apps Script** (Extensões → Apps Script) resolve muita automação sem projeto no Cloud.

## 2. O que a pessoa precisa ter

| Item | Observação |
|---|---|
| Conta Google | de preferência uma do projeto, não a pessoal com fotos e e-mails |
| Domínio próprio | para publicar OAuth com escopos sensíveis e verificar o app |
| Política de privacidade e termos | URLs públicas, exigidas na tela de consentimento |
| Cartão | só para APIs com faturamento (Maps, Vertex AI, Cloud Run acima do gratuito) |

## 3. Passo a passo

### Etapa A — Projeto
1. Console → seletor de projeto → **Novo projeto**, com o nome do produto.
2. **APIs e serviços → Biblioteca**: ative **só** as APIs que vai usar.

### Etapa B — Faturamento e alerta (se usar API paga)
1. **Faturamento → Orçamentos e alertas**: orçamento mensal com alertas em 50%, 90% e 100%.
2. Em **Cotas**, reduza o limite diário da API ao que faz sentido. É isso que realmente impede uma conta alta.

### Etapa C — Tela de consentimento OAuth
1. **Google Auth Platform** (antes "Tela de consentimento OAuth"): tipo **Externo**.
2. Nome do app, e-mail de suporte, logo, domínio, política de privacidade.
3. Adicione os escopos mínimos. Em modo de teste, cadastre os usuários de teste.
- Escopos **sensíveis** ou **restritos** (ler Gmail, Drive inteiro) exigem verificação do Google, e os restritos podem exigir auditoria de segurança paga. Prefira escopos menores, como `drive.file`, que dá acesso só aos arquivos que o app criou ou que a pessoa escolheu.

### Etapa D — Credenciais
- **ID do cliente OAuth:** tipo "Aplicativo da Web"; defina as **origens JavaScript** e os **URIs de redirecionamento** exatos, incluindo `http://localhost:porta` para desenvolvimento.
- **Chave de API:** em **Restrições**, limite a referenciadores HTTP (seu domínio) **e** às APIs usadas. Chave sem restrição vira fatura de outra pessoa.
- **Conta de serviço:** crie, gere a chave JSON e **compartilhe a planilha ou pasta com o e-mail da conta de serviço**. Ela não enxerga nada que não foi compartilhado. Se a organização permitir, prefira a federação de identidade da carga de trabalho em vez da chave JSON.

### Etapa E — Testar
- Login: um usuário de teste consegue entrar, e o seu back-end valida o ID token (assinatura, `aud` = seu client ID, `exp`).
- Maps: o mapa carrega no seu domínio e falha em outro domínio, o que prova que a restrição funciona.
- Sheets: o robô lê uma célula da planilha compartilhada.

### Etapa F — Publicar e verificar
- Mude o app de "Teste" para "Em produção". Sem escopos sensíveis, sai na hora.
- Com escopos sensíveis: envie para verificação com um vídeo do fluxo e uma justificativa de cada escopo. Leva dias ou semanas.

## 4. Erros comuns

| Sintoma | Causa | O que fazer |
|---|---|---|
| `redirect_uri_mismatch` | URI diferente do cadastrado (barra final, http/https, porta) | copie o URI exato do erro para as credenciais |
| `access_denied` / "app não verificado" | usuário fora da lista de teste ou escopo sensível | adicione o usuário de teste ou reduza o escopo |
| `RefererNotAllowedMapError` | domínio fora da restrição da chave | adicione o domínio (com `*` para subcaminhos) |
| `The caller does not have permission` (Sheets) | planilha não compartilhada com a conta de serviço | compartilhe com o e-mail `...iam.gserviceaccount.com` |
| `quotaExceeded` (YouTube) | cota diária esgotada | espere o reset ou peça aumento de cota justificando |
| Refresh token some depois de 7 dias | app em modo de teste | publique o app (Etapa F) |

## 5. Não faça
- Não ponha chave JSON de conta de serviço no Git ou no front-end. Se vazar, apague-a no Console na hora.
- Não peça o escopo do Gmail inteiro se só precisa enviar um e-mail: use `gmail.send` ou um serviço de e-mail transacional.
- Não use a conta Google pessoal da pessoa como dona do projeto da empresa; adicione-a como proprietária secundária.

## 6. Entrega mínima verificável
1. Um projeto com só as APIs necessárias ativas.
2. Credenciais restritas (domínio, APIs ou escopos mínimos).
3. Um teste real passando (login, mapa ou leitura de planilha).
4. Alerta de orçamento, se houver faturamento.
5. `PASSAGEM.md` com o ID do projeto, as APIs ativas, os escopos, o estado da verificação e onde estão as credenciais (o local, nunca o valor).
