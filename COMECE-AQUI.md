# Seu primeiro projeto

**Só tem celular ou uma IA no navegador?** Copie o [prompt inicial](templates/primeira-conversa.md). Peça um briefing, um piloto ou uma lista de cortes e salve a resposta para continuar no editor ou em outro dispositivo. Para instalar e rodar scripts, confirme se tem terminal local ou remoto. [Escolher ambiente](docs/19-ia-editor-e-dispositivo.md)

**Quer baixar apenas seus pacotes?** Veja [a instalação seletiva](docs/02-instalacao-passo-a-passo.md#baixar-apenas-o-necessário) antes de extrair o ZIP.

**Escolha sua rota.** Para um canal, siga o piloto de vídeo. Para criar um jogo ou outro projeto, faça o diagnóstico e a instalação abaixo e, na primeira conversa, diga o que deseja construir. Um exemplo: “Quero um jogo de exploração no Godot. Faça uma pergunta por vez e me ajude a testar a primeira missão.” A pasta será criada com o perfil e os modelos dessa rota. Se quiser criar pela linha de comando, use `python ferramentas/novo_projeto.py ../MeuJogo --tipo jogo` ou `--tipo geral`, abra essa pasta e digite `claude`. Para modelos adicionais volte à biblioteca e consulte [o índice](modelos/README.md).

**macOS ou Linux?** Siga a rota do seu sistema no [guia de instalação](docs/02-instalacao-passo-a-passo.md) e volte ao passo 4. Os passos 1 e 2 abaixo são para Windows.

1. No GitHub, clique em **Code → Download ZIP**. Extraia tudo em Documentos. Abra a pasta que contém este arquivo. Clique na barra de endereço do Explorador, digite `powershell` e pressione Enter.
2. Confira o que já está instalado. Cada comando abaixo ocupa uma linha. Se o Windows bloquear o script, revise o arquivo baixado e desbloqueie apenas esse arquivo em Propriedades.

   ```powershell
   .\setup\verificar-ambiente.ps1
   .\setup\instalar-windows.ps1
   ```

   Responda S apenas para o que deseja instalar. Para conversar, comece com Git e Claude Code. Para montar o piloto, acrescente Python e FFmpeg. Node serve para os hooks opcionais. Feche e reabra o terminal na mesma pasta após instalar.
3. Digite `claude`. Na primeira abertura, confirme que reconhece a pasta e entre com a conta da sua assinatura Claude. Escolha o login da assinatura para utilizar seu plano. Uma chave da Console usa cobrança de API.
4. Cole **“Diretor, eu tenho uma ideia. Faça uma pergunta por vez e me ajude a escolher o primeiro teste.”** Tenha à mão um link do seu canal e um vídeo que você gostaria de estudar.
5. O Diretor cria a pasta do canal. Quando ele mostrar o caminho, abra um terminal **dentro dessa nova pasta**, digite `claude` e peça **“Leia a PASSAGEM e continue meu piloto.”** Confira o perfil e escolha uma das duas melhorias propostas.
6. Aprove o roteiro quando estiver satisfeito. Entregue as imagens e a narração autorizadas que o Diretor pedir. O resultado fica em `prontos/` com MP4, ficha técnica e texto de postagem. Assista no celular com som antes de publicar manualmente.

**Se travar:** “comando não reconhecido” costuma exigir reabrir o terminal. Se continuar, execute o verificador e consulte [instalação](docs/02-instalacao-passo-a-passo.md). Sem referência acessível, envie uma transcrição e quadros que você tenha permissão para usar.

**Teste técnico opcional.** Na pasta do canal, rode `python ferramentas/piloto_local.py fila/teste-tecnico` (no macOS/Linux use `python3`). O kit gera dois quadros coloridos com um tom de teste, monta o MP4 e extrai quatro imagens. Assim você identifica um problema de instalação antes de gastar tempo gravando voz.

**Jogo com motor conhecido.** Acrescente `--motor web`, `--motor godot` ou `--motor roblox` a `--tipo jogo`. Na rota web, abra modelos/jogos/index.html na nova pasta para testar a partida. Para outros motores, mantenha o motor indefinido e peça ao Diretor para implementar a mecânica no ambiente escolhido.
