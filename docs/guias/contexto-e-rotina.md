# Contexto e rotina: terminar dentro do tempo e do plano

A biblioteca do Kanex Snowball tem centenas de skills, especialistas e ferramentas. Uma conversa trabalha melhor com
pouco: o perfil da pessoa, a etapa atual e os arquivos daquela tarefa. Este guia mostra a rotina que mantém o
projeto andando sem estourar o plano da IA nem o tempo de quem cria.

Complementa a [economia de tokens](economia-de-tokens.md), que trata dos comandos e do painel de uso.

---

## 1. O que pesa e o que não pesa

| Não pesa | Pesa |
|---|---|
| ter uma skill ou um script salvo no disco | instruções carregadas na conversa |
| a biblioteca inteira instalada no computador | arquivos grandes abertos por inteiro |
| ferramentas que rodam fora do chat (render, cálculo, conversão) | saídas longas coladas na conversa |
| o `PASSAGEM.md` no projeto | muitos especialistas chamados ao mesmo tempo |
| | conectores e servidores MCP ligados sem uso |

---

## 2. A rotina de cada sessão

1. **Abrir.** Leia `PASSAGEM.md` e o perfil. Defina um resultado que dê para conferir no fim, por exemplo
   "a página de preços abre no celular".
2. **Achar o recurso certo.** Busque em vez de carregar tudo:
   `snowball search "transcrição"` ou, sem a CLI, `python ferramentas/recursos.py buscar "transcrição"`.
   Isso devolve poucos candidatos.
3. **Instalar só o necessário.** Instale o pacote ou a skill da tarefa dentro do projeto.
4. **Delegar com critério.** Chame um especialista quando uma leitura independente ou uma especialidade resolve um
   problema que dá para ver. Dê a ele um arquivo de entrada, o resultado esperado e o critério de aceite.
5. **Deixar o pesado fora do chat.** Render, comparação e cálculo rodam em ferramentas locais. Peça um resumo com o
   caminho do log, em vez de imprimir a saída inteira.
6. **Fechar.** Registre no `PASSAGEM.md` a última versão aprovada, a decisão do dia e o primeiro teste da próxima
   sessão.

Se a IA chegar ao limite no meio, ninguém fica preso: a pessoa continua à mão ou abre a mesma passagem em outra IA.

---

## 3. Medir para melhorar

Depois de dois ou três pilotos de tamanho parecido, compare:

| Medida | Exemplo |
|---|---|
| minutos até o resultado | 40 min |
| tentativas até aprovar | 3 |
| uso informado pelo provedor | 18% da janela semanal |
| defeitos que sobraram | legenda fora de sincronia no fim |

Ajuste só a parte do processo que gerou retrabalho. Mudar tudo de uma vez esconde o que funcionou.

---

## 4. Filas de trabalho (lotes)

Para tarefas em série, como legendar 30 vídeos ou gerar 50 fichas:

- cada item tem um identificador e um resultado por tentativa;
- a fila roda fora da janela de chat, num terminal separado;
- um item só avança quando o arquivo de que ele depende existe e foi conferido;
- se algo falhar, retome aquele item e preserve as saídas já aprovadas.

O pacote `lotes-e-contexto` traz skills para isso: `snowball install pack lotes-e-contexto`.

---

## 5. Sinais de que a sessão passou do ponto

- a IA começa a repetir perguntas já respondidas;
- respostas ficam lentas ou genéricas;
- você já não lembra qual era o objetivo da sessão.

Nesses casos: registre a passagem, feche e comece uma conversa nova. Quase sempre é mais rápido do que insistir.
