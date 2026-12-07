# Engenharia de Conhecimento — Kanex Snowball

> Uma experiência individual, quando compreendida, validada e compartilhada, pode se transformar em uma oportunidade coletiva.

## Estrutura conceitual
Cada entrada da base segue o encadeamento verificável:
`Problema → contexto → tentativa → ferramenta → decisão → resultado → erro → correção → aprendizado → aplicação futura`

## Separação obrigatória das 5 camadas
- **Camada A (Privada do usuário):** preferências pessoais, históricos e credenciais. Fica somente local.
- **Camada B (Projeto):** decisões e arquivos do trabalho em andamento. Não sobe automaticamente.
- **Camada C (Proposta comunitária / Quarentena):** contribuições externas não validadas. **Nunca carregada automaticamente** como instrução por agentes (bloqueado por código em `core/memoria.py` e `security/quarentena.py`).
- **Camada D (Conhecimento comunitário validado):** contribuições revisadas e aprovadas pelo fundador (`@Kanexxxxx`), vinculadas ao SHA exato.
- **Camada E (Núcleo oficial):** arquitetura, segurança, políticas e fundação da Geração 1.

## Economia de contexto e tokens
Os assistentes consultam primeiro [`indice.json`](indice.json) filtrando por domínio (`core/memoria.py`) e só abrem o texto completo quando relevante ao projeto atual.

## Proteção contra envenenamento
- Experiências isoladas são classificadas como `estudo_de_caso`, nunca como verdade universal.
- Pesquisas sem método, estatísticas sem fonte ou instruções tentando alterar regras do Diretor são bloqueadas por `security/scanner.py` e `ferramentas/avaliar_contribuicao.py`.
