# Quando a biblioteca ainda não tem o que você precisa

Às vezes nenhuma skill, agente ou modelo do catálogo resolve a etapa. Este guia mostra como procurar fora **sem
instalar coisa duvidosa** e como deixar registrado o que foi encontrado, para a próxima pessoa não repetir a busca.
Quem executa é o especialista `pesquisador-de-ferramentas`.

## Antes de procurar fora

1. Escreva a função em uma frase: entrada, saída e restrição ("foto de celular → fundo removido, sem enviar a foto").
2. Anote o ambiente (sistema, memória, placa de vídeo ou só celular), a privacidade exigida, o tempo e o orçamento.
3. Diga qual arquivo ou resultado vai provar que a ferramenta funcionou.
4. Procure em `recursos/`, `models/`, `pacotes/` e no catálogo externo (`snowball search "<termo>"` ou `python3 ferramentas/recursos.py`).

Uma linha do catálogo externo indica que o nome existe e onde está a fonte oficial. Isso **não** quer dizer que foi
testado para instalar.

## Comparar opções

Guarde duas opções sempre que existirem.

| Campo | O que anotar |
|---|---|
| Origem | site ou repositório oficial e versão |
| Licenças | do código, dos pesos (se for IA) e do que ela gera |
| Manutenção | última atualização, se ainda recebe correções |
| Custo | grátis, grátis com limite ou pago; se pede cartão |
| Recursos | memória, espaço, placa de vídeo |
| Dados | o que é enviado para fora |
| Resíduo | o que fica no computador depois de desinstalar |

Separe o que você **observou** do que o fornecedor **promete**. Em projeto que vende, confira se a licença permite
o uso escolhido. Leia scripts e dependências antes de recomendar.

## Se… então

| Se… | Então |
|---|---|
| a ferramenta pede cartão ou cadastro | peça autorização antes |
| a licença não é clara | não use em projeto comercial |
| um script pequeno resolve | prefira o script a instalar algo grande |
| fazer à mão leva poucos minutos | talvez seja melhor fazer à mão |
| nada serve agora | registre e adie a etapa |

## Decidir e registrar

A decisão pode ser: instalar, criar um script menor, fazer à mão ou adiar. Antes de decidir, rode uma amostra
representativa. Instale só no projeto ou num ambiente isolado, e só com autorização.

Anote em `docs/regras.md` do projeto o comando que dá para repetir e o que de fato aconteceu. No índice público,
cadastre só campos que podem ser publicados (nada de caminhos pessoais, chaves ou dados de clientes).
