---
name: publicar-na-vercel
description: Publicar e manter um site ou app na Vercel — primeiro deploy pelo painel ou pela CLI, deploy com token em automação, variáveis de ambiente, domínio, monorepo com Turborepo e revisão de custo e desempenho de um projeto já publicado. Use quando a pessoa quiser colocar um projeto web no ar na Vercel ou reduzir a conta de lá.
---

# Publicar na Vercel

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que algumas skills sem licença aberta faziam
(veja `recursos/acervo-referencias.json`). Confira limites do plano grátis em https://vercel.com/docs.

## 0. Antes

- O plano gratuito (Hobby) é para uso **não comercial**. Loja ou site de empresa precisa do plano Pro; diga isso antes.
- Alternativas grátis para site estático: GitHub Pages, Cloudflare Pages, Netlify.
- Peça autorização antes de criar conta, ligar repositório ou publicar.

## 1. Primeiro deploy

**Pelo painel (mais fácil):** vercel.com → Add New → Project → importar o repositório do GitHub. A Vercel detecta
o framework (Next.js, Vite, Astro…). Cada push no branch principal publica; cada pull request ganha um link de prévia.

**Pela CLI:** `npm i -g vercel`, `vercel` (prévia), `vercel --prod` (produção). Na primeira vez, `vercel link` liga a pasta ao projeto.

Depois de publicar, abra o link no celular e teste os formulários.

## 2. Automação com token

- Crie um token em Account Settings → Tokens, com validade e escopo do time certo.
- Guarde como segredo do CI (`VERCEL_TOKEN`), nunca no código.
- Fluxo no CI: `vercel pull --yes --environment=production --token=$VERCEL_TOKEN`,
  `vercel build --prod --token=$VERCEL_TOKEN`, `vercel deploy --prebuilt --prod --token=$VERCEL_TOKEN`.
- Defina `VERCEL_ORG_ID` e `VERCEL_PROJECT_ID` (estão em `.vercel/project.json` depois do `vercel link`).

## 3. Variáveis e domínio

- Variáveis por ambiente (Production, Preview, Development) em Settings → Environment Variables, ou `vercel env add`.
  `vercel env pull .env.local` traz para o computador — e `.env.local` fica no `.gitignore`.
- Só variáveis com prefixo público (`NEXT_PUBLIC_`, `VITE_`) chegam ao navegador; segredo nunca leva esse prefixo.
- Domínio: Settings → Domains; aponte `A`/`CNAME` como a tela indica ou troque os nameservers.

## 4. Monorepo com Turborepo

- Um projeto Vercel por app, cada um com o "Root Directory" apontando para `apps/<nome>`.
- `turbo.json` com as tarefas (`build`, `lint`, `test`) e `outputs` declarados para o cache funcionar.
- Cache remoto acelera o CI; ignore builds de apps que não mudaram ("Ignored Build Step" com `npx turbo-ignore`).

## 5. Custo e desempenho de um projeto no ar

Olhe o painel de uso (Usage) e procure, nesta ordem:
1. **Funções** com muita duração ou invocação: cache de resposta (`Cache-Control`, ISR/revalidate), mover trabalho
   pesado para fila ou cron, evitar chamar a própria API do servidor.
2. **Transferência**: imagens grandes (use o componente de imagem ou formatos modernos), arquivos estáticos sem cache.
3. **Otimização de imagens** cobrada por imagem de origem: limite domínios e tamanhos.
4. **Builds** longos ou demais: cache, ignorar prévias de branches irrelevantes.
5. Desempenho percebido: Speed Insights (Core Web Vitals) aponta as páginas lentas reais.
Proponha uma mudança por vez e compare o uso uma semana depois.
