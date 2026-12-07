# Instalação unificada — proposta implementada em prévia

## Objetivo

Uma entrada por terminal prepara um projeto novo com o núcleo selecionado; uma entrada por mensagem orienta o assistente. Não instalar todos os milhares de recursos nem todos os clientes externos. Instalar tudo que for necessário **para a tarefa**, após diagnóstico e autorização.

## Pré-requisitos

Python 3.9+ e Git, conexão ao GitHub, pasta nova e permissão de escrita local. Se faltarem Python ou Git, a preparação interrompe com orientação; um instalador futuro pode oferecer a instalação dos pré-requisitos com consentimento. Não prometer um comando que funciona em uma máquina sem nenhum pré-requisito.

## Entrada única (prévia)

Requer que a main contenha o suporte a `--revisao` em setup/biblioteca.py. A integração completa ainda não foi testada em ambiente com rede.

```bash
python -c "import urllib.request as u, hashlib as h, tempfile as t, pathlib as p, subprocess as s, sys; b=u.urlopen('https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/290ddb3bf0037a0deb522c602204d08545f8aaa1/setup/snowball.py',timeout=30).read(65537); h.sha256(b).hexdigest()=='74077e6e7a2cca53b9965a6c2403a8baa7ebb5be2db9c9b062132c03c568abda' or sys.exit('Checksum invalido'); d=t.TemporaryDirectory(); f=p.Path(d.name)/'snowball.py'; f.write_bytes(b); sys.exit(s.call([sys.executable,str(f),'MeuProjeto']))"
```

O primeiro script tem origem fixa e checksum verificado, enquanto a biblioteca resolve a revisão oficial da main e a apresenta antes de executar. O código do bootstrap pode ser lido em https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/290ddb3bf0037a0deb522c602204d08545f8aaa1/setup/snowball.py. A verificação de checksum não substitui revisão do código, proteção da branch ou assinatura de releases.

Alternativa: baixe e inspecione setup/snowball.py; execute `python snowball.py MeuProjeto --simular` para ver o plano sem rede e `python snowball.py MeuProjeto` para iniciar com confirmação. Use `--pacote canal-dark --tipo canal` somente se já tiver escolhido esse domínio. O padrão é descoberta geral.

## O que a implementação faz

- Identifica executáveis codex, claude, antigravity e gemini no PATH, sem alegar que ausência significa aplicativo não instalado.
- Seleciona pacote e destino; não sobrescreve projeto existente.
- Resolve SHA da main, solicita autorização e baixa biblioteca da mesma revisão; usa o argumento --revisao para impedir mudança silenciosa da revisão durante consulta e instalação.
- Confere o registro de ativação com revisão, pacote, diagnóstico, skills e agentes.
- Não comprova que o assistente leu os arquivos. Abra o projeto, confira os registros e use o protocolo oficial.

## O que ainda precisa ser implementado/validado

| Capacidade | Requisito |
|---|---|
| Comando curto global (por exemplo snowball init) | Empacotamento e canal de distribuição autenticado, versionado, atualização e desinstalação |
| Adaptadores Codex, Claude, Antigravity e outros | Descoberta conforme documentação oficial, teste nativo por ambiente e versão |
| Instalação dos próprios clientes de IA | Opção explícita, fonte oficial, verificação de sistema e custo, sem instalar contas ou modificar configuração global silenciosamente |
| Windows / macOS / Linux | Testes reais em instalação limpa e com projetos existentes |
| Segurança | Main protegida, revisão de cadeia de dependências, releases e checksums, teste de falhas e rollback |

O nome de comando global é uma meta, não um comando disponível hoje. Não anuncie `snowball init`, `npx snowball` ou outros aliases sem pacote e teste efetivo. Coordenar esta entrada com a reconstrução local antes de publicar como estável.

## Evidência dos testes isolados

Em 2026-12-07, quatro testes de `python -m unittest discover -s tests -p test_snowball_bootstrap.py -v` passaram em Python local, com rede e subprocesso simulados. Foram verificadas simulação sem download, recusa de instalação, proteção de pasta existente, propagação do SHA e exigência do comprovante de ativação. Os blobs dos arquivos testados coincidiram com os da branch. SHA-256 do bootstrap: `74077e6e7a2cca53b9965a6c2403a8baa7ebb5be2db9c9b062132c03c568abda`.

O ambiente de teste não resolveu raw.githubusercontent.com por DNS; não houve instalação real pela rede, teste da biblioteca completa, teste em Windows/macOS ou descoberta nativa de assistentes. A prévia não deve ser apresentada como instalação estável até esses testes.
