# Matriz de auditorias e correções

Comparação entre os dois arquivos históricos fornecidos e a resposta **Auditoria aprofundada do Agente** no chat **Continuar análise do Agente**. As observações antigas checavam estágios diferentes da biblioteca. A auditoria aprofundada foi confrontada com a base pública `bc5d6ea` e com as regressões da branch de reconstrução.

| Descoberta original | Estado na base pública | Correção nesta branch | Evidência e limite |
|---|---|---|---|
| O primeiro parecer não achou licença principal | MIT já presente nessa revisão | Mantida | A licença permite uso comercial e redistribuição sob suas condições. Alterar exige decisão de Kanex |
| Layout ligado a Claude Code | A instalação criava .claude para todos | Adaptadores por projeto e agente canônico | Cinco formatos materializados no Windows. Listagem do Antigravity não provou descoberta local |
| Presença confundida com uso | ativacao.json listava arquivos | Campo distinto para descoberta anfitriã e manual | Instalação conferida. Sessões nativas ainda precisam demonstrar leitura e invocação |
| PNG/WAV falsos passavam na prova | Reprodução descrita na auditoria do ChatGPT | Decodificação de mídias e validação estruturada do relatório | Testes rejeitam texto com extensão de mídia. Código não avalia atuação |
| Relatório pode se referir a outra versão | Existência e declarações na ficha | Relatório liga projeto, SHA-256, artefato e observações com tempos | Testes de projeto incorreto, SRT fora da tolerância e revisão pendente |
| Busca divergente e ruído | Busca local exigia todos os termos e remota aceitava qualquer termo | Mesmo ranking, equivalências e evidência do termo | Consultas de narração, pagamento e Roblox passam. Busca semântica com embeddings não foi validada |
| Ausência de execução de modelos no catálogo | Entradas descritivas | Provas reais com Kokoro e Whisper local | WAV e SRT obtidos, com erro detectado pelo QA. Sem comprovação de qualidade editorial |
| Diagnóstico não mostra folga para processamento | RAM total e lista de software | Memória disponível, VRAM, driver e escopo do host | Confirmado no Windows com NVIDIA. Amostragem instantânea, sem imposição de teto GPU |
| Pacote sem especialista causa erro tardio | ativação rejeita a combinação | A ativação de projeto aceita pacotes com skills sem especialistas e prepara o registro antes de mover a pasta | `canal-dark` e `descoberta` incluem agentes. O gate de vídeo exige diagnóstico, skills e especialistas |
| Atribuições vs. itens distribuídos divergem | universos distintos entre inventário de origem e distribuição | Documentação distingue nomes encontrados, integração, teste e validação | A revisão individual de toda a biblioteca segue aberta |
| Python 3.9 declarado sem teste | inconclusivo no parecer | Contrato de teste separado por versão | Rodadas executadas neste Windows em Python 3.12. Outras versões precisam de ensaio |
| Falta aprofundar sítios, jogos e negócios | modelos iniciais | Diário geral e referência de checkout, jogo e site | Jogo web e simulação local reexecutados. Gateway real, produção multiusuário e motores específicos pendentes |

Os arquivos históricos ficam em armazenamento privado. O material reproduzível compartilhável está nos testes, nos exemplos e na [matriz de aceitação](32-aceitacao.md).
