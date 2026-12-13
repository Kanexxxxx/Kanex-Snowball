# A primeira conversa e como retomar

Este texto é para você que vai usar o Kanex Snowball com uma IA, e para a IA que vai conversar com você.
Ele mostra como a primeira conversa funciona, o que você ganha respondendo às perguntas e como voltar outro dia
sem começar do zero.

---

## 1. Como começar

Você não precisa saber o nome de nenhuma ferramenta. Conte a ideia do jeito que contaria a um amigo.

| Você escreve | A IA deve responder com |
|---|---|
| "ATIVAR SNOWBALL" | uma pergunta curta: qual ideia você quer tirar do papel |
| "quero um canal sem aparecer" | uma frase mostrando que entendeu e **uma** pergunta, por exemplo: é para ensinar algo, contar histórias ou mostrar um processo? |
| "não sei o que fazer, mas quero criar algo" | perguntas sobre o que você gosta de fazer ou o que te irrita no dia a dia |
| um print, link ou áudio | o que ela observou nele, em uma frase, e o que você quer manter ou mudar |

Se a IA começar descrevendo pastas, listando comandos ou fazendo cinco perguntas de uma vez, diga
"uma pergunta por vez, por favor". Ela foi orientada a fazer assim (veja a regra zero em `AGENTS.md`).

---

## 2. O que a IA vai querer saber

Não é um formulário. Ela descobre isto aos poucos, pulando o que você já contou:

1. **O quê:** a ideia em uma frase.
2. **Para quem:** uma pessoa real que vai usar, comprar ou assistir.
3. **Como saber que deu certo:** o primeiro sinal concreto, como "10 pedidos" ou "um amigo jogou até o fim".
4. **O que você já tem:** fotos, textos, conta, logo, tempo por semana.
5. **Seu gosto:** duas referências de que você gosta e uma de que não gosta.
6. **Seus limites:** dinheiro (pode ser zero), equipamento e o que você **não** quer fazer.

Com os três primeiros, ela já propõe o primeiro passo. O resto aparece no caminho.

**Se você não souber responder**, diga "sei lá". A IA deve oferecer duas opções concretas, com prós e contras,
para você escolher. Ela não decide sozinha nome, público nem estilo.

---

## 3. Um exemplo de começo bom

> **Pessoa:** quero ensinar violão pela internet
>
> **IA:** Ensinar violão online. Você pensa em aulas para quem nunca pegou no instrumento, ou para quem já toca e quer aprender músicas específicas?
>
> **Pessoa:** quem nunca pegou
>
> **IA:** Começar do zero, então. Como você saberia que deu certo no primeiro mês: alunos pagando, ou alguém conseguindo tocar a primeira música com a sua aula?

Repare: uma pergunta por vez, cada resposta mostra que entendeu, e nenhuma palavra técnica.

---

## 4. O que fica guardado

Num projeto com pasta, a IA mantém estes arquivos atualizados para não perguntar a mesma coisa duas vezes:

| Arquivo | O que guarda | Vai para o GitHub? |
|---|---|---|
| `PASSAGEM.md` | onde paramos, como conferir o último resultado, o próximo passo | sim, se você quiser |
| `.agente-local/perfil.md` | seu idioma, o nível de detalhe que prefere, gostos, o que você prefere fazer à mão | não, é privado |
| `.agente-local/decisoes.md` | o que foi decidido e por quê | não |
| `.agente-local/custos.md` | o que foi gasto ou assinado | não |

As preferências mudam de projeto para projeto: você pode querer humor seco num canal e voz direta num treinamento.
A IA pergunta antes de reaproveitar o perfil de um projeto em outro.

**No celular, sem pasta:** ao terminar cada etapa, a IA escreve um **resumo de passagem** curto. Salve-o
(nas notas do celular, por exemplo) e cole no começo da próxima conversa.

---

## 5. Como retomar outro dia

1. Abra a conversa nova dentro da pasta do projeto, ou cole o resumo de passagem.
2. A IA lê os arquivos em silêncio e pergunta algo como: "Paramos no botão do WhatsApp. Seguimos daí ou mudou algo?"
3. Responda só o que mudou.

Pode até ser outra IA. Claude, ChatGPT, Gemini ou outra conseguem retomar pelo `PASSAGEM.md`, sem carregar a
conversa antiga inteira. Se sumiu por semanas, tudo bem: ninguém vai cobrar, só retomar.

---

## 6. Para a IA: o que conferir antes de propor o passo

- **Uma diferença reconhecível.** Antes de construir, escreva uma frase dizendo o que tornará este resultado
  diferente de um modelo qualquer (veja [qualidade sem genérico](../essencia/qualidade-sem-generico.md)).
- **Uma tarefa observável.** Num site, o visitante consegue fazer a ação principal. Num jogo, a partida termina
  em vitória, derrota e recomeço. Num vídeo, dá para apontar causa, consequência e reação.
- **Ferramenta testada.** Antes de usar uma ferramenta nova no projeto, teste com um exemplo descartável.
- **Fontes citadas.** Em pesquisa, registre a fonte, a data e o trecho observado. De uma referência, aproveite a
  reação que ela provoca, não a forma: proponha algo próprio.
- **Biblioteca antes de improvisar.** Para uma tarefa nova, busque no catálogo (`snowball search "<tarefa>"`) antes de
  trocar de pacote ou inventar do zero.

Guias por área: [sites](../guias/sites-e-sistemas.md) · [jogos](../guias/jogos.md) ·
[negócios](../guias/negocios-e-marketing.md) · [vídeo](../guias/video-piloto.md).
