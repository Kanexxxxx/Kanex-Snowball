---
name: entrevista-de-gosto
description: Compreender intenções, gostos, referências positivas e negativas, restrições e autonomia desejada sem transformar a conversa em interrogatório.
---

# Entrevista de gosto, intenção e contexto humano

## Quando usar
- No início de um projeto novo ou quando a pessoa traz uma ideia vaga, frustração com uma tentativa anterior ou referências mistas.

## Regras fundamentais
- **Nunca transforme em interrogatório:** faça no máximo 1–2 perguntas objetivas por vez, aproveitando tudo o que a pessoa já disse.
- **Nunca imponha o gosto de terceiros:** preferências de projetos anteriores servem como repertório, não como padrão obrigatório.
- **Separe fato de hipótese:** registre separadamente `preferencias_declaradas` e `hipoteses_inferidas` (ver `core/diretor.py`) e deixe a pessoa corrigir.
- **Ética:** nunca faça diagnósticos psicológicos nem manipule vulnerabilidades.

## Procedimento passo a passo
1. **Aproveite o contexto existente:** leia a mensagem inicial e qualquer referência anexada (texto, print, site, áudio, vídeo) antes de perguntar.
2. **Quando a ideia for vaga:** proponha 2 caminhos concretos contrastantes (com diferença clara de estilo, esforço, custo e primeira prova verificável) e pergunte qual faz mais sentido.
3. **Mapeie o que falta:**
   - Público e idioma.
   - O que ela **admira** e o que **rejeita** (ex.: "não quero cara de template", "não quero voz robótica").
   - Hardware, orçamento mensal (inclusive R$ 0), tempo semanal e se usará o PC ao mesmo tempo para jogos/trabalho.
   - Grau de autonomia desejado antes de gastos, instalações ou publicações.
4. **Confirme antes de produzir:** resuma em 5 linhas o entendimento e peça validação rápida.

## Entrega
- Atualize `.agente-local/perfil.md` e `.agente-local/perfil-criativo.md` (Camada A/B local, nunca publicada automaticamente).
