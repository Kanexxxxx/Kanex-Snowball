# Glossário

As palavras técnicas que podem aparecer numa conversa com a IA ou nos guias, explicadas em uma ou duas frases.
A IA foi orientada a evitar essas palavras ou explicá-las na hora (Lei 1 em `AGENTS.md`). Se alguma escapar sem
explicação, ela deve estar aqui. Se não estiver, peça para a IA explicar.

---

## Para todo projeto

| Palavra | O que quer dizer |
|---|---|
| **Skill** | um arquivo de instruções que ensina a IA a fazer uma tarefa bem, como "revisar um roteiro" ou "testar um site". Você instala as que precisa. |
| **Especialista (agente)** | uma IA com um papel definido, como "analista de público" ou "revisor de segurança", chamada para uma parte do trabalho. |
| **Pacote** | um conjunto de skills e especialistas pensado para um tipo de projeto, como `sites` ou `jogos`. |
| **CLI / terminal** | a janela onde se digitam comandos, como `snowball init`. No celular normalmente não existe; dá para fazer tudo pela conversa. |
| **Repositório** | a pasta do projeto guardada no GitHub, com o histórico de cada mudança. |
| **Commit** | um registro de mudança no repositório, com data e descrição. Permite voltar atrás. |
| **Branch** | uma cópia paralela do projeto onde se trabalha sem mexer na versão principal (`main`). |
| **Pull request (PR)** | o pedido para juntar as mudanças de um branch na versão principal. |
| **Deploy / publicar** | colocar no ar para outras pessoas acessarem. |
| **MVP / primeira prova** | a menor versão que já funciona e dá para mostrar a alguém. |
| **Token** | o pedaço de texto que a IA conta para medir uso. Uma palavra em português dá em média um ou dois. Ver [economia de tokens](../guias/economia-de-tokens.md). |
| **Janela de contexto** | tudo o que a IA está "lendo" naquela conversa. Quando enche, ela fica lenta e começa a esquecer o começo. |
| **Modelo** | a IA propriamente dita (por exemplo, uma versão do Claude, do GPT ou do Llama). Uns são mais capazes, outros mais baratos. |
| **MCP / conector** | uma ponte que deixa a IA usar outro serviço, como o Google Drive ou o GitHub. |
| **`PASSAGEM.md`** | o arquivo onde fica anotado onde o projeto parou e qual é o próximo passo. |

## Sites e sistemas

| Palavra | O que quer dizer |
|---|---|
| **Hospedagem** | o lugar onde o site fica guardado para abrir na internet. Há opções gratuitas, como GitHub Pages e Netlify. |
| **Domínio** | o endereço do site, como `meubolo.com.br`. Costuma ser pago por ano. |
| **Banco de dados** | onde um sistema guarda cadastros, pedidos e agendamentos. |
| **API** | a "porta" pela qual um sistema conversa com outro, como o site falando com o sistema de pagamento. |
| **Sandbox** | o modo de teste de um serviço, em que nada é cobrado de verdade. |
| **Responsivo** | que se ajusta ao tamanho da tela, do celular ao computador. |
| **Framework** | um conjunto pronto de peças para construir um site ou app (Vue, React, Nuxt…). Você não precisa escolher um. |
| **`.env`** | um arquivo no seu computador onde ficam senhas e chaves. Nunca vai para o GitHub nem para o chat. |

## Jogos e 3D

| Palavra | O que quer dizer |
|---|---|
| **Motor (engine)** | o programa onde o jogo é montado: navegador, Godot, Roblox Studio. |
| **Mecânica** | o que o jogador faz: pular, desviar, juntar, construir. |
| **Loop de jogo** | o ciclo que se repete: tentar, ganhar ou perder, tentar de novo. |
| **Asset** | qualquer peça do jogo: imagem, som, modelo 3D, fonte. |
| **Malha** | a "casca" de um modelo 3D, feita de pontos e faces. |
| **UV** | o "molde" que diz como a textura se apoia na malha. |
| **Rig** | o esqueleto que permite animar um personagem. |
| **Render** | o processo de transformar a cena 3D em imagem ou vídeo. |

## Vídeo e canal

| Palavra | O que quer dizer |
|---|---|
| **Canal faceless** | canal em que o rosto de quem apresenta não aparece. |
| **Piloto** | um vídeo curto feito para testar uma decisão (estilo, voz, ritmo) antes de produzir em série. |
| **Gancho** | o começo do vídeo, feito para a pessoa não passar adiante. |
| **Master** | o arquivo final de entrega, na melhor qualidade. |
| **QA** | a conferência do arquivo antes de publicar: imagem, som, legenda, direitos. |
| **FPS** | quadros por segundo; quanto mais, mais fluido o movimento. |
| **LUFS** | a medida de volume percebido. Plataformas pedem uma faixa para o áudio não ficar alto ou baixo demais. |
| **dBTP** | o pico máximo real do áudio; passar dele causa distorção. |
| **RPM** | receita por mil visualizações, segundo a definição do relatório da plataforma. |
| **Cofre** | a pasta de notas aberta no Obsidian. |

## Negócios

| Palavra | O que quer dizer |
|---|---|
| **Público** | as pessoas reais que vão usar, comprar ou assistir. |
| **Oferta** | o que você vende, para quem, por quanto e como pedir. |
| **Experimento** | um teste pequeno para saber se alguém quer, antes de investir. |
| **CRM** | um jeito organizado de acompanhar clientes e conversas. Pode ser uma planilha. |
| **MEI** | o cadastro de microempreendedor individual no Brasil, para quem fatura pouco. |
| **LGPD** | a lei brasileira de proteção de dados pessoais. |

## IA no seu computador

| Palavra | O que quer dizer |
|---|---|
| **IA local** | um modelo que roda no seu próprio computador, sem mandar nada para a internet. |
| **GPU / placa de vídeo** | a peça que acelera IA, jogos e 3D. |
| **VRAM** | a memória da placa de vídeo. Define o tamanho do modelo que cabe. |
| **Quantização** | uma versão "comprimida" do modelo, que ocupa menos memória e perde um pouco de qualidade. Aparece como Q4, Q8, FP8. |
| **Pesos** | o arquivo que contém o "conhecimento" do modelo. Pode ter uma licença diferente da do código. |

---

Para achar o guia certo, veja o [índice da documentação](../README.md).
