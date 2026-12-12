# Geração 1 — Conhecimento Fundacional Sanitizado (Kanex Snowball)

> Este documento reúne padrões técnicos, estratégicos e de colaboração humano-IA extraídos da experiência real de múltiplos projetos (sites, e-commerce, CRM, agendamento, serviço antigolpe, aplicativos locais, bots de assinatura, jogos, laboratórios de simulação e produção audiovisual/3D), totalmente **generalizados e sanitizados** para uso universal. Nenhum dado pessoal, credencial, caminho privado ou material confidencial está incluído.

---

## 1. Continuidade entre sessões
- **Problema:** Modelos de IA iniciam sessões novas sem memória confiável do que foi decidido anteriormente, levando à perda de requisitos e retrabalho.
- **Solução comprovada:** Persistir estado em três artefatos leves no próprio repositório do projeto:
  1. `PASSAGEM.md` (último resultado aprovado, arquivos principais e próxima ação concreta);
  2. Registro de decisões (`decisoes.md` ou `.agente-local/estado-projeto.json`) com *o quê*, *por quê* e *alternativas descartadas*;
  3. Perfis locais separados do código versionado (`.agente-local/`).
- **Aplicação futura:** `core/diretor.py`, `PASSAGEM.md` e adaptadores em `adapters/plataformas.py`.

## 2. Segurança por arquitetura (Sandbox e Paper-Only)
- **Problema:** Depender apenas de avisos em texto para evitar gastos, cobranças reais ou operações perigosas falha quando um script é executado sob pressa ou erro de configuração.
- **Solução comprovada:**
  - Sistemas de vendas e agendamento mantêm bloqueio explícito em ambiente local até validação de checkout em sandbox.
  - Bots de assinatura com gateway (ex.: PIX / Asaas / Stripe) rodam primeiro em **SANDBOX** com verificação de `/health` HTTP 200 antes de qualquer chave real.
  - Laboratórios de estratégia/finanças impõem modo **somente simulação (paper)** no código, sem incluir cliente de escrita em corretoras/exchanges.
- **Aplicação futura:** `skills/pagamento-em-sandbox`, `security/scanner.py` e `core/diretor.py`.

## 3. Explicabilidade e qualidade sem genericidade
- **Problema:** Interfaces, textos ou diagnósticos gerados rapidamente por IA tendem a ser opacos ("é golpe", "pronto", "solução otimizada") e visualmente indistinguíveis de moldes genéricos.
- **Solução comprovada:**
  - Em ferramentas de verificação e decisão, mostrar sempre **os motivos e evidências** em português claro, separando fato observado de incerteza.
  - Em marketing sazonal e páginas personalizadas, partir do contexto emocional real do público e testar uma versão navegável pequena antes de escalar.
  - Validar contraste em tema claro e escuro e responsividade mobile como critério obrigatório.
- **Aplicação futura:** `docs/essencia/qualidade-sem-generico.md`, `skills/diagnostico-de-generico`, `recursos/agentes/psicologia-do-publico.md`.

## 4. Audiovisual e 3D com orçamento zero e QA em 3 camadas
- **Problema:** Custos de APIs de narração/vídeo inviabilizam iniciantes sem orçamento; além disso, checagens rasas aceitam arquivos inválidos ou legendas fora de sincronia.
- **Solução comprovada:**
  - Quando o orçamento for R$ 0, substituir serviços pagos por ferramentas locais gratuitas (ex.: Blender EEVEE Next, gravação própria ou TTS local testado em frase PT-BR real) e declarar limitações com honestidade.
  - Separar validação em 3 camadas: (1) técnica por código (assinatura binária, decodificação FFmpeg, hash imutável); (2) revisão especializada independente de imagem/áudio/continuidade; (3) aprovação humana explícita.
  - Manter cópias de entrega com conferência de checksum SHA-256.
- **Aplicação futura:** `ferramentas/piloto_gate.py`, `models/catalogo.json`, `skills/qa-cena-e-continuidade`, `skills/qa-narracao-sync`.

## 5. Sites, sistemas e arquitetura por etapas
- **Problema:** Tentar entregar app inteiro (UI, API, automação, segurança, painel) em um único passo gera regressões difíceis de diagnosticar.
- **Solução comprovada:**
  - Dividir em módulos/etapas verificáveis (ex.: entrada/mensageria, automação, segurança, painel, catálogo).
  - Fornecer script reproduzível de preparação de ambiente e validação de conexões no build.
  - Testar fluxos reais + casos negativos (ex.: DELETE sem corpo inesperado, campos inválidos, falha de rede, acessibilidade de teclado e contraste).
- **Aplicação futura:** `docs/guias/sites-e-sistemas.md`, `skills/briefing-de-site`, `skills/contrato-de-api`.

## 6. Desenvolvimento solo de jogos
- **Problema:** Projetos solo de jogos frequentemente sofrem com expansão infinita de escopo, gastos prematuros em assets e abandono após pausas.
- **Solução comprovada:**
  - Registrar progresso concreto por mecânica/sistema (`ESTADO.md`) e congelar compras até o loop jogável provar diversão (objetivo, ação, vitória, derrota e reinício).
  - Reaproveitar pipelines híbridos (protótipo de conceito → malha 3D → otimização no Blender → motor alvo Web/Godot/Roblox) com validação técnica no motor.
- **Aplicação futura:** `docs/guias/jogos.md`, `skills/teste-de-mecanica`.

## 7. Anti-padrões recorrentes das IAs
Com base na análise agregada de sessões reais em múltiplas ferramentas de IA, os erros mais frequentes e suas contramedidas no Kanex Snowball são:

| Anti-padrão observado nas IAs | Contramedida implementada no Snowball |
|---|---|
| Pesquisa superficial (ler apenas nomes de arquivos) | Busca híbrida (`biblioteca.py`/`recursos.py`) + níveis de maturidade 0–4 + exigência de evidência |
| Declarar conclusão apenas pela presença de arquivos | `piloto_gate.py` valida assinatura binária, decodificação e hashes; `ativacao.py` declara explicitamente que presença de arquivo ≠ integração nativa comprovada |
| Entregas genéricas / "cara de IA" | Contrato `docs/essencia/qualidade-sem-generico.md` + prova pequena obrigatória antes de produção extensa |
| Perda de contexto / repetição de perguntas | `core/diretor.py` com estado persistente, perfil declarado vs inferido e `PASSAGEM.md` |
| Misturar dados privados com código público | Separação de camadas A–E (`core/memoria.py`) + scanner de sanitização (`security/scanner.py`) |
| Excesso de simplificação em skills | Skills aprofundadas com procedimento, árvore de decisão, critérios objetivos e erros frequentes |
