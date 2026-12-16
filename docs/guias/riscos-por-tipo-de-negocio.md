# Riscos por tipo de negócio

> Para a IA: abra este guia quando a triagem da seção 4 do [AGENTS.md](../../AGENTS.md) disser que há regra de
> órgão público, dinheiro ou dado de outra pessoa, ou decisão cara de desfazer. Ele não substitui um profissional.
> Ele serve para a pessoa **saber o que perguntar e a quem**, antes da primeira venda.

Regras mudam e variam por cidade e estado. Este guia não traz valores, prazos nem números de lei que envelhecem:
ele diz **onde conferir**. Nunca afirme de cabeça que algo é permitido. Diga "confira em X antes de vender".

---

## 1. Como usar

1. Ache o tipo de negócio na tabela da seção 2. Pode ser mais de um (marmita entregue por motoboy é comida e
   entrega).
2. Leia a linha para a pessoa **em palavras simples**, sem assustar: "antes da primeira venda, vale ligar na
   vigilância sanitária da sua cidade e perguntar o que precisa para vender comida feita em casa".
3. Registre em `.agente-local/decisoes.md` o que ela vai conferir e quando.
4. **Portão:** a etapa 5 (publicar, cobrar, operar) só começa depois que ela disser que conferiu, ou depois que
   ela decidir conscientemente seguir em pequena escala, entre conhecidos, assumindo o risco. Anote a decisão.

---

## 2. Tabela rápida

| Tipo de negócio | O que costuma ter regra | Onde conferir |
|---|---|---|
| Comida feita em casa, doces, marmitas, bebidas | licença sanitária, rotulagem, alergênicos, validade, transporte refrigerado | vigilância sanitária do município; Anvisa (rotulagem); Portal do Empreendedor (atividades permitidas ao MEI) |
| Cosméticos, sabonetes, velas aromáticas | notificação ou registro do produto, rotulagem | Anvisa; vigilância sanitária |
| Saúde, terapias, estética, nutrição, psicologia | registro no conselho da profissão, o que pode ser prometido em anúncio, prontuário | conselho de classe (CRM, CRN, CRP, CREFITO…); vigilância sanitária |
| Educação, cursos, aulas | o que pode ser chamado de "certificado" ou "diploma", contrato com menor | MEC para curso regular; Código de Defesa do Consumidor para cursos livres |
| Trabalho com crianças e adolescentes | autorização dos responsáveis, imagem de menor, ambiente seguro | ECA; conselho tutelar em dúvida |
| Transporte de carga e frete | registro de transportador, documento de cada viagem, piso de frete, seguro, vale-pedágio, jornada do motorista | ANTT; sindicato ou associação do setor; contador |
| Transporte de pessoas, aplicativos de corrida | licença municipal, seguro de passageiro | prefeitura (secretaria de mobilidade) |
| Bebida alcoólica | registro de produtor, venda a menor, anúncio | Ministério da Agricultura (MAPA); prefeitura |
| Animais, pet, ração | responsável técnico, registro de produto | conselho de medicina veterinária; MAPA |
| Imóveis, aluguel, intermediação | corretor registrado, contrato | CRECI; advogado |
| Finanças, empréstimo, investimento, criptoativo, "renda garantida" | autorização para operar, oferta pública, promessa de ganho | Banco Central; CVM. **Na dúvida, não ofereça.** |
| Guardar ou repassar dinheiro de outras pessoas (marketplace, garantia, carteira digital, vaquinha) | só instituição autorizada pode guardar dinheiro de terceiros | Banco Central; use um parceiro de pagamento autorizado que faça a divisão e a retenção. Ver seção 3. |
| Dados pessoais de clientes (cadastro, saúde, localização, fotos) | base legal, finalidade, pedido de exclusão, vazamento | ANPD (LGPD); [privacidade](../comunidade/privacidade.md) |
| Sorteio, rifa, promoção com prêmio | autorização prévia | Ministério da Fazenda (Secretaria de Prêmios e Apostas) |
| Apostas e jogos com dinheiro | regulação própria e restrita | **não construa sem advogado** |
| Venda online em geral | direito de arrependimento, informação clara de preço e prazo, troca | Código de Defesa do Consumidor; Procon |
| Marca e nome | colisão com marca registrada | INPI (busca gratuita); ver [perguntas por tipo de projeto](perguntas-por-tipo-de-projeto.md#verificar-mercado-e-marca) |
| Uso de música, imagem, fonte, voz de terceiros | licença | [créditos de terceiros](../legal/creditos-de-terceiros.md) |
| Emissão de nota e impostos | enquadramento, limite de faturamento | contador; Portal do Empreendedor |

Se o tipo de negócio não está aqui, pergunte: "existe algum órgão que fiscaliza quem faz isso?". Se a pessoa não
souber, pesquise com ela e cite a fonte oficial. Não invente.

---

## 3. Dinheiro de terceiros: o risco que mais mata projeto

Sinais de que o projeto vai **guardar ou repassar dinheiro de outras pessoas**:

- quem compra paga para a plataforma, e a plataforma paga quem vende depois;
- o dinheiro fica "travado" até a entrega ser confirmada (garantia);
- existe saldo, carteira, crédito ou cashback que a pessoa pode sacar;
- a plataforma antecipa recebíveis ou empresta.

Nesses casos:

1. **Não guarde dinheiro na conta da pessoa ou do projeto.** Use um parceiro de pagamento autorizado que ofereça
   divisão de pagamento e retenção (vários meios de pagamento brasileiros oferecem). O dinheiro passa pelo
   parceiro, não por você.
2. **Escreva quem responde por cada falha**: entrega não feita, produto errado, fraude, estorno, chargeback.
3. **Confira com advogado do setor antes de operar**, não depois. Uma conversa de uma hora custa menos que uma
   multa.
4. **Para testar sem risco**, use o ambiente de teste do parceiro (veja a skill `pagamento-em-sandbox`) e cobre o
   primeiro serviço manualmente, por Pix direto para quem presta, enquanto valida a demanda.

> Exemplo real de teste: num projeto de frete com pagamento travado até a entrega, o método sem este guia teria
> produzido "um mural bonito e ilegal". A exigência de parceiro autorizado só apareceu porque o entrevistado
> conhecia o setor.

---

## 4. Quando chamar um profissional

| Situação | Quem chamar |
|---|---|
| Dúvida se a atividade pode ser MEI, qual imposto, nota fiscal | contador |
| Contrato com cliente, termos de uso, responsabilidade em caso de dano | advogado |
| Setor regulado (saúde, transporte, finanças, alimentos em escala) | advogado ou consultor do setor |
| Sistema que guarda dinheiro, documentos ou dados sensíveis de muita gente | profissional técnico responsável (ver [sistema com dinheiro e dados](sistema-com-dinheiro-e-dados.md#quem-responde)) |

Muitas cidades têm atendimento gratuito ao empreendedor (Sebrae, sala do empreendedor da prefeitura, núcleos de
prática jurídica de faculdades). Indique antes de sugerir consulta paga.

---

## 5. O que registrar

- `.agente-local/decisoes.md`: o que precisa ser conferido, com quem, e o que a pessoa decidiu.
- `PASSAGEM.md`: se o portão da etapa 5 está aberto ou fechado e por quê.
