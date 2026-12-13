# Shaders

Shader é um pequeno programa que roda na placa de vídeo para cada pixel. No Godot, crie um `ShaderMaterial`
no nó e um arquivo `.gdshader`. Para quem não quer código, o editor visual (`VisualShader`) faz o mesmo com blocos.

Flash branco ao levar dano (2D):
```glsl
shader_type canvas_item;
uniform float flash : hint_range(0.0, 1.0) = 0.0;
void fragment() {
    vec4 cor = texture(TEXTURE, UV);
    COLOR = vec4(mix(cor.rgb, vec3(1.0), flash), cor.a);
}
```
No script: `material.set_shader_parameter("flash", 1.0)` e um `Tween` de volta a 0.

Ideias que rendem muito com pouco: contorno de sprite, dissolver (ruído + limiar), ondulação de água,
tela tremendo ou com cor alterada no `CanvasLayer` final, vento na grama (deslocar vértices pelo `TIME`).

Regras:
- Um material compartilhado muda todos os nós que o usam. Para valor por instância, marque o recurso como
  "Local to Scene" ou use `instance uniform` (3D).
- Shader pesado em tela cheia derruba celular: teste no aparelho alvo.
- Shader de terceiros (por exemplo, de sites de shaders): confira a licença antes de copiar.
