# Jogos: da mecânica que diverte ao jogo que outra pessoa termina

Este guia é para a IA que está ajudando alguém a fazer um jogo, e para a pessoa que quiser entender o caminho.
Vale para jogos no navegador (HTML e JavaScript), Godot, Roblox (Luau) e para quem vai precisar de modelos 3D no Blender.

A ideia central cabe em uma linha: **prove que é divertido antes de deixar bonito.** Quase todo jogo abandonado
morreu com menus, arte e história prontos, e uma mecânica que ninguém testou.

---

## 1. As perguntas que valem mais

Faça uma por vez (veja a Lei 1 em `AGENTS.md`). Pule a que a pessoa já respondeu.

| Pergunta | Por que importa |
|---|---|
| "O que a pessoa *faz* no seu jogo, com as mãos, a cada segundo?" | Separa a ideia de história ("um cavaleiro que perdeu a memória") da ideia de jogo ("pular entre plataformas que somem"). É a segunda que precisa existir primeiro. |
| "Quem você quer ver jogando? Me fala de alguém real." | "Meu sobrinho de 9 anos no celular" e "meus amigos no PC à noite" pedem controles, duração e motor diferentes. |
| "Como você vai saber que deu certo?" | Bons sinais: "um amigo jogou até o fim sem eu explicar", "alguém pediu para jogar de novo". |
| "Onde você imagina o jogo rodando?" | Navegador, celular, PC, Roblox. Isso escolhe o motor; a pessoa não precisa saber o nome do motor. |
| "Tem algum jogo que é a sua referência? E um que você acha chato?" | Dá o gosto sem pedir vocabulário técnico. Pergunte o porquê. |

**Como escolher o motor sem jargão:**

| Se a pessoa quer… | Sugira | O que dizer a ela |
|---|---|---|
| mandar um link e o amigo jogar na hora, inclusive no celular | navegador (HTML e JavaScript) | "Abre em qualquer navegador, sem instalar nada." |
| um jogo 2D ou 3D maior, para PC, talvez para vender depois | Godot | "Programa gratuito e livre, sem taxa sobre as vendas." |
| jogar com amigos que já estão no Roblox | Roblox Studio | "Seu jogo aparece dentro do Roblox; quem joga já tem conta." |

Em dúvida, comece no navegador. É o caminho mais curto até alguém jogar.

---

## 2. O caminho em seis etapas

| Etapa | No jogo, termina quando… | Tamanho típico |
|---|---|---|
| 1. Faísca | a ação principal cabe numa frase ("desviar de neve caindo e juntar estrelas") | uma conversa |
| 2. Primeira prova | existe uma tela com essa ação funcionando, mesmo com quadrados no lugar dos personagens | 1 a 3 sessões |
| 3. Mostrar para alguém | uma pessoa jogou sem você explicar, e você anotou onde ela travou | 15 minutos |
| 4. Ajustar | o ponto onde ela travou foi corrigido | 1 a 2 sessões |
| 5. Publicar | tem um link (itch.io, GitHub Pages, Roblox) que qualquer um abre | 1 sessão |
| 6. Bola de neve | a pessoa sabe qual é a próxima fase ou mecânica e registrou o que aprendeu | — |

### O mínimo que conta como "jogável"

Antes de qualquer arte, confira os cinco pontos com a pessoa:

1. **Objetivo claro em poucos segundos.** Quem abre o jogo entende o que deve fazer sem ler um texto longo.
2. **Resposta imediata.** Apertou, aconteceu. Som, tremida ou cor ajudam a sentir o acerto.
3. **Vitória clara.** Existe um momento em que o jogo diz "conseguiu".
4. **Derrota clara.** Existe um jeito de perder, e a pessoa entende por que perdeu.
5. **Recomeço limpo.** Jogar de novo não carrega pontos, inimigos ou erros da partida anterior.

Se faltar um desses, o jogo ainda não está na etapa 3.

---

## 3. Zona de perigo: onde quem faz jogo desiste

