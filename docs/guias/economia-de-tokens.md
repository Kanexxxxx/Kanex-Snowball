# Como fazer a assinatura render

A janela de contexto reúne instruções, conversa e resultados de ferramentas. Abrir um roteiro de 400 linhas para procurar uma única fala aumenta o trabalho nas próximas interações. Peça uma busca pelo nome da cena e abra só o trecho encontrado.

1. Comece com PASSAGEM.md, perfil e um objetivo por sessão.
2. Durante uma tarefa longa, use `/context` para inspecionar a ocupação. `/compact` resume o que já aconteceu. Salve decisões e arquivos importantes antes.
3. Ao concluir, atualize PASSAGEM em até 40 linhas e use `/clear` na próxima tarefa. Os arquivos do projeto continuam disponíveis.
4. Use `/usage` para ver os limites da própria assinatura, inclusive janelas de sessão e semanais quando exibidas. A porcentagem de contexto mede outra coisa. Reservar o modelo mais forte para uma decisão editorial difícil pode reduzir retrabalho.

O exemplo de statusline usa verde abaixo de 60%, amarelo até 84% e vermelho a partir de 85%. `CLAUDE_CODE_AUTO_COMPACT_WINDOW` permite definir em tokens a janela de compactação em versões compatíveis. Para começar, use o padrão do aplicativo. [Uso e custos](https://code.claude.com/docs/en/costs) · [Variáveis reconhecidas](https://code.claude.com/docs/en/env-vars)

## Ver para onde os tokens foram

Antes de cortar, meça. O painel local lê os registros que o Claude Code já guarda no seu computador e mostra,
por dia, hora, modelo e sessão: entrada, saída, cache, custo estimado pela API, ferramentas, servidores MCP e
skills usados, além de recomendações. Nada é enviado para fora.

```sh
python ferramentas/painel-tokens/painel.py
```

Detalhes em [ferramentas/painel-tokens/LEIA-ME.md](../../ferramentas/painel-tokens/LEIA-ME.md).
