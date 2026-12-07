---
name: qa-cena-e-continuidade
description: Inspecionar identidade visual, composição, anatomia, causa-e-consequência e continuidade em amostras e masters audiovisuais.
---

# Inspecionar identidade, composição e continuidade

## Quando usar e quando não usar
- **Use** em toda amostra visual (pré-render) e em todo master de vídeo/animação antes da entrega.
- **Não use** como substituto de validação técnica (`piloto_gate.py`, FFprobe/FFmpeg) nem de revisão de áudio (`qa-narracao-sync`).

## Entradas necessárias
- Direção visual e roteiro aprovado.
- Master ou amostra em imagem/vídeo real (nunca texto renomeado).
- Folha de quadros (início, meio, fim e todas as transições/cortes).

## Procedimento passo a passo
1. **Teste sem som:** assista ou leia a sequência de quadros sem áudio. A ação principal e sua consequência ficam compreensíveis? Se não, marque falha de clareza visual.
2. **Identidade e continuidade entre cortes:** compare personagem, figurino, paleta, iluminação, lado do quadro (regra dos 180°) e objetos em cena entre quadros consecutivos.
3. **Anatomia e artefatos:** procure mãos/dedos deformados, olhos desalinhados, texto ilegível/borrado, objetos fundindo-se ao fundo ou saltos bruscos de proporção.
4. **Legibilidade e composição:** verifique se legendas, títulos ou interface de plataformas (YouTube Shorts, TikTok, Reels) não cobrem o rosto ou a ação principal.
5. **Classificação de gravidade:**
   - **Crítico (bloqueia entrega):** personagem muda de aparência, ação não ocorre, artefato óbvio em primeiro plano, texto ilegível ou quadro corrompido.
   - **Alto (corrigir antes de aprovar):** salto de iluminação/enquadramento, legenda sobrepondo ponto focal.
   - **Baixo (registrar):** detalhe menor em plano de fundo que não quebra compreensão.

## Árvore de decisão
- Há defeito **Crítico** ou **Alto**? → Reprovar, indicar timestamp (`mm:ss`), causa provável e se exige **regeneração de cena** ou **ajuste de corte/overlay**.
- Apenas **Baixo** ou zero defeitos? → Aprovar Camada 2 visual, registrar hash SHA-256 do arquivo revisado em `hashes_revisados` e encaminhar para Camada 3 (aprovação humana).

## Erros frequentes e correção
- *Aprovar apenas porque FFprobe passou:* resolução 4K e 60 fps não comprovam continuidade nem qualidade editorial.
- *Editar o vídeo após revisar sem atualizar o hash:* sempre recalcular SHA-256 e revalidar.

## Entrega e aprendizado
- Relatório local com timestamps, gravidade, evidências observadas e SHA-256 do artefato avaliado. Registre falhas recorrentes de geração na passagem do projeto.
