# Retomar o desenvolvimento numa máquina nova

Este guia é para quem vai continuar o desenvolvimento do próprio Snowball num computador que ainda não tem o projeto: PC formatado, computador na nuvem ou GitHub Codespaces. Serve tanto para o fundador quanto para a IA que ele abrir lá. Quem só quer usar o Snowball deve seguir o [COMECE-AQUI.md](../comecar/comece-aqui.md).

Tudo o que o projeto precisa está no GitHub. A pasta local guardava só caches e configurações do editor.

## 1. Instale as ferramentas

| Ferramenta | Para quê | Obrigatória? |
| --- | --- | --- |
| Git e GitHub CLI (`gh`) | Clonar, criar branch, abrir PR e ver a CI | Sim |
| Python 3.9 ou mais novo | Testes, biblioteca e CLI Python. A CI testa 3.9, 3.12 e 3.14 | Sim |
| Node.js 18 ou mais novo | CLI Node (`cli/snowball.mjs`) e os testes dela | Sim |
| FFmpeg (`ffmpeg` e `ffprobe`) | Testes de vídeo da fila e do piloto | Sim, para a suíte completa |
| Go 1.23 | Compilar a CLI nativa. A CI compila e testa em todo PR que mexe em `cli/go/` | Não |
| PowerShell (Windows) | Testes que executam o `instalar.ps1`. Fora do Windows, esses testes são pulados | Não |
| Blender | Só para refazer a animação de abertura | Não |

No Windows, com o winget:

```powershell
winget install Git.Git GitHub.cli Python.Python.3.12 OpenJS.NodeJS.LTS Gyan.FFmpeg
```

No Ubuntu ou Debian (inclusive Codespaces e a maioria dos PCs em nuvem):

```sh
sudo apt-get update && sudo apt-get install -y git gh python3 nodejs ffmpeg
```

## 2. Clone o repositório

```sh
gh auth login
gh repo clone Kanexxxxx/Kanex-Snowball
cd Kanex-Snowball
```

O clone já vem na `main`, que tem todo o trabalho até a `v2.2.0`. Para a próxima tarefa, crie uma branch nova (`git switch -c nome-da-tarefa`). Para ver se há algo pendente, rode `gh pr list`.

No Codespaces, abra o repositório no GitHub, clique em **Code → Codespaces** e crie um. O terminal já vem com Git, `gh` e Python. Instale o que faltar com o comando do Ubuntu acima.

## 3. Confira que está tudo de pé

```sh
python -m unittest discover -s tests
python -I setup/empacotar_cli_python.py --conferir
sh -n setup/instalar.sh
```

O resultado esperado é `OK` no fim dos testes (79 em 9 de dezembro de 2026, alguns pulados conforme o sistema) e a conferência do pacote sem erro. Rode sempre a partir da raiz do repositório. Para um arquivo só, use `python -m unittest tests.test_links_e_estrutura`, sem `-I`: com ele, a pasta atual sai do caminho de busca e o módulo `tests` não é encontrado.

## 4. Onde fica cada coisa

| Assunto | Arquivos |
| --- | --- |
| Instrução da IA e retomada | [AGENTS.md](../../AGENTS.md) (com as versões de bolso [ATIVAR.md](../../ATIVAR.md) e [AGENTE.md](../../AGENTE.md) para links antigos), [PASSAGEM.md](passagem.md) |
| Instaladores de uma linha | [setup/instalar.ps1](../../setup/instalar.ps1) (tem de ser ASCII sem BOM), [setup/instalar.sh](../../setup/instalar.sh) |
| CLI em três linguagens | [cli/go/](../../cli/go/main.go), [cli/snowball.mjs](../../cli/snowball.mjs), [snowball_cli/](../../snowball_cli/cli.py), e o pacote gerado `setup/snowball.pyz` |
| Biblioteca local | [setup/biblioteca.py](../../setup/biblioteca.py), `recursos/`, `pacotes/`, `skills/`, `knowledge/` |
| Portal (GitHub Pages) | `site/`, [docs/tecnico/site.md](site.md) |
| Marca e animação | `assets/brand/`, [modelos/projetos/bola_de_neve.py](../../modelos/projetos/bola_de_neve.py), [ferramentas/gerar_banner_rastro.py](../../ferramentas/gerar_banner_rastro.py) |
| Publicação | `.github/workflows/`: `release-cli.yml` (release), `pages-portal.yml` (portal), `validacao.yml` e `ci-seguranca.yml` (testes) |
| Testes | `tests/` |

## 5. Regras que valem para qualquer IA aqui

- Trabalhe numa branch própria e abra PR. A `main` tem proteção: o merge exige a revisão do dono do código.
- Merge, release, tag e publicação do portal são decisões do fundador. A IA prepara e mostra; não usa bypass de administrador, não aprova PR em nome dele e não desliga verificações.
- Tags `v*` são imutáveis. Uma correção depois de publicada vira versão nova (`v2.1.1`, por exemplo).
- Não apague arquivos nem reescreva o histórico. Ao substituir algo, guarde a versão anterior.
- Mexeu em `snowball_cli/`? Gere o pacote de novo com `python -I setup/empacotar_cli_python.py` e faça commit do `setup/snowball.pyz` junto.
- Nada de dados pessoais, caminhos da máquina do fundador, credenciais ou configuração privada no repositório. Ele é público.
- Ao fechar uma etapa, atualize o [PASSAGEM.md](passagem.md) com o que foi feito, como conferir e o próximo passo.

As instruções pessoais da IA do fundador (regras globais, hooks e memória) não ficam neste repositório. Se ele quiser o mesmo comportamento na máquina nova, restaura essas configurações do backup pessoal dele antes de começar.

## 6. Primeira mensagem para a IA na máquina nova

```text
Leia AGENTE.md, PASSAGEM.md e docs/tecnico/desenvolver-em-pc-novo.md. Confira os PRs abertos com gh pr list e rode os testes da seção 3. Depois me diga o que está pronto, o que depende de mim e qual é o próximo passo.
```
