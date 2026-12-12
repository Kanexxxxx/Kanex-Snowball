# Política de Privacidade — Kanex Snowball

## Princípio fundamental
O Kanex Snowball **não realiza telemetria oculta, não coleta conversas privadas e não envia arquivos do seu computador automaticamente** para o GitHub ou para serviços externos.

## Separação rigorosa de camadas
1. **Camada A — Privada do usuário (`.agente-local/perfil.md`, históricos pessoais, credenciais):** permanece exclusivamente sob controle local do usuário e fora do versionamento público (`.gitignore`).
2. **Camada B — Projeto do usuário (`.agente-local/`, `PASSAGEM.md`, arquivos do trabalho):** permanece local; nunca é enviada à comunidade sem decisão explícita.
3. **Camada C — Proposta comunitária (quarentena):** somente preparada quando o usuário escolhe voluntariamente compartilhar um aprendizado, após prévia explícita e sanitização.
4. **Camada D — Conhecimento comunitário validado:** versão generalizada, revisada e aprovada pelo fundador.

## O que deve ser removido antes de qualquer contribuição
Antes de enviar uma issue, experiência ou pull request, remova ou substitua por exemplos genéricos:
- Nomes pessoais de terceiros, endereços, telefones, CPF/CNPJ e e-mails privados.
- Chaves de API, tokens, senhas, cookies, arquivos `.env` e credenciais.
- Caminhos de pastas pessoais no Windows, macOS e Linux.
- Dados financeiros privados, extratos, contratos confidenciais ou informações de clientes.
- Conversas privadas completas e materiais protegidos por direitos autorais sem autorização.

## Aviso sobre repositórios públicos
Qualquer conteúdo voluntariamente publicado em um repositório público do GitHub pode ser copiado, indexado, arquivado ou incluído em forks externos. Não podemos garantir a remoção de cópias fora do repositório oficial após a publicação.

## Ferramenta de apoio
Use `python ferramentas/contribuir.py` e `python security/scanner.py` antes de publicar para detectar automaticamente caminhos pessoais, e-mails, tokens e segredos acidentais.

## O que o portal carrega de terceiros
O portal (GitHub Pages) não tem login, cookies de rastreamento nem análise de audiência. Ele faz só três tipos de pedido a terceiros:

| Serviço | Para quê | O que o serviço vê |
|---|---|---|
| GitHub Pages | hospedar as páginas | o endereço IP e a página pedida, como qualquer site |
| Google Fonts | as fontes Atkinson Hyperlegible e JetBrains Mono (a Unbounded dos títulos vem do próprio site) | o endereço IP ao baixar a fonte |
| VLibras (gov.br) | traduzir o conteúdo para Libras | o endereço IP; o texto só é enviado quando você usa o tradutor |

As preferências de tema, tamanho de letra e contraste ficam no `localStorage` do seu navegador e não saem dele.
