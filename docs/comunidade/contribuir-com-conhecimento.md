# Contribuir com conhecimento

> O Kanex Snowball é gratuito. A única troca que ele pede é conhecimento: como você usou, o que funcionou,
> onde travou e como terminou. **Nunca dinheiro e nunca credenciais.**

Este documento serve para dois leitores:
- **a pessoa** que terminou um projeto e quer contribuir (seções 1 a 4);
- **a IA** que conduz o convite e prepara o texto (seção 5).

---

## 1. O que vale como contribuição

| Tipo | Exemplo |
|---|---|
| **Como foi a jornada** | "Fiz uma loja de bolos no Instagram em 3 semanas; travei na etapa de fotos e resolvi assim…" |
| **Ferramenta testada** | "O app X gratuito removeu fundo das fotos bem num celular de 4 GB" |
| **Prompt que funcionou** | o texto que você mandou para a IA e o que ela respondeu de útil |
| **Como a IA pensou** | um trecho em que a IA explicou uma decisão que te ajudou (sem dados pessoais) |
| **Onde deu errado** | uma tentativa que falhou e por quê; isso vale tanto quanto um acerto |
| **Skill ou agente novo** | um `SKILL.md` ou um agente que você criou ou adaptou |
| **Correção** | um link quebrado, um passo desatualizado, uma explicação confusa |

## 2. O que **nunca** enviar

- Senhas, chaves de API, tokens, cookies, arquivos `.env`.
- Documentos pessoais (CPF, RG, CNPJ com dados do sócio, comprovantes).
- E-mails, telefones ou nomes de clientes e de terceiros.
- Conversas privadas inteiras. Envie só o trecho útil, revisado.
- Material de terceiros sem dizer de onde veio e qual a licença.

Se algo assim aparecer, a contribuição é recusada, ou a parte sensível é apagada antes de qualquer publicação.

## 3. Como você quer aparecer

Você escolhe uma das três opções, e ela vale para sempre, a menos que você peça para mudar:

| Opção | Como aparece em [créditos](creditos.md) |
|---|---|
| **Nome** | "Maria Souza — loja de bolos no Instagram" |
| **Codinome** | "doce_de_pote — loja de bolos no Instagram" |
| **Anônimo** | "Contribuição anônima — loja de bolos no Instagram" |

O próprio fundador aparece pelo codinome, **Kanex**.

## 4. Como enviar

**Pelo navegador, sem Git:** abra o [formulário de conhecimento](https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml)
e cole o texto que a IA preparou com você. É preciso ter uma conta gratuita no GitHub.

**Com a CLI:** `snowball contribute` abre o mesmo formulário.

**Com código (skill, agente, correção):** faça um fork e abra um pull request. Veja [CONTRIBUTING.md](../../CONTRIBUTING.md).

### O que acontece depois
1. A contribuição passa pela [revisão de segurança](revisao-de-contribuicoes.md): busca de credenciais, código malicioso,
   links suspeitos, comandos perigosos e direitos de terceiros.
2. Se for aceita, o conhecimento entra no catálogo, num guia ou numa skill, com o seu crédito.
3. Se não for aceita, você recebe o motivo.

---

## 5. Roteiro para a IA

Siga este roteiro quando o projeto da pessoa chegar à etapa 5 (publicar) ou 6 (bola de neve) do [AGENTS.md](../../AGENTS.md).

### 5.1 O convite (uma vez só)
Escreva com as suas palavras, mencionando o projeto específico da pessoa. A ideia central:
- o projeto dela saiu do papel;
- o Kanex Snowball é gratuito e a troca é conhecimento;
- ela pode assinar com nome, codinome ou ficar anônima;
- é opcional.

**Se ela recusar:** agradeça em uma frase e não volte ao assunto.

### 5.2 Se ela aceitar, colete com perguntas curtas
1. Em uma frase: o que você construiu e para quem?
2. Quanto tempo levou, mais ou menos?
3. Qual foi a parte mais difícil e como resolveu?
4. Que ferramentas usou? Quais foram grátis e quais pagas?
5. Teve algum prompt ou pedido à IA que fez diferença? Pode colar o trecho.
6. O que você faria diferente se começasse hoje?
7. Como quer aparecer: nome, codinome ou anônimo?

Pule o que você já sabe pela conversa; não pergunte de novo.

### 5.3 Monte o texto
Use este formato. Ele corresponde aos campos do formulário.

```markdown
**Projeto:** <uma frase>
**Público:** <quem usa>
**Tempo:** <aproximado>
**Ferramentas:** <lista, marcando grátis/pago>

**O que travou e como resolvi:**
<2 a 6 linhas>

**Prompt ou abordagem que ajudou:**
<trecho, sem dados pessoais>

**O que eu faria diferente:**
<1 a 3 linhas>

**Crédito:** <nome | codinome | anônimo>
**Origem e licença:** conteúdo próprio; ferramentas de terceiros citadas pelo nome e site oficial.
```

### 5.4 Limpe antes de mostrar
Procure e remova: e-mails, telefones, CPF ou CNPJ, endereços, chaves (`sk-`, `AKIA`, `ghp_`, `EAA`, `xox`),
links privados (Drive, Notion compartilhado), nomes de clientes. Avise o que foi removido.

### 5.5 Peça aprovação
Mostre o texto final e pergunte se pode seguir. **Só ela envia.** Você não publica em nome dela.
