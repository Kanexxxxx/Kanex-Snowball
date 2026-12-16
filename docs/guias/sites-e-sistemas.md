# Sites e sistemas: da página que explica ao sistema que alguém usa de verdade

Este guia é para a IA que está ajudando alguém a fazer um site, uma loja, um sistema de agendamento, um CRM
ou uma integração, e para a pessoa que quiser entender o caminho.

A ideia central: **defina a tarefa que o visitante precisa conseguir fazer, e só depois escolha a tecnologia.**
Ninguém visita um site para ver o framework. Visita para agendar, comprar, perguntar ou entender.

---

## 1. As perguntas que valem mais

Faça uma por vez (Lei 1 em `AGENTS.md`).

| Pergunta | Por que importa |
|---|---|
| "Quando alguém abrir o seu site, o que você quer que ela faça?" | Uma ação só: chamar no WhatsApp, agendar, comprar, se inscrever. Ela decide o que vem em cima da página. |
| "Quem é essa pessoa? Pensa em um cliente que você já atendeu." | Um cliente real diz a linguagem, o celular que usa e o que ela já sabe. |
| "Hoje, como isso acontece sem o site?" | Se hoje é pelo WhatsApp e funciona, o site talvez só precise levar até o WhatsApp. |
| "O que você já tem?" | Logo, fotos, textos, domínio, conta no Instagram, preços. Tudo isso vira conteúdo. |
| "Precisa guardar dados de alguém, como cadastro ou pedido?" | Define se é só uma página (simples e grátis) ou um sistema com banco de dados (mais cuidado e mais custo). |

**Página ou sistema?** Explique assim:

| A pessoa precisa de… | É… | Custo típico |
|---|---|---|
| mostrar o que faz, preços, fotos e um botão de contato | uma página | grátis (GitHub Pages, Netlify, Cloudflare Pages) |
| que o visitante deixe um pedido ou um contato | página com formulário | grátis em serviços com limite (Formspree, Netlify Forms) |
| login, agenda que bloqueia horário, pagamento, painel | sistema | começa grátis e pode passar a custar conforme o uso; peça autorização antes |

Comece pela página sempre que der. Muitos negócios descobrem que é tudo de que precisavam.

---

## 2. O caminho em seis etapas

| Etapa | No site, termina quando… |
|---|---|
| 1. Faísca | a ação principal e o visitante estão definidos ("a mãe do bairro chama no WhatsApp para encomendar o bolo") |
| 2. Primeira prova | existe uma página no celular com o texto real e o botão funcionando |
| 3. Mostrar para alguém | uma pessoa de fora abriu no celular dela e conseguiu fazer a ação sem ajuda |
| 4. Ajustar | o que travou essa pessoa foi corrigido |
| 5. Publicar | o site tem um endereço que qualquer um abre |
| 6. Bola de neve | a pessoa sabe atualizar um texto ou preço sozinha e qual é o próximo passo |

---

## 3. Antes de chamar de pronto

"Compilou" não é pronto. A IA confere, abrindo de verdade:

**Para todo site**
- **Celular primeiro:** de 360 a 430 px de largura, sem rolagem para os lados, com botões fáceis de tocar.
- **Contraste:** o texto se lê bem no tema claro e no escuro.
- **Teclado:** dá para navegar com Tab, e o item selecionado aparece com destaque.
- **Textos reais:** nada de "Lorem ipsum" nem frases como "soluções inovadoras" (veja [qualidade sem genérico](../essencia/qualidade-sem-generico.md)).
- **Imagens com descrição** para quem usa leitor de tela, e leves o bastante para abrir no 4G.

**Para sistemas, além disso**
- **Estados reais:** carregando, lista vazia, campo preenchido errado e falha de internet ou do servidor. Cada um com uma mensagem que diz o que aconteceu e o que fazer.
- **Contratos certos:** por exemplo, apagar um item não exige mandar um corpo de dados; a rota de saúde (`/health`) responde 200 sem mostrar segredos.
- **Pagamento em teste primeiro:** PIX, Stripe, Mercado Pago ou Asaas sempre no modo de teste (sandbox), com uma trava que impede cobrar alguém de verdade no computador local.
- **Explicação ao usuário:** todo resultado (preço, erro, status, análise) diz o motivo em linguagem simples.
- **Segredos fora do código:** chaves e senhas ficam no `.env` ou no gerenciador de segredos da hospedagem, nunca no GitHub nem no chat.

