# Só com o celular

> Para a IA: muita gente chega aqui só com o celular e uma IA gratuita. Diga **cedo** o que dá para fazer no
> aparelho e o que não dá, antes de a pessoa investir horas num caminho que o celular não sustenta. Não prometa
> "app completo" para quem não tem onde rodar um servidor.

---

## 1. Três caminhos, conforme a ideia

| A ideia precisa de… | Dá para fazer só no celular? | Caminho |
|---|---|---|
| **Mostrar e receber contato**: cardápio, portfólio, página de serviço, link na bio, botão de WhatsApp | **Sim, de graça** | seção 2: página publicada no GitHub Pages |
| **Guardar respostas simples**: pedidos, inscrições, lista de espera | **Sim, de graça** | seção 3: página + Formulários Google + planilha |
| **Login, banco de dados próprio, pagamento automático, várias pessoas mexendo ao mesmo tempo** | **Não de forma confiável** | seção 4: o que fazer até ter um computador |

Diga em uma frase em qual caminho a pessoa está. Exemplo: "Para vender marmita, a página com o cardápio e o botão
do WhatsApp resolve a primeira fase, e isso dá para publicar hoje pelo celular, sem pagar nada."

---

## 2. Publicar uma página pelo celular (GitHub Pages, grátis)

Funciona no navegador do celular (Chrome ou Safari). Leva uns 15 minutos na primeira vez. Não precisa salvar
arquivo nenhum no aparelho: o código vai direto da conversa para o GitHub.

1. **Peça à IA a página inteira num bloco só**, começando com `<!doctype html>`. Peça também: "sem links para
   arquivos que eu não tenho; imagens só por link ou nenhuma".
2. **Crie uma conta** em github.com (e-mail e senha; é grátis). Se o site abrir na versão para celular e algum
   botão não aparecer, use o menu do navegador e marque **"Versão para computador"**.
3. **Crie o repositório**: botão **+** no alto → **New repository** → nome curto sem espaço (ex.: `marmita-da-fer`)
   → marque **Public** → **Create repository**.
4. **Crie o arquivo da página**: na página do repositório, toque em **creating a new file** (ou **Add file** →
   **Create new file**). No nome, escreva exatamente `index.html`.
5. **Cole o código**: volte à conversa, toque em "copiar" no bloco de código, volte ao GitHub, toque na área grande
   e cole.
6. **Salve**: botão **Commit changes** → **Commit changes** de novo.
7. **Ligue o site**: **Settings** (engrenagem) → no menu, **Pages** → em *Branch* escolha **main** e **/(root)** →
   **Save**.
8. **Espere 1 a 2 minutos** e recarregue a página de Settings → Pages. Vai aparecer o endereço, no formato
   `https://seu-usuario.github.io/marmita-da-fer/`. Abra e confira.
9. **Para mudar algo depois**: abra `index.html` no repositório → lápis (✏️) → apague tudo, cole a versão nova →
   **Commit changes**.

**Deu errado?**
- Página em branco: o código colado ficou incompleto. Peça à IA de novo, "num bloco só".
- Erro 404: espere mais 2 minutos; confira se o arquivo se chama `index.html` (minúsculo, sem espaço).
- Acentos estranhos: peça à IA para incluir `<meta charset="utf-8">`.

**Alternativa sem conta no GitHub:** Netlify Drop (app.netlify.com/drop) publica arrastando uma pasta. No celular,
nem todo navegador deixa escolher uma pasta. Se o seu deixar, funciona. Se não, use o caminho acima.

---

## 3. Guardar pedidos sem servidor (Formulários Google)

1. Crie um formulário em forms.google.com com os campos do pedido (nome, bairro, item, quantidade).
2. Em **Respostas**, ligue **Vincular ao Planilhas**: cada pedido vira uma linha.
3. Na página, ponha um botão "Fazer pedido" com o link do formulário (ou o botão do WhatsApp com a mensagem pronta,
   que muitas vezes basta).
4. Não peça CPF, endereço completo nem dado de cartão no formulário. Endereço se combina no WhatsApp.

---

## 4. Quando a ideia precisa de login, banco ou pagamento automático

Seja honesto: o celular sozinho não é um bom lugar para construir e manter um sistema assim. Ofereça, nesta ordem:

1. **Começar pela versão manual que já entrega valor**: página + WhatsApp + planilha. A maioria das ideias valida
   assim, e a pessoa aprende o que o sistema realmente precisa fazer.
2. **Um arquivo de demonstração** que roda no navegador (sem servidor), para mostrar a ideia a alguém. Deixe claro
   que é uma demonstração: nada fica salvo para outras pessoas e não serve para cobrar.
3. **Quando houver computador** (próprio, emprestado, de uma lan house, de um telecentro ou da escola), seguir o
   [comece aqui](../comecar/comece-aqui.md) e o guia [quando o protótipo não basta](quando-o-prototipo-nao-basta.md).
4. **Ambientes de programação na nuvem** abrem pelo navegador, mas são pensados para tela grande e costumam ter
   limite gratuito por mês. Mencione como opção, com o custo, e só se a pessoa quiser.

Cobrança: até ter o sistema, use link de pagamento ou Pix manual do próprio banco ou da maquininha. Não monte
"pagamento automático" dentro de uma página publicada pelo celular.

---

## 5. Etapa 3 pelo celular

Mande o link da página para três pessoas que se parecem com o público (não só família) e pergunte uma coisa
específica: "você pediria? o que faltou para pedir?". Roteiro completo em
[mostrar para alguém](mostrar-para-alguem.md).
