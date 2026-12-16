---
name: mapa-de-plugin
description: Mapear um plugin ou MCP por tarefa e escopo.
---

# Mapear um plugin ou conector (MCP) antes de usar

Plugins e conectores dão à IA acesso a outros serviços. Antes de ligar um, saiba **o que ele lê, o que ele pode
mudar e quanto custa manter**.

## Quando usar

- Antes de instalar um plugin, extensão ou servidor MCP.

## Passos

| Registre | Pergunta |
|---|---|
| Versão e fonte | é oficial? quem mantém? |
| Dados acessíveis | o que ele consegue ler? |
| Escrita | o que ele consegue criar, mudar ou apagar? |
| Credenciais | que chave pede e onde ela fica? |
| Custo | grátis, limite, pago? |

Depois, teste com dados inventados e configuração do projeto (não global). Compare com fazer a etapa à mão.

## Se… então

| Se… | Então |
|---|---|
| pede acesso amplo para uma tarefa pequena | procure opção mais restrita |
| a fonte não é oficial | leia o código antes ou não use |
| fazer à mão leva 5 minutos por semana | talvez não valha o conector |

## Entrega

Mapa do plugin e resultado do teste, salvos no arquivo da etapa.

## Exemplo

Pessoa quer ligar um conector de agenda à IA para marcar horário de manicure.

| Registre | Resposta |
|---|---|
| Versão e fonte | 1.4.2, publicado pelo próprio fornecedor da agenda |
| Lê | todos os eventos de todas as agendas da conta |
| Escreve | cria, muda e apaga eventos |
| Credencial | login pelo navegador; o token fica no gerenciador de segredos do sistema |
| Custo | grátis até 100 chamadas por dia |

O acesso é amplo para uma tarefa pequena, então foi criada uma agenda separada, só de atendimentos, e o conector
ficou limitado a ela. No teste, com três clientes inventados, a IA marcou dois horários e recusou o terceiro, que
caía em cima de outro. Fazer à mão levava 15 minutos por dia, e o conector ficou.

## Como conferir

- [ ] O mapa responde às cinco perguntas, sem "não sei".
- [ ] O teste usou só dados inventados.
- [ ] A configuração está no projeto, não na configuração global.
- [ ] A pessoa autorizou a instalação depois de ver o mapa.

## Não faça

- colar chave no chat;
- testar com dados reais de clientes;
- instalar sem autorização.
