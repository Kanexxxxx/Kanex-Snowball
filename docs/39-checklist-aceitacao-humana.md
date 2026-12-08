# Checklist de Aceitação Humana Exclusiva do Fundador (`@Kanexxxxx`)

Este documento separa formalmente o que testes automatizados conseguem comprovar (integridade SHA-256, segurança estática, comportamento de CLI, recuperação de falhas) do que **exige julgamento humano expresso do fundador** — e nunca pode ser autoaprovado por agentes.

---

## 1. Qualidade Visual & Identidade (`site/direcoes.html`)
- [ ] Avaliar ao vivo as 3 propostas preservadas em `site/direcoes.html` (*Aurora Glacial*, *Blueprint Técnico Polar*, *Papel Ártico Editorial*) e o demonstrador generativo *Crystallization Accretion*.
- [ ] Decidir qual direção será a identidade oficial do portal e dos cards.
- [ ] Fornecer a **logo oficial aprovada** para substituição 1-por-1 em `assets/brand/logo-fundador-slot.svg` (espelhada automaticamente em `site/logo-fundador-slot.svg` por `ferramentas/gerar_site_dados.py`).

## 2. Experiência Real de Uso (README & Instalação)
- [ ] Testar o início no celular/chat sem pasta e o instalador Windows endurecido (`setup/instalar.ps1`) em uma sessão limpa.
- [ ] Confirmar que o tom, a organização, os emojis e os cards SVG animados do `README.md` representam a visão da marca.

## 3. Releases Oficiais & GitHub Pages
- [ ] Autorizar explicitamente o merge do PR na `main` (nenhum agente executa merge automático).
- [ ] Disparar manualmente o workflow `Publicar Portal Oficial (GitHub Pages)` na `main`.
- [ ] Quando desejar publicar os binários nativos Go, criar e enviar a tag oficial (ex.: `v2.1.0`) ou acionar `workflow_dispatch` com `publicar_release: true` em `.github/workflows/release-cli.yml`.

## 4. Aprovação Criptográfica (Opcional / Recomendada para Entregas Críticas)
Para assinar autenticamente um artefato em `core/diretor.py`:
```sh
ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n kanex-snowball-aprovacao .agente-local/aprovacao.json
python -m core.diretor --projeto . registrar aprovacao-humana concluido \
  --nota "Aprovação do fundador" \
  --evidencia relatorio-validacao-independente.json \
  --responsavel humano \
  --comprovante-humano .agente-local/aprovacao.json \
  --assinatura-ssh .agente-local/aprovacao.json.sig \
  --chaves-autorizadas /etc/kanex-snowball/allowed_signers \
  --exigir-autenticacao
```

No Linux e no macOS, um administrador provisiona a lista de chaves em `/etc/kanex-snowball/allowed_signers`. O verificador precisa de acesso somente de leitura ao arquivo e ao diretório. No Windows, use a verificação do GitHub para o modo estrito. Ela confere o proprietário, a revisão atual do PR oficial e o hash do artefato.
