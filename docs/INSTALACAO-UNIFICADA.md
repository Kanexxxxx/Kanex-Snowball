# Referência do instalador

Para a primeira sessão, use o [comando de entrada](../COMECE-AQUI.md#comece-pelo-terminal). Ele requer internet e Python 3.9+. O bootstrap publicado é um [arquivo revisável](../setup/snowball.py). O comando fixa o commit do bootstrap e confere SHA-256 antes de executá-lo.

O bootstrap pergunta onde criar o projeto e consulta a revisão atual da `main` oficial. Depois da confirmação, verifica a identidade Git de `setup/biblioteca.py` nessa revisão antes de chamá-lo. O transporte HTTPS recupera a base comum e os recursos do pacote selecionado, conferindo o tamanho e a identidade Git dos arquivos. A pasta final aparece depois que o comprovante está pronto.

## Simular ou escolher outro pacote

Partindo de um checkout ou de uma cópia revisada de [snowball.py](../setup/snowball.py), use as opções abaixo.

```sh
python setup/snowball.py MeuProjeto --simular
python setup/snowball.py MeuProjeto --sem-git --pacote descoberta --tipo geral
```

O modo de simulação é local. Git é opcional no transporte HTTPS. Em sistemas que chamam o executável de `python3`, você pode usar esse nome nos comandos da referência. O [catálogo de pacotes](../pacotes/README.md) apresenta as opções.

## Pesquisar, ampliar e reverter

Execute da raiz do projeto criado, que já inclui `setup/biblioteca.py`.

```sh
python setup/biblioteca.py --atualizar buscar "voz local"
python setup/biblioteca.py instalar . ia-local --simular
python setup/biblioteca.py instalar . ia-local
python setup/biblioteca.py reverter . RECIBO --simular
```

O recibo registra os recursos materializados. A reversão preserva arquivos com alterações locais. Se a rede cair antes da criação, repita o comando de entrada com o mesmo destino. A criação recusa uma pasta existente. Abra o assistente na pasta criada e use o [guia de compatibilidade](29-compatibilidade.md) para verificar o carregamento efetivo dos recursos.

## Diagnóstico e dependências opcionais

A detecção local informa sistema, arquitetura, RAM, CPUs lógicas, GPU quando disponível, espaço livre e executáveis. Se a GPU vier indeterminada, teste primeiro um trecho curto com CPU. Para o diagnóstico em um projeto existente, execute `python ferramentas/ambiente.py`.

FFmpeg e ffprobe entram nas tarefas que editam áudio e vídeo. A bancada de quadrinhos pode precisar de Pillow, NumPy e OpenCV em um ambiente virtual do projeto. Blender inclui seu próprio Python. Use `python setup/preparar-dependencias.py . clipes` em um projeto com o perfil correspondente para ver a prévia e `--instalar` quando decidir aplicar. [Ambiente audiovisual](25-piloto-audiovisual.md)

No Windows, para manter uma cópia parcial do kit com Git, revise [obter-kit.ps1](../setup/obter-kit.ps1) e execute `./setup/obter-kit.ps1 -Destino ./Snowball-local -Pacotes canal-dark,qa-completo` a partir da raiz do checkout. Para o pacote de jogos, use `-Tipo jogo -Pacotes jogos`.

## Manutenção do comando

Os três pontos de entrada usam exatamente a mesma linha, verificada pela suíte. Para mudar o bootstrap, publique primeiro o commit do script em uma branch do repositório oficial, calcule SHA-256 sobre os bytes do blob publicados e atualize README, guia inicial e portal juntos. Mantenha o commit do bootstrap alcançável no histórico oficial ao integrar a mudança.
