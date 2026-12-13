# Testes

Jogo pequeno não precisa de suíte enorme, mas as **regras** que não podem quebrar merecem teste:
dano, pontuação, inventário, save/load, geração de fase.

- Frameworks da comunidade com licença MIT: **GUT** (Godot Unit Test) e **gdUnit4**. Instale pela AssetLib
  do editor e confira a versão compatível com o seu Godot.
- Separe regra de apresentação: uma classe `Inventario` (só dados e lógica) é testável; um nó cheio de
  `$Sprite` e `$Anim` não é.
- Exemplo no estilo GUT:
  ```gdscript
  extends GutTest
  func test_dano_nao_deixa_vida_negativa():
      var v := Vida.new(3)
      v.receber(5)
      assert_eq(v.atual, 0)
  ```
- Rode pela linha de comando para conferir antes de exportar (veja `linha-de-comando.md`).
- Teste manual que conta: alguém de fora jogando sem você explicar nada. Anote onde a pessoa travou.
