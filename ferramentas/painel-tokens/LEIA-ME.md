# Painel de tokens (local)

Mostra quanto a sua IA de terminal gastou: tokens de entrada, saída e cache, por dia, hora, modelo e sessão;
quanto custaria se fosse pela API; quais ferramentas, servidores MCP e skills foram usados; e o que dá para
melhorar. **Nada sai do seu computador**: não há servidor, conta nem envio. O resultado é um arquivo HTML.

## Como usar

```sh
python ferramentas/painel-tokens/painel.py            # últimos 30 dias; abre no navegador
python ferramentas/painel-tokens/painel.py --dias 7
python ferramentas/painel-tokens/painel.py --json     # só os números
```

A página fica em `~/.kanex-snowball/painel-tokens.html`. Rode de novo para atualizar.
Precisa só do Python 3.9 ou mais novo, sem instalar nada.

## De onde vêm os dados

| Fonte | Onde fica | Lido? |
|---|---|---|
| Claude Code (terminal, VS Code, JetBrains, app) | `~/.claude/projects/**/*.jsonl` | sim |
| Outra pasta de registros do Claude Code | `--pasta <caminho>` (pode repetir) | sim |
| Chat no navegador ou no celular | fica nos servidores do serviço | não: não existe registro local |

O painel lê só os números de uso e os **nomes** das ferramentas. Não copia o texto das conversas para a página.

## O que cada número quer dizer

| Número | Significado |
|---|---|
| Entrada nova | texto que a IA leu pela primeira vez nesta resposta |
| Gravado no cache | texto guardado para ser relido mais barato depois |
| Lido do cache | texto relido do cache, que custa cerca de 1/10 a 1/20 da entrada nova |
| Saída | o que a IA escreveu, incluindo o raciocínio |
| Maior contexto | o maior tamanho de conversa que a IA precisou carregar numa resposta |
| Custo se fosse pela API | estimativa com `precos.json`; no plano Pro ou Max você paga a assinatura |

## Preços

Ficam em `precos.json`, em US$ por milhão de tokens, com a data da última conferência. Quando a tabela oficial
mudar, edite o arquivo. Modelos que não estão na tabela usam o preço `padrao` e aparecem num aviso no painel.
