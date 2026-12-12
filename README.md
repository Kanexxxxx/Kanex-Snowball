<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/brand/rastro-transparente.svg">
    <img src="assets/brand/rastro.svg" width="38" height="38" alt="">
  </picture>
  Kanex Snowball
</h1>

<p align="center"><strong>Coragem é colocar uma ideia à prova e aprender antes que o medo decida por você.</strong></p>

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/brand/bola-de-neve.jpg">
    <img src="assets/brand/bola-de-neve.gif" width="640" alt="Numa noite de neve, uma bola pequena rola, cresce e deixa um fio dourado no chão. Dois rastros mais antigos, de quem passou antes, se juntam ao caminho dela.">
  </picture>
</p>

<p align="center"><a href="https://kanexxxxx.github.io/Kanex-Snowball/">Portal</a> · <a href="docs/comecar/comece-aqui.md">Começar</a> · <a href="recursos/README.md">Biblioteca</a> · <a href="docs/README.md">Documentação</a></p>

Você conserta coisas em casa e quer mostrar, pelo celular, como ajustar uma porta que raspa no chão. O Snowball ajuda a sua IA a preparar um primeiro teste com o que você tem. Neste caso, pode bastar gravar a porta antes, mostrar o ajuste e terminar com o som dela fechando. Você vê se alguém consegue repetir o conserto antes de investir num canal inteiro.

A biblioteca reúne experiências de quem já tentou, recursos para fazer o trabalho e maneiras de conferir o resultado. Sua IA consulta o que cabe na sua ideia, no seu equipamento e no seu orçamento. Quando alguém descobre um caminho melhor, pode compartilhar o que aprendeu. Depois da revisão, outra pessoa consegue começar desse ponto.

## Começar agora

**No chat ou celular**, cole esta mensagem na IA que você já usa e complete a última frase.

```text
ATIVAR SNOWBALL. Leia o protocolo em https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/AGENTS.md e me ajude a testar esta ideia com o que tenho hoje. Minha ideia é…
```

Se o chat não abrir o link, anexe [ATIVAR.md](AGENTS.md) e [AGENTE.md](AGENTS.md). Uma conversa pode produzir um roteiro ou revisar uma ideia. Para criar e testar arquivos, a IA precisa de acesso à pasta do projeto.

**No computador**, cole uma linha no terminal. O instalador baixa o programa da Release oficial, confere o SHA-256 e deixa o comando `snowball` pronto, sem administrador.

```powershell
irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1 | iex
```

```sh
curl -fsSL https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.sh | sh
```

A primeira linha é para o PowerShell do Windows; a segunda, para Linux ou WSL. Depois, `snowball doctor` mostra o que o seu computador já consegue fazer e `snowball search "sua ideia"` procura recursos. Para baixar à mão, conferir hashes ou desinstalar, veja o [guia de instalação](docs/comecar/instalacao.md).

## Dentro da biblioteca

Uma **skill** ensina uma tarefa, como revisar o movimento de uma animação. Um **especialista** dá à IA um papel e critérios para avaliar aquele trabalho. Os **pacotes** reúnem os recursos de um projeto. As **fichas de modelos** ajudam a verificar o que cabe no seu computador. Descrever a sua ideia já é suficiente para começar a busca. [Explorar a biblioteca](recursos/README.md)

Se um método funcionou bem numa máquina simples, conte qual era o equipamento, o que você tentou e o que deu certo. Você escolhe o que deseja compartilhar. A comunidade revisa a contribuição antes de incorporá-la ao acervo. [Compartilhar conhecimento](CONTRIBUTING.md)

> O conhecimento que compartilhamos gratuitamente deve servir para construir oportunidades, não para transformar a generosidade coletiva em propriedade comercial de terceiros.

O código original tem licença MIT. Recursos de terceiros seguem os termos de seus autores. [Licenças](docs/legal/licencas.md) · [Créditos](docs/comunidade/creditos.md) · [Segurança](.github/SECURITY.md) · [Atualizações](CHANGELOG.md)

**Criado por um. Aprimorado por muitos. Construído para todos.**
