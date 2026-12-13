---
name: login-seguro
description: Colocar login num app TypeScript/JavaScript sem abrir brecha — escolher entre biblioteca própria (Better Auth, Auth.js, Lucia) e serviço pronto (Supabase, Firebase, Clerk), e-mail e senha com verificação e recuperação, sessões, limite de tentativas, CSRF, segredos, autenticação em dois fatores e organizações com membros, convites e papéis. Use quando o projeto precisar de contas de usuário.
---

# Login seguro

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que algumas skills de autenticação sem
licença aberta faziam (veja `recursos/acervo-referencias.json`).

## 0. Precisa mesmo de login?

Pergunte o que a conta guarda. Se for só preferência, salvar no próprio aparelho resolve. Se forem dados que
precisam aparecer em outro aparelho, pagamento ou dados de outras pessoas, aí sim.

## 1. Escolher o caminho

| Situação | Caminho | Custo |
|---|---|---|
| já usa Supabase ou Firebase | o login deles | grátis até um limite |
| quer pronto, com telas, sem manter | Clerk ou similar | grátis até um limite, depois por usuário |
| quer controle e dados no próprio banco | biblioteca (Better Auth, Auth.js) | grátis, você mantém |

Diga à pessoa o que ela vai ver ("entrar com Google e com e-mail"), não o nome da biblioteca.
**Nunca escreva hash de senha, sessão ou criptografia do zero.**

## 2. E-mail e senha

- Senha com **no mínimo 8 caracteres** (melhor 12+), sem exigir símbolos malucos; bloqueie senhas vazadas conhecidas quando a biblioteca oferecer.
- Hash com algoritmo lento (Argon2id, scrypt ou bcrypt) — a biblioteca já faz; confira que não está desligado.
- **Verificação de e-mail** antes de liberar o que importa. Link com validade curta e uso único.
- **Recuperação**: link de redefinição com token aleatório, válido por minutos, invalidado após uso; ao redefinir,
  encerre as outras sessões.
- Mesma mensagem para "e-mail não existe" e "senha errada" ("e-mail ou senha incorretos"), para não revelar quem tem conta.

## 3. Sessões e proteção

- Cookie de sessão com `HttpOnly`, `Secure`, `SameSite=Lax` (ou `Strict`). Nada de token em `localStorage` se der para evitar.
- **Limite de tentativas** por IP e por conta no login, cadastro e recuperação.
- **CSRF**: `SameSite` + verificação de origem; ações que mudam dados não podem ser `GET`.
- Segredo da biblioteca (`AUTH_SECRET` ou similar) longo e aleatório, em variável de ambiente, diferente por ambiente.
- Login social: confira URLs de retorno permitidas exatamente; não aceite redirecionamento para qualquer domínio.

## 4. Dois fatores (2FA)

- Ofereça **app autenticador (TOTP)** primeiro; SMS é o mais fraco (troca de chip). E-mail serve como alternativa.
- Ao ativar, mostre o QR code, peça um código para confirmar e entregue **códigos de recuperação** para guardar.
- Guarde o segredo TOTP cifrado. Permita "lembrar este aparelho" por tempo limitado.
- Para administradores, 2FA obrigatório.

## 5. Organizações, membros e papéis

- Modelo mínimo: `organizacao`, `membro (usuario, organizacao, papel)`, `convite (email, papel, expira_em, token)`.
- Papéis simples: dono, administrador, membro. Só o dono transfere a posse ou apaga a organização.
- **Toda consulta filtra pela organização ativa no servidor** — nunca confie no id que vem do navegador.
- Convite expira, é de uso único e só aceita o e-mail convidado.
- Remover membro encerra as sessões dele naquela organização.

## 6. Antes de publicar

Teste com a pessoa: cadastro, e-mail de verificação chegando (veja o spam), login, logout, recuperar senha, 2FA,
tentar acessar dado de outra conta trocando o id na URL (tem que falhar).
