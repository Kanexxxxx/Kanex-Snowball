# Resources (dados sem código)

`Resource` é um arquivo `.tres` com dados tipados, editável no Inspetor. Separa "o que é" de "como funciona".

```gdscript
# dados_inimigo.gd
class_name DadosInimigo
extends Resource
@export var nome := "Gosma"
@export var vida := 3
@export var velocidade := 60.0
@export var textura: Texture2D
```
- Crie `gosma.tres`, `morcego.tres` pelo menu Novo Recurso. No inimigo: `@export var dados: DadosInimigo`.
- Um script de inimigo, vários arquivos de dados: balancear vira editar números, não programar.
- Cuidado: o mesmo `.tres` é compartilhado entre instâncias. Para vida que muda em jogo, copie no `_ready()`
  (`vida_atual = dados.vida`) ou use `dados.duplicate()`.
- Bom para: tipos de inimigo, itens, falas, ondas de uma fase, configuração de dificuldade.
- `ResourceSaver.save(recurso, "user://perfil.tres")` também salva progresso, mas não carregue `.tres` vindo de
  fora (download, mod): pode executar script embutido. Para dados de terceiros, use JSON.
