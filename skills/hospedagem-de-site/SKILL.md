---
name: hospedagem-de-site
description: Colocar e manter um site numa hospedagem tradicional (compartilhada, cloud ou de revenda, como Hostinger, HostGator, Locaweb e similares) — ligar um domínio, publicar um projeto, migrar de outro provedor, auditar a conta, manter WordPress atualizado e seguro e diagnosticar site fora do ar ou lento. Use quando a pessoa já paga uma hospedagem ou quer usar uma.
---

# Hospedagem de site

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que as skills de um provedor de hospedagem
faziam para a plataforma dele (veja `recursos/acervo-referencias.json`). Os passos valem para qualquer
painel (hPanel, cPanel, Plesk); os nomes dos menus mudam, então confirme na tela da pessoa.

## 0. Antes de tudo

- Pergunte **onde está o domínio** (registro.br, o próprio provedor, outro) e **onde está o site hoje**.
- Pergunte se é site estático (HTML, React compilado), PHP/WordPress ou Node. Isso decide o caminho.
- Se o site for estático e a pessoa ainda não paga hospedagem, diga que GitHub Pages, Netlify ou Cloudflare Pages
  publicam de graça. Hospedagem paga faz sentido para WordPress, PHP, e-mail no domínio ou banco de dados.
- Nunca peça a senha do painel na conversa. A pessoa faz os cliques; você orienta. Chave de API ou SSH fica no computador dela.

## 1. Ligar um domínio

Dois jeitos; explique a diferença em uma frase:
- **Trocar os servidores DNS** (nameservers) para os do provedor: mais simples, o provedor passa a cuidar de tudo,
  inclusive e-mail. No registro.br: Domínio → DNS → Alterar servidores DNS.
- **Apontar registros**: mantém o DNS onde está e só aponta `A` (raiz → IP da hospedagem) e `CNAME`
  (`www` → domínio raiz). Use quando o domínio já tem e-mail funcionando em outro lugar.

Depois: adicione o domínio no painel da hospedagem, espere propagar (minutos a 48 h) e ative o **SSL**
(Let's Encrypt grátis na maioria dos painéis). Confira com `https://` e com e sem `www`.

## 2. Publicar um projeto

- **Estático**: rode o build (`npm run build` gera `dist/` ou `build/`) e envie o *conteúdo* da pasta para
  `public_html/` pelo gerenciador de arquivos, FTP/SFTP ou Git do painel.
  Aplicação de página única (React/Vue com rotas): crie `.htaccess` que mande rotas desconhecidas para `index.html`.
- **PHP/Laravel**: a pasta pública do Laravel é `public/`; aponte o domínio para ela ou ajuste o `.htaccess`.
  Configure `.env` no servidor, nunca suba o seu `.env` local pelo Git.
- **WordPress**: use o instalador do painel; troque o usuário `admin` e ative autenticação em dois fatores.
- **Node**: só em planos que oferecem Node (cloud/VPS ou "Node.js app" no painel). Em compartilhada comum não roda.
- Depois de publicar: abra no celular e no computador, teste formulários e links.

## 3. Migrar de outro provedor

1. **Backup completo** no provedor antigo: arquivos + banco (exportação `.sql`) + e-mails, se houver.
2. Suba no novo, importe o banco, ajuste o arquivo de configuração (no WordPress, `wp-config.php`: nome do banco,
   usuário, senha, host).
3. Teste **antes** de trocar o DNS, pelo link temporário do provedor ou editando o arquivo `hosts` do computador.
4. Baixe o TTL dos registros DNS um dia antes; troque; mantenha o plano antigo ativo por uma semana.
5. E-mail: migre as caixas (IMAP) antes de mudar o registro `MX`, ou as mensagens novas se perdem.

## 4. Auditar a conta

Lista curta para uma revisão mensal:
- Uso de disco, inodes (quantidade de arquivos) e banco perto do limite do plano?
- SSL válido em todos os domínios e subdomínios? Renovação automática ligada?
- Backups automáticos existem? Quando foi o último e já testou restaurar um?
- Versão do PHP com suporte ativo (versões antigas deixam de receber correção de segurança)?
- Usuários FTP, contas de e-mail e acessos de pessoas que já saíram do projeto: remova.
- Sites esquecidos (instalações de teste) são porta de entrada de invasão: apague ou proteja.

## 5. Manter WordPress

- Atualize núcleo, temas e plugins **depois de um backup**; prefira testar antes numa cópia (staging).
- Menos plugins é mais seguro. Remova os desativados. Plugin pirata ("nulled") traz vírus quase sempre.
- Ative 2FA para administradores, limite tentativas de login, troque prefixo `wp_` só em instalação nova.
- Cache (plugin do provedor ou LiteSpeed Cache se o servidor for LiteSpeed) e imagens em WebP para velocidade.

## 6. Site fora do ar ou lento

Vá na ordem, do mais comum ao mais raro:
1. **Domínio vencido** ou DNS errado (`nslookup seudominio.com.br` mostra para onde aponta).
2. **SSL expirado** (aviso de "não seguro").
3. **Erro 500**: veja o log de erros do painel; quase sempre plugin, `.htaccess` ou versão de PHP.
   No WordPress, renomeie a pasta `wp-content/plugins` para testar sem plugins.
4. **Erro 503 / limite de recursos**: o plano estourou CPU ou memória; procure robôs (log de acesso) e ative cache.
5. **Tela branca**: ligue `WP_DEBUG` temporariamente e desligue depois.
6. **Site invadido** (redirecionamento estranho, arquivos novos): tire do ar, restaure backup limpo, troque todas
   as senhas e atualize tudo antes de voltar.

Explique cada achado à pessoa em uma frase do que ela vê, não no nome técnico.
