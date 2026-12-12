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

## Não faça

- colar chave no chat;
- testar com dados reais de clientes;
- instalar sem autorização.
