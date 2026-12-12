# Escolher IA e ferramentas pelo que elas conseguem fazer

| Ambiente | Primeiro resultado | Restrição a conferir |
|---|---|---|
| ChatGPT, Claude ou Gemini na web/celular | Briefing, roteiro, análise de referências e texto de publicação. Cole o prompt inicial e salve o resultado | Confirme acesso a arquivos, navegação, áudio, vídeo e execução no seu plano |
| Claude Code, Codex ou outro agente com terminal | Criar pasta, preparar dependências, executar scripts e conferir resultados | Use a pasta do projeto. Dê acesso apenas aos arquivos e ferramentas necessários |
| Midjourney ou gerador visual | Quadro e direção visual com consistência entre cenas | Verifique termos e exportação. Use a imagem como insumo de um editor ou terminal |
| CapCut, Premiere, DaVinci, Blender | Edição manual, composição, 3D e exportação | Use a lista de cortes, faixas separadas e SRT. Teste a importação primeiro |
| Voz, imagem, música ou vídeo por API | Automatizar uma etapa definida do pipeline | Confirme preço, consentimento, retenção de dados e direitos da saída |
| Modelo local ou GPU remota | Inferência repetível para uma etapa com volume alto | Teste memória, idioma e custo real antes de dimensionar o lote |

Num celular, é possível escrever roteiro, narrar e editar manualmente. Se o passo escolhido exige terminal, use uma máquina de confiança ou uma VM autorizada. A assinatura do chat, a API e o aluguel da máquina podem ter cobranças separadas.

## Quanto do computador usar

- **Compartilhado:** uma tarefa por vez, prévia curta e resolução menor. O script `rodar_local.py --perfil compartilhado` reduz prioridade de CPU quando o sistema oferece esse recurso. Confira RAM, VRAM e I/O. Prioridade de CPU não reserva memória e o jogo ainda pode travar.
- **Dedicado:** rode o mesmo trecho com a máquina livre, monitore recursos e aumente em degraus. Evite esgotar RAM ou VRAM. Registre qualidade, duração e pico.
- **Nuvem:** selecione região, tipo de GPU e tamanho do disco pelo trecho real. Estime instância, disco e tráfego, preserve só artefatos autorizados e confira desligamento e cobrança do armazenamento quando terminar.
- **Manual ou leve:** para um PC básico, use voz gravada, imagens próprias, edição manual ou montagem simples em CPU. Obsidian é opcional. Um arquivo Markdown e o editor do sistema bastam para o briefing.

Para trabalho longo, abra um terminal separado ou multiplexer da sua máquina. Rode o comando local com arquivo de saída e ID. A conversa pode acompanhar caminho, último estado e erro. `rodar_local.py` acompanha o processo em primeiro plano no terminal em que foi aberto. Mantenha esse terminal aberto ou use um gerenciador de sessões autorizado. Um render local usa os recursos da máquina, e novas chamadas de API continuam sendo cobradas conforme o serviço.
