<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="assets/brand/hero-snowball-poster.png">
    <img src="assets/brand/hero-snowball.gif" width="100%" alt="Kanex Snowball — Escultura 3D em movimento representando camadas de conhecimento que se somam em torno de uma ideia central">
  </picture>
</p>

<p align="center">
  <a href="https://kanexxxxx.github.io/Kanex-Snowball/">Portal</a> ·
  <a href="COMECE-AQUI.md">Comece Aqui</a> ·
  <a href="docs/README.md">Documentação</a> ·
  <a href="LICENCAS.md">Licenças</a> ·
  <a href="https://github.com/sponsors/Kanexxxxx">Apoio Voluntário</a>
</p>

<p align="center">
  <em>Criado por um. Aprimorado por muitos. Construído para todos.</em>
</p>

---

## O que é o Kanex Snowball

O **Kanex Snowball** é uma biblioteca aberta e um fluxo de trabalho para ajudar qualquer pessoa — programando ou não — a tirar uma ideia do papel com método, direção criativa e verificação real.

Em vez de despejar centenas de arquivos de uma vez na sua IA, o Snowball carrega apenas as skills, especialistas e referências que o projeto precisa naquele momento. Funciona com qualquer assistente de IA (ChatGPT, Claude, Gemini, Codex, Antigravity), sem prender você a uma única ferramenta nem a um único sistema operacional.

---

## Comece do seu jeito

### 1. Direto no chat ou no celular (sem instalar nada e sem criar pasta)

Se você ainda não tem pasta criada ou está no celular, copie este pedido no seu assistente de IA:

```text
Use a metodologia do Kanex Snowball (https://github.com/Kanexxxxx/Kanex-Snowball).
Ainda não criei uma pasta para o projeto. Antes de gerar arquivos ou código:
1. Faça até 5 perguntas curtas para entender minha ideia, meu objetivo e meus limites de custo/hardware.
2. Recomende apenas o pacote de skills e especialistas necessário para começar.
3. Só depois proponha criar a pasta do projeto ou produzir a primeira entrega verificável.
Minha ideia: [descreva em 1 frase]
```

> Se o seu chat não abrir links externos, anexe [`ATIVAR.md`](ATIVAR.md) e [`AGENTE.md`](AGENTE.md).

### 2. No computador (CLI universal para qualquer pasta)

O comando `snowball` instala os recursos necessários em qualquer pasta (inclusive com espaços ou acentos) e detecta automaticamente **Node.js 18+** *ou* **Python 3.9+** — você não precisa instalar ambos nem ter Git. O binário nativo em Go também está incluído em `cli/go/` (publicado em Releases apenas mediante autorização do fundador).

**Windows (PowerShell 5.1 ou 7 — baixa em `%TEMP%`, nunca grava na pasta do sistema):**

```powershell
$ErrorActionPreference='Stop'; $f=Join-Path $env:TEMP 'snowball-instalar.ps1'; Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.ps1' -OutFile $f; & $f
```

**macOS e Linux (POSIX `sh`, sem `sudo`):**

```sh
f="$(mktemp "${TMPDIR:-/tmp}/snowball-instalar.XXXXXX")" && curl -fsSL "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.sh" -o "$f" && sh "$f"; rm -f "$f"
```

> Quer inspecionar os instaladores antes de rodar? Leia [`setup/instalar.ps1`](setup/instalar.ps1) e [`setup/instalar.sh`](setup/instalar.sh). Ferramentas como **FFmpeg**, **Blender** ou **GPU local** são totalmente opcionais — só entram quando o seu projeto pede vídeo, 3D ou IA local.

---

## O que é possível criar

| Mundos 3D & Audiovisual | Interfaces & Produtos Web | Sistemas, Jogos & Automação |
| :---: | :---: | :---: |
| <img src="assets/brand/cena-mundo-3d.png" width="100%" alt="Cena 3D arquitetônica mostrando a passagem de esboço estrutural para volumes sólidos iluminados"> | <img src="assets/brand/cena-interface.png" width="100%" alt="Painel editorial em vidro fosco com cartões estruturados e acento luminoso"> | <img src="assets/brand/cena-convergencia.png" width="100%" alt="Órbitas de latão e ardósia convergindo em torno do núcleo geodésico central"> |
| Cenas em Blender, iluminação, motion, dublagem e edição com ferramentas abertas. | Sites, portais e aplicações responsivas com identidade própria e testes reais. | Especialistas coordenados, jogos, APIs e automações com verificação independente. |

---

## Explorar e usar a biblioteca

O catálogo reúne **105 skills instaláveis**, **40 especialistas**, **44 pacotes por objetivo** e **14 fichas técnicas de modelos de IA** (com requisitos de RAM/VRAM e licença de pesos). Carregar apenas o pacote necessário reduz o contexto enviado à IA em mais de 80% na medição do repositório.

```bash
snowball doctor                                   # verifica o ambiente e ferramentas opcionais
snowball search "quero criar um site moderno"     # encontra pacotes, skills e especialistas por intenção
snowball init "meu projeto" --pack sites          # cria a pasta e materializa apenas os recursos do pacote
snowball verify --pasta "meu projeto"             # valida integridade (SHA-256) dos arquivos instalados
```

> Para adicionar o Snowball a um projeto que já existe sem sobrescrever seus arquivos, use `snowball init "melhoria" --existente --pasta "."`.

---

## Documentação e Portal

- **Primeiros passos:** [`COMECE-AQUI.md`](COMECE-AQUI.md) — guia direto para a primeira sessão.
- **Índice oficial da documentação:** [`docs/README.md`](docs/README.md) — mapa canônico de instalação ([`INSTALACAO-UNIFICADA.md`](docs/INSTALACAO-UNIFICADA.md)), CLI ([`ARQUITETURA-CLI.md`](docs/ARQUITETURA-CLI.md)), compatibilidade multi-IA ([`38-compatibilidade-multi-ia-real.md`](docs/38-compatibilidade-multi-ia-real.md)) e auditoria estrutural.
- **Portal interativo:** [kanexxxxx.github.io/Kanex-Snowball](https://kanexxxxx.github.io/Kanex-Snowball/) — busca de skills, comparador de modelos por GPU e estudo das direções visuais.
- **Segurança e transparência:** [`SECURITY.md`](SECURITY.md) — quarentena de contribuições, scanner automatizado e bloqueio de autoaprovação simulada.

---

## Comunidade, Licença e Apoio

Você não precisa saber programar para contribuir: relatar onde travou, sugerir melhorias de texto ou propor novas ideias ajuda o projeto tanto quanto código. Veja como participar em [`CONTRIBUTING.md`](CONTRIBUTING.md).

- **Licença:** o código e a documentação originais do repositório estão sob a **[Licença MIT](LICENSE)**. Recursos de terceiros preservam suas licenças e créditos explícitos em [`LICENCAS.md`](LICENCAS.md) e [`ACKNOWLEDGMENTS.md`](ACKNOWLEDGMENTS.md).
- **100% gratuito, sem paywall:** todo o ecossistema é livre para usar. Se quiser apoiar a continuidade do trabalho de forma voluntária, o canal oficial é [GitHub Sponsors](https://github.com/sponsors/Kanexxxxx).
