# Máquina de estados

Quando o personagem tem `if pulando and not atacando and not morto…`, é hora de estados.

**Versão simples (enum), suficiente para a maioria dos jogos pequenos:**
```gdscript
enum Estado { PARADO, ANDANDO, NO_AR, MORTO }
var estado := Estado.PARADO
func _physics_process(delta: float) -> void:
    match estado:
        Estado.PARADO, Estado.ANDANDO: _no_chao(delta)
        Estado.NO_AR: _no_ar(delta)
        Estado.MORTO: return
func mudar(novo: Estado) -> void:
    if novo == estado: return
    estado = novo
    $Anim.play(Estado.keys()[novo].to_lower())
```

**Versão por nós, quando cada estado tem muito código:** um nó `Estados` com um filho por estado, cada filho
com `entrar()`, `sair()`, `fisica(delta)` e um sinal `trocar(para: String)`. O nó pai repassa
`_physics_process` só para o estado ativo.

Regras:
- Toda troca passa por uma função só (`mudar`). Lá dentro, toque a animação e o som.
- Estado de morte ignora entrada e física.
- Desenhe os estados e as setas num papel antes: se uma seta não tem motivo, ela vira bug.
- Para inimigos, os mesmos estados viram IA simples: patrulhar → perseguir (viu o jogador) → atacar (perto) → voltar.
- `AnimationTree` com `AnimationNodeStateMachine` resolve só a parte visual; a lógica continua no script.
