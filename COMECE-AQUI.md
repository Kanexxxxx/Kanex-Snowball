<img src="assets/brand/guia.svg" width="100%" alt="">

# Sua primeira sessão

## Comece pelo terminal

Você precisa de internet e de **Python 3.9+** disponível como `python` no terminal (Windows, macOS ou Linux).

```sh
python -I -c "import hashlib,sys,urllib.request; b=urllib.request.urlopen('https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/83d4f96d973526112da8826d3a3b49e16f790f44/setup/snowball.py',timeout=30).read(65537); hashlib.sha256(b).hexdigest()=='5bb3fd1432de080c8691936e8d1fd0006e892bfd3f8a0b438b7f6eb7fdaf93f8' or sys.exit('Falha de integridade do Snowball'); sys.argv[1:]=['--interativo','--sem-git']; exec(compile(b,'snowball.py','exec'),{'__name__':'__main__'})"
```

1. Informe uma pasta nova. Enter aceita `MeuProjeto` na pasta atual.
2. Confira o destino, a revisão oficial e o pacote inicial `descoberta`. Digite `s` para autorizar o download e a execução do instalador.
3. Abra a pasta criada no seu assistente. Confira `.agente-local/ativacao.json` para ver a revisão, o diagnóstico, as skills e os agentes instalados.
4. Conte a ideia e defina a primeira entrega que alguém poderá testar. Use `AGENTE.md` como ponto de partida e registre decisões em `PASSAGEM.md`.

Se a conexão cair antes de a pasta final aparecer, repita o comando. Em um terminal que oferece Python como `python3`, disponibilize-o com o nome `python` para colar a linha. A [referência do instalador](docs/INSTALACAO-UNIFICADA.md) cobre o modo avançado, o diagnóstico e a recuperação.

## Celular ou IA no navegador

Cole a mensagem abaixo no assistente e descreva sua ideia com suas palavras.

```text
ATIVAR SNOWBALL.
Leia https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/ATIVAR.md
e siga o protocolo oficial. Minha ideia é: [explique do seu jeito].
Referências, se houver: [anexe, descreva ou informe o link].
Prepare o que for possível e informe evidências e limites reais.
```

Se o chat não abrir links, forneça [ATIVAR.md](ATIVAR.md) e [AGENTE.md](AGENTE.md). Para um vídeo, diga se pretende gravar a voz, o que já tem de imagem e onde quer publicar. Para outro projeto, diga o que a primeira pessoa precisa conseguir fazer. Se você ainda estiver explorando a ideia, peça dois primeiros testes para escolher.

[Exemplos de primeira sessão](exemplos/tres-pessoas.md) · [Voltar ao README](README.md)
