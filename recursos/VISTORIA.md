# Vistoria do acervo e critérios de distribuição

## Cobertura registrada

A revisão juntou o inventário bruto anterior com uma nova busca nas bibliotecas e caches de skills, nos projetos locais e no volume de projetos do Drive disponível. Foram percorridas **25 das 26 raízes mapeadas**. O segundo volume do Drive estava desmontado ao executar essa passagem. Não houve leitura de áreas pessoais ou de credenciais.

Depois da passagem local, o conector permitiu conferir os índices das duas contas. O primeiro índice tinha 28 pastas de projeto. No volume que estava desmontado, as quatro áreas principais reuniam 35 subpastas. A conferência foi de metadados. Os descendentes dessas pastas não contaram como manifestos lidos.

| Medida | Resultado |
|---|---:|
| Ocorrências de manifestos cruzadas por caminho | 10.223 |
| Ocorrências com texto legível | 10.155 |
| Conteúdos distintos por SHA-256 | 3.868 |
| Nomes distintos de skills | 2.233 |
| Nomes distintos de agentes | 195 |
| Nomes sem manifesto legível | 21 |
| Entradas exportadas para busca pública | 2.283 |
| Skills instaláveis, agentes e pacotes | 105 / 33 / 42 |

Cada manifesto legível passou por leitura automatizada, agrupamento por nome e hash, extração de descrição, classificação temática e verificação de indícios de licença. Licenças anexas e versões divergentes foram registradas como evidência para a curadoria. Procedência e pacote completo foram conferidos separadamente para as novas importações. As referências ainda dependem de confirmação da origem, licença, compatibilidade e revisão de scripts. A varredura não executou skills encontradas.

## Áreas que podem ser pesquisadas

| Área | Referências públicas |
|---|---:|
| imagem, design e 3D | 310 |
| qualidade e manutenção | 291 |
| IA, ferramentas e automação | 281 |
| sites e aplicações | 270 |
| APIs, dados e integrações | 178 |
| especializado ou sem domínio claro | 172 |
| documentação e trabalho | 162 |
| jogos e simulação | 148 |
| infraestrutura e operação | 145 |
| vídeo e pós-produção | 139 |
| roteiro, fontes e público | 123 |
| narração, música e áudio | 35 |
| marketing e negócios | 29 |

## Como um item muda de estado

1. **Encontrado.** O manifesto dá nome e função. Cópias idênticas são conciliadas por hash e variantes ficam registradas.
2. **Referência.** Um nome genérico e sua categoria ficam disponíveis para pesquisa. Mantenha uma evidência de origem antes de recomendar instalação.
3. **Instalável.** Confira licença, origem, dependências e componentes completos. Preserve o aviso e registre a versão. Testes de uso são anotados separadamente da procedência.
4. **Adaptação original.** Quando a técnica é reaproveitável, escreva um procedimento próprio com caso sintético, entrada, evidência e saída. Isso serve aos fluxos dos projetos de origem sem transportar suas preferências para outra pessoa.

Scripts, integrações, pesos e imagens encontrados nas pastas de projetos foram levantados por metadados. Esses volumes não indicam propriedade, licença ou revisão manual de cada arquivo. Os casos do repositório documentam técnicas e experimentos que podem ser adaptados.