| O que acontece | Como reconhecer | O que fazer |
|---|---|---|
| **A arte engole o projeto** | horas num personagem e o pulo ainda não funciona | volte para quadrados; arte entra depois da etapa 4 |
| **O jogo cresce sem parar** | "e se tivesse loja, e crafting, e multiplayer…" | anote em `docs/decisoes.md` como "depois", e siga com uma fase |
| **Comprar antes de provar** | vontade de comprar pacote de assets ou plugin | só depois que um amigo disse que é divertido |
| **Ninguém jogou ainda** | semanas de trabalho, zero testadores | mande o link do jeito que está; feio e jogado vale mais que bonito e guardado |
| **O bug que não sai** | a mesma falha volta por dias | reduza: faça um arquivo só com aquela mecânica e teste isolado |

Nessas horas, lembre a pessoa do que já existe ("a neve já cai e o boneco já desvia") e proponha o menor
próximo passo, que caiba em 20 a 30 minutos.

---

## 4. Teste de verdade, não de mentira

Há uma diferença grande entre "o código foi criado" e "a partida rodou". A IA só diz que funciona depois de:

- abrir o jogo no motor de verdade (navegador, Godot ou Roblox Studio);
- jogar uma partida inteira até ganhar e até perder;
- recomeçar e conferir que nada ficou preso da partida anterior;
- no celular, testar o toque, não só o teclado.

Se a IA não tem como abrir o motor (por exemplo, no chat do celular), ela diz isso e pede para a pessoa testar,
com uma lista curta do que observar.

---

## 5. Quando o jogo precisa de 3D

Caminho econômico, do rascunho ao jogo:

1. **Referência:** duas ou três imagens do que a pessoa quer. Inspiração, não cópia.
2. **Bloco:** formas simples em escala real, para testar tamanho e câmera dentro do jogo.
3. **Modelo:** à mão no Blender ou com geração 3D assistida, como ponto de partida.
4. **Limpeza:** malha mais leve, UV (o "molde" onde a textura se apoia) e esqueleto para animar, no Blender.
5. **Teste no motor:** o modelo entra no jogo e a IA mede se o jogo continua rodando liso.

Detalhes no guia [Blender](blender.md) e nas skills `scenario-blender-*`.

---

## 6. Pacotes e skills deste kit

| Pacote | Para quê | Instalar |
|---|---|---|
| `jogos` | protótipo rápido e verificação antes de dizer "pronto" | `snowball init MeuJogo --tipo jogo --pacote jogos` |
| `jogos-producao` | testar mecânica com método e preparar assets 3D | `snowball install pack jogos-producao` |
| `design-jogavel` | fases com identidade, sem parecer modelo pronto | `snowball install pack design-jogavel` |

Skills que mais ajudam: `prototipo-de-jogo`, `teste-de-mecanica`, `nivel-com-identidade`, `pipeline-de-assets-3d`
e `verification-before-completion`.

Sem a CLI `snowball`, o mesmo projeto nasce com
`python ferramentas/novo_projeto.py MeuJogo --tipo jogo --pacote jogos --motor web` (ou `godot`, `roblox`).

---

## 7. Sem computador, só no celular

- Jogos de navegador podem ser feitos inteiros na conversa: a IA entrega um arquivo `index.html` completo.
- Para publicar sem computador: crie um repositório no GitHub pelo navegador, envie o arquivo e ligue o GitHub Pages
  (grátis), ou arraste o arquivo no Netlify Drop (grátis; sem conta o site fica no ar só por pouco tempo, então crie a conta para manter).
- Roblox Studio e Godot precisam de computador. Se a pessoa só tem celular, comece no navegador e diga isso com clareza.

---

## 8. Custos e direitos

- Godot, Blender e o caminho pelo navegador são gratuitos. Roblox é gratuito para criar; ganhar dinheiro lá segue
  as regras da própria plataforma.
- Música, sons, fontes e sprites de terceiros: confira a licença e registre a origem em
  [créditos de terceiros](../legal/creditos-de-terceiros.md). Sites como OpenGameArt e Kenney têm muita coisa livre,
  mas cada item tem a sua licença.
- Não use personagens, nomes ou músicas de jogos existentes. Inspiração no estilo, sim; cópia, não.

---

## 9. O que registrar

| Arquivo | O que anotar |
|---|---|
| `PASSAGEM.md` | o que já dá para jogar, como abrir, o próximo passo |
| `docs/ESTADO.md` | cada sistema do jogo (movimento, pontos, fases) e se está feito, testado ou só esboçado |
| `docs/decisoes.md` | o que entrou, o que ficou para depois e por quê |
| `.agente-local/perfil.md` | referências de que a pessoa gosta e o que ela não quer no jogo |
