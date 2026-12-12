# Concluir com orçamento de tempo e contexto

Uma biblioteca pode conter centenas de recursos. Uma conversa trabalha melhor com o perfil, a etapa atual e os arquivos necessários. Ter um script salvo no disco não consome tokens sozinho. Instruções carregadas, delegações, leituras, saídas grandes e conectores podem aumentar contexto e uso.

1. Comece com uma habilidade e um resultado verificável. Use `python ferramentas/recursos.py buscar "transcrição"` para devolver poucos candidatos.
2. Instale o pacote relevante dentro do canal. Use um agente quando uma leitura independente ou uma especialidade resolver um problema observável.
3. Dê ao agente um arquivo de entrada, um resultado e um critério. Ferramentas locais fazem render, comparação e cálculos. Peça resumo com caminho do log em vez de imprimir a saída toda.
4. Registre a última versão aprovada, uma decisão e o primeiro teste da próxima sessão em PASSAGEM.md. Se a IA chegar ao limite, o criador consegue continuar manualmente ou abrir a mesma passagem em outra ferramenta.
5. Compare dois pilotos de porte parecido. Registre minutos, número de tentativas, uso informado pelo provedor e defeitos remanescentes. Ajuste só o processo que gerou retrabalho.

Para uma fila, mantenha um ID por item e um resultado por tentativa. Rode fora da janela de chat com terminal separado. A fila só avança quando o arquivo que ela depende existe e foi conferido. Em caso de falha retome o item, preservando saídas aprovadas.
