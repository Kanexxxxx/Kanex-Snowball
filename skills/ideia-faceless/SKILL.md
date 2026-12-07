---
name: ideia-faceless
description: Estruturar um canal faceless original com diferenciação real, regras de plataforma, viabilidade de produção e teste de piloto antes de escalar.
---

# Estruturar canal faceless com identidade e viabilidade

## Quando usar
- Quando alguém quer criar um canal sem aparecer (YouTube, Shorts, TikTok, Reels) e precisa evitar conteúdo repetitivo, bloqueios de monetização ou custos insustentáveis.

## Procedimento
1. **Defina ângulo autoral:** o que torna este canal reconhecível em 3 segundos (roteiro, voz, humor, edição, perspectiva ou ritmo)? Rejeite formatos de "copiar canal viral mudando o texto".
2. **Mapeie políticas e riscos reais:** verifique regras da plataforma sobre conteúdo repetitivo, divulgação de mídia sintética/IA, direitos autorais de áudio/imagens/quadrinhos e monetização — nunca prometa monetização garantida.
3. **Alinhe formato ao hardware e orçamento:**
   - Orçamento R$ 0 + PC simples → voz própria gravada, edição enxuta, assets CC0 ou vetoriais/capturas autorizadas.
   - GPU local intermediária/potente → Blender EEVEE Next, transcrição local (`faster-whisper`) e TTS local testado em PT-BR.
   - Orçamento controlado → definir teto por episódio em `.agente-local/orcamento-e-qa.md`.
4. **Piloto obrigatório antes da escala:** produza 1 piloto curto completo passando pelas 3 camadas do `piloto_gate.py` (técnica, revisão especializada e aprovação humana) antes de planejar 30 vídeos.

## Entrega
- Briefing em `.agente-local/perfil-do-canal.md` com público, formato, diferenciação, custos por episódio, riscos de direitos/política e plano do 1º piloto.
