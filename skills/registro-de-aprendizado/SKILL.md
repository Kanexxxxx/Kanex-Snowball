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

## Exemplo

```markdown
## 2026-12-14: formulário de encomenda perdia pedidos

- Problema: 3 de 20 pedidos de teste não chegaram à planilha.
- Contexto: formulário no site estático, envio para planilha por automação gratuita.
- Tentativa: reenviar com intervalo maior. Não resolveu.
- Ferramenta: o log da automação mostrou "limite de execuções por minuto".
- Decisão: juntar os pedidos numa fila e enviar a cada 5 minutos.
- Resultado: 40 de 40 pedidos chegaram.
- Erro: eu supus que era o formulário; era o limite da automação.
- Correção: olhar o log da ferramenta do meio antes de mexer no começo.
- Aprendizado: automação gratuita tem limite por minuto; com pico de pedidos, use fila.
- Aplicação futura: todo formulário com automação recebe um teste de 20 envios seguidos.
- Evidência: experimento (40 envios, um dia). Limitação: não testei com 200.
```

Só a linha de aprendizado e a de aplicação futura vão para uma proposta de contribuição. Nome do site, planilha
e link da automação ficam no projeto.

## Se… então

| Se… | Então |
|---|---|
| o aprendizado depende do gosto da pessoa | registre em `.agente-local/perfil.md`, não como regra |
| o experimento falhou | registre do mesmo jeito: é o que mais evita repetir o erro |
| há chave, link privado ou dado de cliente | não entra no registro nem na proposta |
| o achado contradiz um guia do Snowball | proponha a correção com a evidência |

## Como conferir

- [ ] Os 10 elos estão preenchidos, inclusive o erro.
- [ ] O tipo de evidência e a limitação estão escritos.
- [ ] A prévia de contribuição não tem nome, link privado nem credencial.
- [ ] Nada foi enviado sem a pessoa aprovar o texto final.
