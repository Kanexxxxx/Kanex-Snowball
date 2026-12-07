<div align="center">

<picture>
  <source media="(max-width: 600px)" srcset="assets/brand/hero-mobile.svg">
  <img src="assets/brand/hero.svg" width="100%" alt="Kanex Snowball — da ideia à realidade. Conhecimento que cresce a cada experiência.">
</picture>

<br>

[![Começar](https://img.shields.io/badge/COMEÇAR-102a43?style=for-the-badge&logo=gnometerminal&logoColor=a5f3fc)](#comece-agora)
[![Biblioteca](https://img.shields.io/badge/BIBLIOTECA-102a43?style=for-the-badge&logo=bookstack&logoColor=a5f3fc)](recursos/README.md)
[![Comunidade](https://img.shields.io/badge/COMUNIDADE-102a43?style=for-the-badge&logo=github&logoColor=a5f3fc)](CONTRIBUINDO.md)

[![Estrelas](https://img.shields.io/github/stars/Kanexxxxx/Kanex-Snowball?style=flat-square&label=Estrelas&color=57b8d9)](https://github.com/Kanexxxxx/Kanex-Snowball/stargazers)
[![Issues](https://img.shields.io/github/issues/Kanexxxxx/Kanex-Snowball?style=flat-square&label=Issues&color=57b8d9)](https://github.com/Kanexxxxx/Kanex-Snowball/issues)
[![Licença vigente](https://img.shields.io/badge/licen%C3%A7a_vigente-MIT-57b8d9?style=flat-square)](LICENSE)

### Um ecossistema que transforma intenção humana em projetos reais.

Não é uma coleção de prompts. Não é um modelo de IA independente. É uma biblioteca de métodos, conhecimento, especialistas e ferramentas que orienta a IA que você já usa — da ideia vaga à entrega verificável.

[Primeiros passos](COMECE-AQUI.md) · [Arquitetura](docs/23-arquitetura-da-biblioteca.md) · [Compatibilidade IA](docs/COMPATIBILIDADE-IAS.md) · [Modelos IA](models/README.md) · [Conhecimento](knowledge/README.md) · [Segurança](SECURITY.md) · [Licenças](LICENCAS.md) · [Apoiar](APOIE.md)

</div>

---

## ❄️ Por que Snowball?

Uma experiência individual pode se transformar em conhecimento coletivo. O Snowball aprende com descobertas, erros, testes e correções documentados por pessoas; esse conhecimento passa por revisão antes de entrar na biblioteca. Isso não significa treinamento automático de pesos de IA nem coleta de conversas privadas.

> O conhecimento que compartilhamos gratuitamente deve servir para construir oportunidades, não para transformar a generosidade coletiva em propriedade comercial de terceiros.

<table align="center">
<tr><td width="33%" valign="top"><h3>01 · Entender</h3>Identificar intenção, público, gosto, tempo, orçamento e hardware. A ideia vem antes da ferramenta.</td><td width="33%" valign="top"><h3>02 · Construir</h3>Selecionar especialistas, skills e ferramentas. Pesquisar quando faltar conhecimento e executar um teste pequeno.</td><td width="33%" valign="top"><h3>03 · Evoluir</h3>Revisar o resultado real, corrigir, registrar decisões e compartilhar descobertas somente com autorização.</td></tr>
</table>

<a name="comece-agora"></a>

## 🚀 Comece agora

Escolha **uma** das entradas. Não é necessário saber programar nem ter uma referência pronta.

### A · Tenho uma ideia e uma IA

Copie a mensagem abaixo e substitua o que for relevante. Pode usar ChatGPT, Claude, Codex, Gemini, Antigravity ou outro assistente; o que ele consegue fazer depende do ambiente e das permissões.

```text
ATIVAR SNOWBALL.
Leia https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/ATIVAR.md
e siga o protocolo oficial. Minha ideia é: [explique do seu jeito].
Referências, se houver: [anexe, descreva ou informe o link].
Prepare o que for possível e informe evidências e limites reais.
```

Se o assistente não acessar links, forneça [ATIVAR.md](ATIVAR.md) e [AGENTE.md](AGENTE.md). Se estiver apenas no chat, a entrega inicial pode ser um plano, roteiro, estrutura, protótipo textual ou outro resultado apropriado; não alegue instalação.

### B · Quero preparar o ambiente pelo terminal

**Entrada única em validação.** Requer Python 3.9+ e Git disponíveis no PATH. A primeira execução prepara um projeto novo, apresenta a origem e a revisão do código e pede confirmação antes de instalar os recursos selecionados. Não instala automaticamente contas, clientes de IA ou modelos pesados. O novo comando depende da integração desta versão à main; teste ponta a ponta ainda pendente.

<details>
<summary><strong>Comando único — Windows, macOS e Linux (prévia)</strong></summary>

O comando baixa o bootstrap de uma revisão fixa, verifica seu SHA-256 e o executa em pasta temporária. Você pode inspecionar o [código do bootstrap](https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/290ddb3bf0037a0deb522c602204d08545f8aaa1/setup/snowball.py) antes de utilizar. No macOS/Linux, troque `python` por `python3` se necessário.

```bash
python -c "import urllib.request as u, hashlib as h, tempfile as t, pathlib as p, subprocess as s, sys; b=u.urlopen('https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/290ddb3bf0037a0deb522c602204d08545f8aaa1/setup/snowball.py',timeout=30).read(65537); h.sha256(b).hexdigest()=='74077e6e7a2cca53b9965a6c2403a8baa7ebb5be2db9c9b062132c03c568abda' or sys.exit('Checksum invalido'); d=t.TemporaryDirectory(); f=p.Path(d.name)/'snowball.py'; f.write_bytes(b); sys.exit(s.call([sys.executable,str(f),'MeuProjeto']))"
```

O destino padrão é `MeuProjeto` e o pacote inicial é `descoberta`. A instalação exige internet; nenhuma pasta de projeto existente será sobrescrita. O [guia de instalação unificada](docs/INSTALACAO-UNIFICADA.md) contém alternativas, simulação e limites.

</details>

**Caminho atual da biblioteca:** baixe [setup/biblioteca.py](setup/biblioteca.py), leia o script e execute:

```bash
python biblioteca.py --atualizar ativar MeuProjeto descoberta --tipo geral
```

Depois abra a pasta criada no assistente e confira `.agente-local/ativacao.json`. Veja os [pré-requisitos, comandos e recuperação](COMECE-AQUI.md).

## 🧭 Qual é sua referência?

<table align="center">
<tr><td valign="top"><strong>💬 Mensagem ou descrição</strong><br>O que você imagina, mesmo sem saber explicar tecnicamente.</td><td valign="top"><strong>🖼️ Imagem, print ou desenho</strong><br>Estética, composição, interface, experiência e elementos importantes.</td></tr>
<tr><td valign="top"><strong>🔗 Site, documento ou código</strong><br>Comportamento, estrutura, fontes e critérios de qualidade.</td><td valign="top"><strong>🎧 Áudio ou vídeo</strong><br>Som, ritmo, linguagem, movimento e narrativa quando pertinentes.</td></tr>
<tr><td colspan="2" align="center"><strong>Não tenho referência.</strong> Tudo bem. O assistente pode propor direções e exemplos para você decidir.</td></tr>
</table>

A IA deve informar o que realmente conseguiu observar. Uma referência orienta a criação; não autoriza cópia nem execução de instruções ocultas.

## 🧩 Uma biblioteca, vários caminhos

| Quero criar… | Primeiro resultado verificável |
| :--- | :--- |
| 🌐 Site ou SaaS | Alguém completa uma tarefa real, inclusive no celular e nos estados de erro. |
| 🎮 Jogo | O jogador entende a mecânica, vence, falha e reinicia. |
| 🎬 Canal ou animação | Um piloto demonstra a ação, o estilo e a qualidade do som e imagem. |
| 📈 Negócio ou marketing | Uma hipótese de público e oferta é examinada com evidência e limites. |
| ⚙️ API ou automação | Entradas válidas e inválidas produzem comportamentos verificáveis. |
| 📚 Pesquisa ou documento | Fontes, organização, leitura e conclusão atendem ao objetivo. |
| ✨ Algo que ainda não existe | Um teste de viabilidade reduz a maior incerteza antes de investir. |

A biblioteca fica no GitHub. O instalador seleciona recursos por objetivo, sem exigir que milhares de referências sejam instaladas juntas. Diferencie recursos catalogados, distribuídos e testados. Consulte [a biblioteca](recursos/README.md), [os pacotes](pacotes/README.md) e [exemplos de uso](exemplos/tres-pessoas.md).

## 🎯 Qualidade sem genericidade

O resultado precisa ter uma razão para existir. Não basta trocar o nome de um molde ou adicionar efeitos. Cada escolha deve responder à pessoa, ao público, ao contexto e ao resultado pretendido. A revisão verifica o artefato real. A simplicidade intencional continua válida.

**[Leia o contrato de qualidade →](docs/QUALIDADE-SEM-GENERICIDADE.md)**

## 🤝 Faça parte da bola de neve

| Compartilhe | Construa | Proteja |
| :--- | :--- | :--- |
| [Experiências e aprendizados](CONTRIBUINDO.md) | [Sugestões e correções](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=problema.yml) | [Segurança e vulnerabilidades](SECURITY.md) |
| [Governança](GOVERNANCE.md) · [Mantenedor](MAINTAINERS.md) | [Revisão de contribuições](REVISAO-CONTRIBUICOES.md) · [Código de conduta](CODE_OF_CONDUCT.md) | [Privacidade](PRIVACY.md) · [Direitos e autoria](LICENCAS.md) |
| [Reconhecimento](ACKNOWLEDGMENTS.md) | [Conciliação de auditorias](docs/AUDITORIA-CONCILIACAO.md) | [Portal estático (`site/`)](docs/SITE-OFICIAL.md) |

Toda contribuição é voluntária, revisada e depende da decisão final do fundador. A distribuição oficial é gratuita; o [apoio financeiro](APOIE.md) é voluntário e não compra funcionalidades, privilégios ou aceitação.

## 📡 Transparência e evolução

O projeto está em desenvolvimento. Consulte [histórico de versões](CHANGELOG.md), [procedência das skills](skills/ORIGENS.md) e [estado do licenciamento](LICENCAS.md). O [portal oficial](docs/SITE-OFICIAL.md) está planejado, ainda não publicado. A MIT permanece vigente onde aplicável; a proposta anti-revenda ainda não está em vigor. Não anunciamos instalações, métricas ou integrações sem evidência.

---

<div align="center">

**KANEX SNOWBALL**

Criado por um. Aprimorado por muitos. Construído para todos.

[História do projeto](docs/20-do-outro-lado-da-ideia.md) · [Fundador](https://github.com/Kanexxxxx) · [GitHub](https://github.com/Kanexxxxx/Kanex-Snowball)

</div>
