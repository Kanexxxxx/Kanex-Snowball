# Como adicionar um item ao catálogo

Cada arquivo `.txt` desta pasta é um setor (veja `../setores.json`). Cada linha é um item, com campos separados por ` ¦ `:

```
id ¦ nome ¦ tipo ¦ custo ¦ licença ¦ site oficial ¦ comando oficial de instalação ¦ requisitos ¦ para que serve
```

| Campo | Regras |
|---|---|
| `id` | minúsculas e hífens, único no catálogo inteiro. Se existir um ícone com esse nome no Simple Icons, ele é usado. Para outro ícone: `id@icone`. |
| `tipo` | `programa`, `cli`, `biblioteca`, `framework`, `servico`, `plataforma`, `modelo`, `mcp`, `extensao` |
| `custo` | `g` grátis · `gl` grátis com limite · `p` pago |
| `licença` | identificador SPDX (`MIT`, `Apache-2.0`, `GPL-3.0`…) ou `proprietária` |
| `site` | sempre o endereço **oficial**, nunca um espelho |
| `instalar` | o comando que a documentação oficial manda usar. Se não houver, escreva `site oficial` |
| `requisitos` | sistema, memória, placa de vídeo (VRAM), conta, CNPJ… |
| `para que serve` | uma frase concreta. Nada de "solução completa e inovadora". |

Linhas que começam com `#` são comentários. Depois de editar, rode `python -I ferramentas/gerar_vitrine.py`.
