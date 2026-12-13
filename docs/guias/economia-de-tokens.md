# Economia de tokens: fazer a assinatura render

Toda IA lê uma "janela de contexto" a cada resposta: as instruções, a conversa inteira e tudo o que as ferramentas
devolveram. Quanto mais coisa ali, mais lenta e mais cara fica cada resposta, e mais cedo você bate no limite do plano.
Este guia mostra como gastar menos sem perder qualidade.

**Token** é o pedaço de texto que a IA conta para medir uso. Em português, uma palavra dá em média um ou dois tokens.

---

## 1. As cinco regras que mais economizam

1. **Um objetivo por sessão.** "Hoje: o botão do WhatsApp funcionando." Terminou, feche e comece outra conversa.
2. **Comece pela passagem, não pelo histórico.** Abra `PASSAGEM.md` e o perfil, e não a conversa antiga inteira.
3. **Procure antes de abrir.** Abrir um roteiro de 400 linhas para achar uma fala pesa em todas as respostas
   seguintes. Peça uma busca pelo nome da cena e abra só o trecho encontrado.
4. **Guarde decisões em arquivo.** O que está em `docs/decisoes.md` não precisa ser repetido na conversa.
5. **Modelo forte só onde vale.** Use o modelo mais capaz para uma decisão difícil (estrutura, roteiro, arquitetura)
   e um mais leve para tarefas repetitivas, como renomear arquivos ou revisar vírgulas.

---

## 2. No Claude Code

| Comando | Para quê |
|---|---|
| `/context` | ver quanto da janela já está ocupado |
| `/compact` | resumir o que já aconteceu e liberar espaço. Salve decisões e arquivos importantes antes |
| `/clear` | começar limpo para a próxima tarefa; os arquivos do projeto continuam lá |
| `/usage` | ver os limites da sua assinatura, inclusive as janelas de sessão e semanais, quando aparecem |

A porcentagem de contexto e o limite da assinatura medem coisas diferentes: o primeiro é o tamanho da conversa
atual; o segundo, quanto você já usou no período.

Ao concluir, atualize `PASSAGEM.md` em até 40 linhas e use `/clear`.

O exemplo de barra de status do kit usa verde abaixo de 60% de contexto, amarelo até 84% e vermelho a partir de 85%.
A variável `CLAUDE_CODE_AUTO_COMPACT_WINDOW` permite ajustar em tokens o ponto da compactação automática nas versões
que a reconhecem. Para começar, fique com o padrão do aplicativo.
Documentação oficial: [uso e custos](https://code.claude.com/docs/en/costs) ·
[variáveis reconhecidas](https://code.claude.com/docs/en/env-vars).

---

## 3. Em outras IAs e no navegador

- **ChatGPT, Gemini, DeepSeek e outros chats:** abra uma conversa nova por tarefa e cole o resumo de passagem no
  começo. Conversas muito longas ficam mais lentas e a IA passa a esquecer o começo.
- **Projetos e Gems:** quando a ferramenta deixar fixar arquivos num projeto, fixe só `AGENTS.md`, `PASSAGEM.md` e o
  perfil. O resto, anexe quando precisar.
- **No celular:** prefira pedir "me mande só o trecho que muda" em vez do arquivo inteiro de novo.
- **Cursor, Codex, Gemini CLI, Antigravity:** a mesma lógica vale. Cada um tem o seu jeito de ver o uso, então
  consulte a documentação da ferramenta que você usa.

---

## 4. Ver para onde os tokens foram

Antes de cortar, meça. O painel local lê os registros que o Claude Code já guarda no seu computador e mostra, por
dia, hora, modelo e sessão: entrada, saída, cache, custo estimado pela API, ferramentas, servidores MCP e skills
usados, além de recomendações. Nada é enviado para fora.

```sh
python ferramentas/painel-tokens/painel.py
```

Detalhes em [ferramentas/painel-tokens/LEIA-ME.md](../../ferramentas/painel-tokens/LEIA-ME.md).

**O que costuma aparecer no painel e o que fazer:**

| Sinal | Causa provável | Ajuste |
|---|---|---|
| uma sessão muito maior que as outras | conversa que nunca foi fechada | dividir por objetivo e usar `/clear` |
| leitura de arquivos dominando a entrada | arquivos grandes abertos inteiros | buscar antes, abrir só o trecho |
| muitas skills carregadas | pacote amplo demais para a tarefa | instalar só as skills do pacote que você usa |
| modelo caro em tarefa simples | modelo padrão nunca trocado | escolher um modelo mais leve para tarefas repetitivas |

---

## 5. O que não vale economizar

- **Testar o resultado.** Abrir a página ou rodar o jogo custa pouco perto de refazer algo que não funcionava.
- **Ler a instrução do projeto.** `AGENTS.md` evita respostas genéricas que depois precisam ser refeitas.
- **Registrar a passagem.** Dez linhas bem escritas poupam uma sessão inteira de "onde paramos?".
