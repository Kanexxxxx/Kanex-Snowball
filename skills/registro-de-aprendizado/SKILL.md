---
name: registro-de-aprendizado
description: Transformar problemas resolvidos, erros corrigidos e experimentos em conhecimento estruturado, sanitizado e reutilizável para futuras sessões ou contribuição Snowball.
---

# Registro estruturado de aprendizado reutilizável

## Quando usar
- Ao concluir uma etapa relevante, corrigir um bug difícil, descobrir uma alternativa melhor ou encerrar um experimento que falhou (falhas bem documentadas valem tanto quanto acertos).

## Encadeamento obrigatório
Registre sempre os 10 elos da cadeia de conhecimento:
`Problema → contexto → tentativa → ferramenta → decisão → resultado → erro → correção → aprendizado → aplicação futura`

## Procedimento
1. **Separe as camadas:** mantenha detalhes específicos e credenciais na Camada A/B local (`.agente-local/` ou `PASSAGEM.md`).
2. **Classifique a evidência:** marque honestamente se é `experiencia_pessoal`, `observacao`, `experimento` ou `evidencia_replicada`, incluindo limitações e contraindicações.
3. **Proposta opcional ao Snowball:** somente se o aprendizado puder ajudar outras pessoas, gere uma prévia sanitizada com `python ferramentas/contribuir.py`, revise exatamente o que foi removido (`security/scanner.py`) e deixe a pessoa decidir se quer ou não enviar.
4. **Nunca envie automaticamente** nem misture preferências pessoais como se fossem regras universais.
