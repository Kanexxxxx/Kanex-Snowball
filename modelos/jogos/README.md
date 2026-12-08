# Reutilizar uma mecânica em jogos diferentes

Abra index.html no navegador para jogar **Arquivo da maré** offline. Encontre três pares em seis tentativas para acender o farol. Se a maré cobrir as pistas, use Recomeçar para embaralhar o tabuleiro e recuperar as seis tentativas. estado.js separa a regra de progresso da apresentação. Uma partida tem metas e cada evento conta uma única vez. No jogo de memória um par é um evento. Numa corrida, use identificadores dos checkpoints. Numa missão de exploração, use os lugares visitados.

**Godot 4:** anexe objetivo.gd a um Node da fase, escolha alvo no Inspector e chame registrar com o identificador estável de cada item coletado. Conecte o sinal concluido à mudança de fase.

**Roblox Studio:** crie um ModuleScript com Objetivo.luau. Em um Script do servidor, use `local rodada = require(caminho.Objetivo).novo(3)`. Depois de validar a coleta no servidor, chame `rodada.registrar("item-1")`. Use o terceiro retorno para finalizar a partida. Crie instâncias independentes para jogadores ou rodadas independentes.

**Teste em qualquer motor:** registre o mesmo item duas vezes, cumpra a última meta, tente um evento após o fim e reinicie a rodada. Registre resultado observado, motor e versão. Para um projeto em outro motor, porte as regras e rode os mesmos quatro testes.
