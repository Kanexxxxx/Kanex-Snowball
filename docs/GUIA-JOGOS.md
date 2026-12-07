# Guia de Desenvolvimento de Jogos — Kanex Snowball

Aplica-se a jogos Web (HTML/JS), Godot, Roblox (Luau) e pipelines 3D no Blender.

## Princípio central: provar o jogo antes de comprar assets
1. **Crie o projeto com o motor escolhido:**
   `python ferramentas/novo_projeto.py MeuJogo --tipo jogo --pacote jogos --motor web|godot|roblox`
2. **Valide o loop mínimo jogável primeiro:**
   - Objetivo compreensível em segundos.
   - Controles responsivos e feedback imediato.
   - Condição clara de **vitória**, condição clara de **derrota** e **reinício limpo** sem estado corrompido.
3. **Orçamento e escopo em projetos solo:**
   - Mantenha `docs/ESTADO.md` (progresso real por sistema) e `docs/decisoes.md` (o que entrou e o que ficou fora).
   - Congele compras de plugins ou pacotes pagos até a mecânica central funcionar e divertir.
4. **Pipeline 3D econômico (quando aplicável):**
   - Conceito/referência → bloco/malha inicial (manual ou geração 3D assistida) → retopologia, UV e rigging limpos no **Blender** → exportação e teste de desempenho no motor alvo.
5. **Honestidade de testes:** distinguir claramente entre "estrutura criada no disco" e "partida executada no motor real (navegador, Godot ou Roblox Studio)".