---

## 4. Zona de perigo: onde quem faz site desiste

| O que acontece | Como reconhecer | O que fazer |
|---|---|---|
| **Paralisia da tecnologia** | dias comparando ferramentas sem nada na tela | a IA escolhe o caminho mais simples que serve e explica em uma frase |
| **Esperar o texto perfeito** | página pronta, sem conteúdo | escrever junto com a pessoa, a partir do jeito que ela fala com clientes |
| **O sistema que virou ERP** | "e também controle de estoque, e nota fiscal…" | entregar a tarefa principal; o resto vai para `docs/decisoes.md` como "depois" |
| **Medo de publicar** | tudo pronto, ninguém viu | publicar num endereço gratuito e mandar para três pessoas de confiança |
| **Travou na integração** | WhatsApp, Meta ou pagamento recusando | usar as skills de integração abaixo e testar em sandbox antes |

---

## 5. Integrações que costumam travar

| Integração | Skill | O que esperar |
|---|---|---|
| WhatsApp (botão, mensagem pronta ou API oficial) | `integracao-whatsapp` | o botão com link é grátis e imediato; a API oficial pede conta empresarial e aprovação |
| Instagram e Facebook (Meta) | `integracao-meta` | pede app de desenvolvedor e revisão; comece pelo modo de teste |
| Pagamentos | `pagamento-em-sandbox` | sempre começar no modo de teste; vender de verdade só com autorização |
| Loja | `experimento-de-loja` | testar a oferta com poucos produtos antes de montar o catálogo inteiro |

---

## 6. Pacotes e skills deste kit

| Pacote | Para quê | Começar |
|---|---|---|
| `sites` | da ideia em uma frase ao briefing e à crítica da interface | `snowball init MeuSite --pacote sites` |
| `apis` | contrato de API, pagamento em teste e revisão dos textos | `snowball install pack apis` |
| `negocio-crm` | CRM a partir de casos reais da pessoa | `snowball install pack negocio-crm` |
| `vue-e-frontend` | quando o projeto já usa Vue, Vite ou Nuxt | `snowball install pack vue-e-frontend` |
| `testes-e-documentacao-web` | testes do site no navegador e documentação | `snowball install pack testes-e-documentacao-web` |

Skills que mais ajudam: `ideia-em-uma-frase`, `briefing-de-site`, `critica-de-interface`, `contrato-de-api`,
`pagamento-em-sandbox`, `crm-com-casos-reais`, `webapp-testing` e `verification-before-completion`.

Sem a CLI: `python ferramentas/novo_projeto.py MeuSite --tipo geral --pacote sites`.

---

## 7. Sem computador, só no celular

- A IA entrega a página inteira em um arquivo `index.html` para copiar.
- Publicar: GitHub pelo navegador com GitHub Pages ligado (grátis) ou Netlify Drop. Google Sites também serve
  para páginas simples e é editado pelo próprio celular.
- Sistemas com login e banco de dados são difíceis só pelo celular. Diga isso com honestidade e proponha começar
  pela página com o botão do WhatsApp, que já resolve muita coisa.
- Passo a passo de publicação tocando na tela, e o que fazer quando a ideia precisa de login, banco ou pagamento:
  [só com o celular](so-com-celular.md).
- Quando o projeto vira sistema com pagamento ou dados de clientes, siga a ordem de
  [sistema com dinheiro e dados](sistema-com-dinheiro-e-dados.md) e confira se é hora de migrar em
  [quando o protótipo não basta](quando-o-prototipo-nao-basta.md).

---

## 8. Dados de clientes e LGPD

- Colete só o que precisa para a tarefa. Pedido de bolo não precisa de CPF.
- Diga na página o que é guardado e para quê, com um contato para a pessoa pedir a exclusão.
- Senhas, cartões e documentos nunca passam pelo chat da IA.
- Detalhes em [privacidade](../comunidade/privacidade.md) e [segurança](../historico/05-permissoes-e-seguranca.md).

---

## 9. O que registrar

| Arquivo | O que anotar |
|---|---|
| `PASSAGEM.md` | endereço do site, como atualizar, o próximo passo |
| `docs/decisoes.md` | por que essa hospedagem, o que ficou para depois |
| `.agente-local/custos.md` | domínio, planos e serviços pagos, com data e valor |
| `.agente-local/perfil.md` | tom de voz do negócio, cores e referências de que a pessoa gosta |
