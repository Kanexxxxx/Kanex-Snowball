---
name: react-que-voa
description: Deixar apps em React, Next.js, React Native/Expo e Vue rápidos e fáceis de manter — evitar renderizações e cascatas de requisição, dividir o pacote, compor componentes sem prop drilling nem props booleanas demais, transições de página com View Transitions e aproveitar composables prontos do VueUse. Use ao revisar ou escrever componentes, ou quando o app estiver lento.
---

# React que voa

Escrita pelo Kanex Snowball para cobrir, com texto próprio, o que algumas skills de boas práticas de
React e Vue sem licença aberta faziam (veja `recursos/acervo-referencias.json`).

## 1. Meça antes

- Lighthouse ou PageSpeed (web), React DevTools Profiler (o que renderiza e quanto tempo), aba Network (cascatas).
- Escolha **o** maior problema e resolva só ele. Diga à pessoa o número antes e depois.

## 2. As causas mais comuns, em ordem de impacto

1. **Cascata de requisições**: componente pai busca, renderiza o filho, o filho busca... Busque em paralelo
   (`Promise.all`), no servidor (Server Components / loaders) ou no nível da rota.
2. **Pacote grande**: importe só o necessário (`import debounce from "lodash/debounce"`), carregue sob demanda telas
   pesadas (`React.lazy`, `next/dynamic`), troque bibliotecas gigantes por equivalentes leves. Veja o tamanho com o analisador do bundler.
3. **Imagens**: tamanho certo, formato moderno, `loading="lazy"` fora da primeira dobra, dimensões declaradas.
4. **Renderizações demais**: estado no lugar mais baixo possível; não crie objetos e funções novos em props de
   componentes memorizados; contexto separado por assunto (um contexto que muda tudo re-renderiza tudo).
   `memo`/`useMemo`/`useCallback` só onde o Profiler mostrou ganho — ou deixe o React Compiler cuidar, se o projeto usar.
5. **Listas longas**: virtualize (renderize só o que aparece) a partir de algumas centenas de itens.
6. **Efeitos desnecessários**: dado derivado se calcula na renderização, não em `useEffect` + `setState`.

## 3. Composição que escala

- Muitas props booleanas (`isPrimary`, `isSmall`, `hasIcon`, `isLoading`…) viram combinações impossíveis.
  Prefira `variant="primary"` e `size="sm"`, ou componentes compostos:
  ```tsx
  <Card>
    <Card.Header>Pedidos</Card.Header>
    <Card.Body>{lista}</Card.Body>
  </Card>
  ```
- Passe `children` em vez de cinco props de conteúdo.
- Prop drilling por mais de dois níveis: composição primeiro, contexto depois, biblioteca de estado por último.
- Um componente, uma responsabilidade. Lógica reaproveitável vira hook (`useCarrinho`).

## 4. Transições de página (View Transitions)

- A API de View Transitions do navegador anima a troca entre dois estados da tela. Em React, use o suporte do
  framework/roteador (ou `document.startViewTransition` envolvendo a atualização) e dê `view-transition-name`
  igual ao elemento que "viaja" entre as telas (a foto do produto da lista para o detalhe).
- Respeite `@media (prefers-reduced-motion: reduce)` desligando as animações.
- Tenha fallback: navegador sem suporte troca a tela sem animação, e está tudo bem.

## 5. React Native / Expo

- Listas com `FlatList`/`FlashList`, nunca `ScrollView` com centenas de itens.
- Animações na thread de UI (Reanimated), não com `setState` a cada quadro.
- Imagens com cache (expo-image), tamanhos certos.
- Teste num aparelho Android médio, não só no simulador do computador.

## 6. Vue: não reinvente com o VueUse

Antes de escrever um composable, procure no VueUse: `useLocalStorage`, `useDebounceFn`, `useIntersectionObserver`,
`useMediaQuery`, `useClipboard`, `useEventListener` (remove o listener sozinho). Menos código e menos bug.
VueUse tem licença MIT; adicione a dependência normalmente.
