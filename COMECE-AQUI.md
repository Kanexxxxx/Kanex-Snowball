<div align="center">

<img src="assets/brand/guia.svg" width="100%" alt="🚀 Sua primeira sessão com o Kanex Snowball">

[🏠 Início](README.md) · [🧩 Biblioteca](recursos/README.md) · [🛡️ Segurança](SECURITY.md)

</div>

# 🚀 Sua primeira sessão com o Kanex Snowball

> Comece pela ideia. Instale somente o necessário.

| Ambiente | Primeiro passo |
|---|---|
| Chat ou celular | Orientação e planejamento; sem alegar execução local |
| Computador com terminal | Diagnóstico e instalação seletiva |
| Máquina remota | Confirme o hardware real do ambiente que executará o projeto |

**Escolha como quer começar:** [uma mensagem para a IA](#celular-ou-ia-no-navegador) ou [preparação pelo terminal](#terminal-pesquisar-e-instalar). A [instalação unificada](docs/INSTALACAO-UNIFICADA.md) está em prévia e exige validação ponta a ponta.

## Celular ou IA no navegador

Copie esta mensagem para o ChatGPT, Claude, Gemini ou outro assistente que você já use.

> ATIVAR SNOWBALL. Leia https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/ATIVAR.md. Confira primeiro se tem ambiente para preparar o projeto e siga esse protocolo. Minha ideia é ____. Minhas referências, se houver, são ____. Se estiver só no navegador, diga quais passos consigo fazer daqui.

Se a IA não acessar a página, copie o conteúdo de [AGENTE.md](AGENTE.md). Para um vídeo, diga se pretende gravar a voz, quais imagens já tem e onde quer publicar. Para outro projeto, diga o que a primeira pessoa precisa conseguir fazer. Anote orçamento e tempo quando isso mudar o plano. Aceite mensagens, prints, imagens, desenhos, áudio, vídeo, documentos, código, sites ou nenhuma referência. O primeiro resultado deve corresponder ao objetivo e ao ambiente disponíveis. Não force um formato audiovisual. Leia [o contrato de qualidade](docs/QUALIDADE-SEM-GENERICIDADE.md).

**Exemplo de pedido.** “Quero um canal sobre consertos de apartamento. Tenho um celular, uma hora por semana e gosto de vídeos que mostram o problema e a solução sem enrolar. Queria começar por uma porta que raspa.” Peça dois primeiros testes, veja qual cabe no seu tempo e diga o que soaria genérico para você. [Exemplos em mais áreas](exemplos/tres-pessoas.md)

## Terminal, pesquisar e instalar

Para o fluxo de entrada única, veja [o guia de instalação unificada](docs/INSTALACAO-UNIFICADA.md). A prévia apresenta a revisão e exige autorização antes de executar o código remoto; não instala clientes externos automaticamente. O caminho abaixo mantém a instalação seletiva convencional.

Para baixar arquivos e rodar ferramentas, tenha **Python 3.9+** e **Git** no terminal. Use [o guia de instalação](docs/02-instalacao-passo-a-passo.md) se um deles estiver faltando. FFmpeg entra quando você decidir montar um vídeo com scripts. Claude Code é opcional para quem já usa um assistente com terminal.

1. Abra [setup/biblioteca.py](setup/biblioteca.py), use **Download raw file** no GitHub e salve o arquivo em uma pasta sua. Abra o terminal nessa pasta.
2. Rode `python biblioteca.py buscar "legenda transcrição"`. O resultado mostra a revisão do catálogo e poucas opções por relevância. Use `--referencias` para incluir itens que ainda exigem conferência na origem.
3. Para um piloto use `python biblioteca.py --atualizar ativar MeuCanal canal-dark`. Em seguida leia a revisão, os agentes, as skills e as ferramentas do registro de ativação. Para uma ideia ainda indefinida use `python biblioteca.py --atualizar ativar MeuProjeto descoberta --tipo geral`. Se já escolheu o domínio, veja os outros pacotes no [catálogo por objetivo](pacotes/README.md).
4. Reabra o assistente na pasta criada. Claude Code usa `CLAUDE.md` e as skills do projeto. Outros assistentes podem ler `AGENTE.md` e `PASSAGEM.md`. Preencha os perfis reais em `.agente-local/`. Os modelos em `docs/` servem de referência para compartilhar estrutura.
5. Quando faltar algo, rode, a partir da pasta onde salvou o script, `python biblioteca.py instalar MeuCanal qa-completo --simular`. Após conferir a lista, retire `--simular`. Para uma skill individual use `python biblioteca.py instalar MeuCanal qa-narracao-sync --recurso skill --simular`. Guarde o recibo que o comando imprime.
6. Se quiser desfazer uma instalação posterior, rode `python biblioteca.py reverter MeuCanal ID_DO_RECIBO --simular`. Confira os nomes e aplique retirando `--simular`. O instalador preserva arquivos que já existiam ou foram modificados.

Se `python` estiver ausente no macOS/Linux, use `python3`. Se o GitHub estiver offline depois da primeira consulta, use `python biblioteca.py --offline buscar "legenda"`. Se precisar da revisão mais recente, use `python biblioteca.py --atualizar buscar "legenda"`. A consulta sozinha deixa uma cópia local dos índices e não muda o projeto.

## Opcional: quando o projeto envolver vídeo

Diga ao Snowball se quer edição manual ou automatizada. Para edição manual, peça a lista de cortes, a voz separada e as legendas. Para montagem local, confira FFmpeg e ffprobe e teste `python ferramentas/piloto_local.py fila/teste-tecnico` na pasta do canal. O teste usa imagens coloridas sintéticas e um tom para confirmar exportação. Antes do primeiro vídeo real, confira licença, rótulo de IA, política da plataforma e o quanto pode gastar. [Guia de vídeo](docs/10-pipeline-de-video-curto.md) · [Plataformas e riscos](docs/17-plataformas-e-riscos.md)

Para um piloto editorial, siga [o protocolo de análise, prova e revisão](docs/25-piloto-audiovisual.md). Na retomada, abra a passagem e releia o perfil criativo. Volte à biblioteca se a nova etapa precisar de outra ferramenta.
