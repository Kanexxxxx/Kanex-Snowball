<div align="center">

<img src="assets/brand/comunidade.svg" width="100%" alt="Como contribuir com o Kanex Snowball">

[🏠 Início](README.md) · [🧠 Contar como foi](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml) · [🐛 Avisar de um problema](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=problema.yml)

</div>

# 🤝 Contribuir com o Kanex Snowball

O Kanex Snowball é gratuito. Não pedimos dinheiro, e não existe doação, patrocínio nem plano pago.
**A única troca é conhecimento**: você usou o projeto para tirar uma ideia do papel e conta como foi, para que
a próxima pessoa chegue mais longe e desista menos.

> Você não precisa saber programar, ter conta no GitHub para ler o projeto nem contribuir para usá-lo.
> Contribuir é sempre voluntário.

---

## 1. Qual é o seu caso?

| Se você… | Faça isto | Tempo |
|---|---|---|
| terminou (ou quase) um projeto e quer contar como foi | preencha o [formulário de conhecimento](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml) | 5 a 15 min |
| quer que a IA escreva o relato por você | diga à IA: **"quero contribuir com o Kanex Snowball"**. Ela segue [este roteiro](docs/comunidade/contribuir-com-conhecimento.md), limpa dados sensíveis e mostra o texto antes | 5 min |
| encontrou um erro, um link quebrado ou uma resposta ruim da IA | abra um [aviso de problema](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=problema.yml) | 3 min |
| quer enviar uma skill, um agente, código ou documentação | faça um fork e um pull request (seção 6) | varia |
| encontrou uma falha de segurança | **não abra issue pública**: siga o [SECURITY.md](.github/SECURITY.md) | — |

---

## 2. O que vale a pena contar

O que mais ajuda é o que **só quem fez sabe**:

| Assunto | Pergunta que o seu relato responde |
|---|---|
| 🎯 A ideia | O que você queria fazer e para quem? Em que etapa chegou (1 a 6)? |
| 🧰 Ferramentas | Quais usou, quanto custaram, em que computador ou celular? Qual você trocaria? |
| 💬 Prompts | Que pedido fez a IA entender de verdade? Qual a confundiu? |
| 🧠 Como a IA pensou | Onde ela acertou de primeira, onde enrolou, onde precisou ser corrigida? |
| 🧱 Onde travou | Em que ponto você quase desistiu, e o que fez você continuar? |
| ✅ O resultado | Link, print ou descrição do que ficou pronto (só se quiser mostrar) |

Uma tentativa que **não deu certo**, com a causa encontrada, vale tanto quanto um sucesso.

---

## 3. O que nunca enviar

Antes de enviar, confira. A IA também confere se for ela quem escreve.

- ❌ senhas, chaves de API, tokens (`sk-…`, `AKIA…`, `ghp_…`, `EAA…`, `xox…`), arquivos `.env`;
- ❌ CPF, RG, endereço, telefone, e-mail ou dados de clientes;
- ❌ conversas inteiras com a IA (mande só o trecho que importa, sem dados pessoais);
- ❌ dados de pagamento, prints de banco, notas fiscais;
- ❌ material de outras pessoas sem permissão (imagens, músicas, código, textos).

Issues e pull requests são **públicos** e podem ser copiados. Se algo sensível escapar, avise pelo
[SECURITY.md](.github/SECURITY.md) para removermos.

---

## 4. Como você quer o crédito?

Você escolhe, no formulário ou dizendo à IA:

| Opção | Como aparece |
|---|---|
| **Nome** | o nome que você escrever |
| **Codinome** | um apelido à sua escolha (o fundador, por exemplo, assina como **Kanex**) |
| **Anônimo** | "Contribuição anônima". O seu usuário do GitHub continua visível na issue; se não quiser nem isso, peça para alguém enviar por você ou use uma conta separada |

Os créditos aceitos entram em [docs/comunidade/creditos.md](docs/comunidade/creditos.md).

---

## 5. O que acontece depois que você envia

Toda contribuição passa por revisão **antes** de entrar no projeto. Nada é aceito automaticamente.

| Etapa | O que é conferido |
|---|---|
| 1. Recebida | se cabe no propósito do projeto e se já não existe algo igual |
| 2. Privacidade | nenhum dado pessoal ou credencial; se houver, removemos e avisamos |
| 3. Segurança | código e scripts são lidos linha a linha; nada é executado fora de ambiente isolado. Procuramos downloads escondidos, comandos destrutivos, coleta de dados, ofuscação e dependências desconhecidas ([checklist](docs/comunidade/checklist-de-seguranca.md)) |
| 4. Direitos | origem e licença de todo material de terceiros |
| 5. Utilidade | se outra pessoa conseguiria reaproveitar o aprendizado |
| 6. Decisão | o fundador (Kanex) aprova, pede ajuste ou recusa, com o motivo |

Detalhes em [revisão de contribuições](docs/comunidade/revisao-de-contribuicoes.md) e [governança](docs/comunidade/governanca.md).

---

## 6. Para quem programa

1. Procure uma issue ou um PR parecido antes de começar.
2. Faça fork e uma branch própria. **Um assunto por PR.**
3. Skill nova: `skills/<nome>/SKILL.md` com cabeçalho `name` e `description`, um `LICENSE` e a origem.
   Registre com `python -I ferramentas/registrar_skill.py <nome> "<para que serve>"`.
   Se o material vier de outra pessoa, adicione a origem em `skills/ORIGENS.md`.
4. Regere o que for afetado:
   ```
   python -I ferramentas/gerar_catalogo.py
   python -I ferramentas/gerar_vitrine.py
   python -I ferramentas/gerar_creditos_terceiros.py
   ```
5. Rode os testes: `python -m unittest discover -s tests` (e `go test ./...` em `cli/go`, se mexeu na CLI Go).
6. Se mexeu em `snowball_cli/`, regenere o pacote: `python -I setup/empacotar_cli_python.py`.
7. Não adicione binários, dependências sem motivo, instaladores de terceiros nem credenciais.
8. No PR, diga o que testou, o que **não** testou e as limitações.

Antes de qualquer entrega, aplique a pergunta do projeto: **"isto está genérico?"**
([qualidade sem genérico](docs/essencia/qualidade-sem-generico.md)).

---

## 7. Licença do que você envia

Ao contribuir, você confirma que o conteúdo é seu ou que tem permissão para compartilhá-lo, e aceita que ele
seja distribuído sob a [licença do projeto](LICENSE) (MIT), salvo outra licença indicada no próprio material.
Veja [licenças](docs/legal/licencas.md) e [créditos de terceiros](docs/legal/creditos-de-terceiros.md).
