---
name: integracao-meta
description: Conectar um projeto ao Instagram e ao Facebook pela API oficial da Meta (publicar posts, ler comentários e métricas, responder direct), explicando conta profissional, portfólio empresarial, permissões, revisão do app e verificação da empresa.
---

# Integração com Instagram e Facebook (Meta for Developers)

> As telas e permissões da Meta mudam com frequência. Valide cada passo em https://developers.facebook.com/docs
> e diga à pessoa quando algo estiver diferente. Nunca invente o nome de uma permissão.

## 1. Pergunte antes de começar

1. **"O que você quer automatizar?"**
   - Agendar posts → talvez o **Meta Business Suite** (grátis, sem código) resolva. Ofereça isso primeiro.
   - Publicar pelo seu sistema, ler comentários, responder direct ou montar painel de métricas → API.
   - Anúncios → **Marketing API** (veja a seção 7).
2. **"A conta do Instagram é profissional (Empresa ou Criador de conteúdo)?"**
   - Se não for, mude em Instagram → Configurações → Tipo de conta. É grátis e reversível.
3. **"O app vai mexer só nas suas contas, ou nas contas de outras pessoas (clientes)?"**
   - Só nas suas: o app pode ficar em **modo de desenvolvimento** e dispensa revisão da Meta.
   - Nas de clientes: precisa de **revisão do app** e, para várias permissões, **verificação da empresa**.

## 2. O que a pessoa precisa ter

| Item | Quando | Observação |
|---|---|---|
| Conta pessoal no Facebook | sempre | para administrar; não aparece publicamente |
| Instagram profissional | sempre | Empresa ou Criador |
| Página do Facebook ligada ao Instagram | no fluxo "Instagram com Login do Facebook" | o fluxo "Instagram com Login do Instagram" dispensa a Página para vários usos |
| Portfólio empresarial (business.facebook.com) | recomendado; obrigatório para verificação | nome da empresa e e-mail comercial |
| Política de privacidade e URL de exclusão de dados | para publicar o app | páginas simples no seu site |
| CNPJ e documentos | para a verificação da empresa | o cartão CNPJ precisa bater com nome e endereço |
| Vídeo mostrando o uso | para a revisão do app | gravação de tela de cada permissão em uso |

## 3. Escolha o fluxo de login

| Fluxo | Use quando | Observação |
|---|---|---|
| **Instagram API com Login do Instagram** | o projeto mexe só com Instagram | mais simples; a pessoa entra com a conta do Instagram |
| **Instagram API com Login do Facebook** | precisa também de Página do Facebook, anúncios ou contas gerenciadas pelo portfólio | exige Página ligada |

Na dúvida, comece pelo Login do Instagram.

## 4. Passo a passo

### Etapa A — Criar o app
1. https://developers.facebook.com → **Meus apps → Criar app**.
2. Escolha o caso de uso de **Instagram** (gerenciar mensagens e conteúdo) e associe ao portfólio.
3. Em **Funções do app**, adicione a conta da pessoa como administradora ou testadora.
4. Copie o **App ID** e o **App Secret** para o `.env`. O secret nunca vai para o front-end.

### Etapa B — Token de teste
1. No painel do produto Instagram, gere um token para a conta de teste.
2. Teste: `GET https://graph.instagram.com/me?fields=id,username&access_token=...`
3. **Prova:** volta o seu nome de usuário. Não siga sem isto.

### Etapa C — Publicar um post (container em duas fases)
1. `POST /<IG_ID>/media` com `image_url` (URL **pública** da imagem) e `caption` → devolve um `creation_id`.
2. `POST /<IG_ID>/media_publish` com o `creation_id`.
- A imagem precisa estar num endereço público por HTTPS; arquivo local não funciona.
- Existe um **limite diário de publicações pela API** por conta. Confira o valor atual com `GET /<IG_ID>/content_publishing_limit`.
- Reels: `media_type=REELS` e `video_url`; aguarde o `status_code` ficar `FINISHED` antes de publicar.

### Etapa D — Comentários e mensagens
- Comentários: `GET /<MEDIA_ID>/comments`; responder com `POST /<COMMENT_ID>/replies`.
- Direct: exige a permissão de mensagens e o webhook do campo `messages`.
- Regra de mensagens: responda dentro da janela permitida pela Meta depois da última mensagem do usuário. Fora dela, as opções são limitadas.

### Etapa E — Webhooks
1. Rota `GET` que devolve o `hub.challenge` quando o `hub.verify_token` confere.
2. Rota `POST` que valida o `X-Hub-Signature-256` com o App Secret e responde 200 rápido.
3. No painel: assine `comments`, `messages` e o que mais o projeto usar.

### Etapa F — Token de longa duração
- Troque o token curto por um de **longa duração** (cerca de 60 dias) e **renove antes de vencer**, com uma tarefa agendada.
- Para o portfólio, prefira um **usuário do sistema** com acesso só aos ativos necessários.

### Etapa G — Revisão do app (só se for atender outras contas)
1. **Revisão do app → Permissões e recursos**: peça só o que usa. Cada permissão extra é mais um motivo de recusa.
2. Para cada permissão: descreva o uso em linguagem simples e envie um vídeo da tela mostrando o fluxo completo.
3. Recusas comuns: vídeo sem mostrar o login, permissão pedida e não usada, política de privacidade genérica.

### Etapa H — Verificação da empresa
- Portfólio → **Central de Segurança → Iniciar verificação**.
- Documentos aceitos no Brasil: cartão CNPJ, contrato social, conta de consumo no nome da empresa.
- O nome e o endereço precisam bater exatamente com o documento.

## 5. Erros comuns

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `(#10) Application does not have permission` | permissão não concedida ou o app está em desenvolvimento e a conta não é testadora | adicione a conta em Funções do app ou peça a permissão |
| `(#9004) The media could not be fetched` | URL da imagem não é pública ou é lenta | hospede a imagem num endereço público (Cloudinary, R2, GitHub Pages) |
| `(#36003) aspect ratio` | proporção fora do aceito | use entre 4:5 e 1.91:1 no feed |
| Token expira toda hora | ainda está usando o token curto | troque pelo de longa duração (Etapa F) |
| Comentários não chegam no webhook | campo não assinado ou app em desenvolvimento sem a conta testadora | assine o campo e confira as funções |

## 6. Não faça
- Não colete senha do Instagram de ninguém. O acesso é sempre pelo login oficial (OAuth).
- Não use automação não oficial (robôs que clicam no app): a conta pode ser bloqueada.
- Não peça permissões "para o futuro".

## 7. Anúncios (Marketing API), em resumo
- Precisa de conta de anúncios com forma de pagamento e, para acesso amplo, verificação da empresa.
- Para começar, crie os anúncios no Gerenciador de Anúncios. Use a API só para relatórios ou para muitos anúncios.
- **Defina sempre um orçamento máximo** e confirme com a pessoa antes de ativar qualquer campanha.

## 8. Entrega mínima verificável
1. `GET /me` funcionando com o token do projeto.
2. Um post de teste publicado pelo código (e apagado depois, se a pessoa quiser).
3. Um comentário recebido pelo webhook e registrado em log sem dados pessoais.
4. `PASSAGEM.md` com os IDs, as permissões concedidas, a data de vencimento do token e o estado da verificação.
