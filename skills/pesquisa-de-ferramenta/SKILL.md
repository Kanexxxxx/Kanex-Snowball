---
name: pesquisa-de-ferramenta
description: Comparar e validar ferramentas, bibliotecas, modelos de IA e soluções manuais com base em tarefa, hardware, licença, custo, privacidade e teste real.
---

# Pesquisa inteligente de ferramentas e alternativas

## Quando usar
- Quando a biblioteca instalada não cobre uma necessidade ou quando houver dúvida entre usar IA local, API paga, script próprio ou processo manual.

## Princípio central
**Não imponha inteligência artificial** a problemas que uma ferramenta tradicional, um script determinístico ou um fluxo manual resolvem com mais confiabilidade e menor custo.

## Ficha obrigatória de comparação
Antes de recomendar qualquer opção, preencha para ao menos 2 alternativas:
1. **Problema exato e idioma** (ex.: narração PT-BR natural, checkout PIX sandbox, render 3D).
2. **Ambiente e hardware real** (`ferramentas/ambiente.py` — SO, RAM, VRAM, CPU, local vs nuvem).
3. **Orçamento e custos** (inicial, recorrente, cota gratuita e limites reais).
4. **Procedência e licenças** (fonte oficial, manutenção ativa, licença do código, licença dos pesos e direitos sobre resultados).
5. **Privacidade e segurança** (dados saem da máquina? exige credenciais? dependências auditadas?).
6. **Prova curta recomendada** (ex.: 10 s de áudio, 1 requisição sandbox, 1 build limpo).

## Árvore de decisão
1. Consulte primeiro a busca híbrida local: `python setup/biblioteca.py buscar "<tarefa>"` e `models/catalogo.json`.
2. Se não houver recurso testado (Nível 3–4), pesquise em fontes oficiais, verifique segurança/licença com `auditor-de-dependencias` e apresente trade-offs claros.
3. Peça autorização explícita antes de instalar globalmente, criar conta ou consumir créditos.
4. Execute o teste curto e registre resultado, limitações e versão verificada no projeto.
