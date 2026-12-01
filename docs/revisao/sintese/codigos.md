# Livro de códigos da síntese

Critérios de decisão (codificação aberta) agrupados em categorias (codificação axial). Ver `sintese.md`, seção 2.

## Desempenho

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K01 | Latência de consulta | Tempo de resposta de consultas (média, p95/p99, cauda) em busca, vetorial, cache, séries e outras cargas. | Vazão (K02, K03); tempo de construção do índice (K05); latência de rede ou de sincronização entre sistemas (K12, K13). | “latência de busca vetorial”; “latência de cauda por consulta”; “latência de cache em grande escala”; “latência de cauda da busca vetorial” |
| K02 | Vazão de escrita e ingestão | Taxa de inserção, ingestão ou publicação de mensagens/eventos que o sistema sustenta. | Vazão de leitura (K03); teto de escrita por falta de escala horizontal (K09); bloat causado pela escrita (K06). | “vazão de inserção exigida”; “vazão da fila”; “vazão de escrita alta”; “vazão de ingestão com cardinalidade crescente” |
| K03 | Vazão de leitura e concorrência | Consultas por segundo, leitores/consumidores concorrentes, conexões e contenção de bloqueios em leitura. | Latência de uma consulta isolada (K01); interferência entre cargas distintas (K07). | “vazão de consultas vetoriais”; “volume de consultas por segundo”; “contenção em leituras concorrentes”; “saturação de conexões nos picos de relatório” |
| K04 | Desempenho analítico e de agregação | Desempenho de agregações, varreduras e consultas analíticas complexas sobre muitas linhas. | Latência de consulta pontual ou de busca (K01); volume em si (K08). | “desempenho de agregação conforme o volume”; “desempenho em análise de bilhões de linhas”; “latência de agregações sobre hipertabelas grandes”; “latência de consultas complexas” |
| K05 | Construção e manutenção de índice | Tempo de construção, reconstrução, atualização e ajuste de índices (HNSW, GIN, BM25) e o custo de mantê-los atualizados. | Memória ocupada pelo índice (K22); inchaço de tabela (K06); recall do índice (K26). | “tempo de construção do índice”; “escrita intensa e reconstrução do índice HNSW”; “manutenção de índice vetorial grande com atualização quase em tempo real”; “atualizações no lugar em índices vetoriais” |
| K06 | Inchaço MVCC e VACUUM | Degradação por bloat, VACUUM, WAL e dead tuples em tabelas de alta rotatividade (filas, atualizações frequentes). | Padrão de atualização em si (K33); manutenção de índice (K05). | “bloat em filas no Postgres”; “inchaço (bloat) por alta rotatividade de linhas”; “crescimento do armazenamento e do VACUUM”; “inchaço MVCC e acúmulo de WAL numa fila sobre PostgreSQL” |
| K07 | Interferência entre cargas | Disputa de CPU, memória, E/S ou conexões entre a carga especializada e a transacional na mesma instância, e o isolamento que um motor separado dá. | Contenção de bloqueios em leitura concorrente (K03); custo de um sistema extra (K16). | “disputa de memória e CPU entre carga vetorial e transacional”; “interferência da busca na instância principal”; “isolar a fila do banco principal” |

## Escala

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K08 | Volume de dados | Tamanho do conjunto (vetores, documentos, linhas, pontos de série) e o fato de caber ou não numa instância. | Distribuição horizontal (K09); custo de armazenar o volume (K22). | “volume de vetores”; “tamanho do corpus”; “volume de dados temporais”; “escala necessária da maioria das aplicações” |
| K09 | Escala horizontal e limite de nó único | Necessidade de sharding, distribuição e escrita multinó; limite de um único servidor. | Volume em si (K08); elasticidade a picos (K10). | “limite de escala de um único nó”; “escala horizontal para número muito grande de documentos”; “ausência de escala horizontal da busca vetorial”; “servidores únicos grandes comportam a maioria das cargas” |
| K10 | Elasticidade e picos de tráfego | Variação e imprevisibilidade da demanda e capacidade de escalar sob demanda (serverless, cobrança por uso). | Crescimento de volume (K08); preço do serviço (K23). | “tráfego com picos imprevisíveis e elasticidade”; “custo sob picos de tráfego (cobrança por uso contra capacidade fixa)” |

## Consistência transacional e integridade de dados

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K11 | Transações ACID e atomicidade entre dados | Atomicidade e consistência transacional entre dado de negócio e vetor, índice, job ou evento (inclui outbox). | Sincronização entre dois sistemas (K12); durabilidade (K14). | “consistência transacional entre vetor e dado de negócio”; “consistência transacional entre dado e job”; “atomicidade entre fato original e fila”; “necessidade real de transações ACID” |
| K12 | Sincronização e duplicação entre sistemas | Custo e risco de manter dois armazenamentos em sincronia (ETL, CDC, dual write, consistência eventual, desnormalização entre sistemas). | Atomicidade dentro de um banco (K11); defasagem medida em tempo (K13). | “manter dois bancos sincronizados”; “sincronização entre fonte de verdade e índice de busca”; “custo de ETL e roteamento de consultas entre motores”; “custo de manter dois bancos sincronizados por CDC” |
| K13 | Frescor e defasagem dos dados | Atraso entre a escrita e a visibilidade do dado no índice ou na réplica; consulta em tempo real. | Custo da sincronização (K12); atraso de replicação como risco de disponibilidade (K15). | “busca em tempo real logo após o commit”; “defasagem de dados causada pelo ETL para o motor externo”; “atualização em tempo real sem sincronização” |

## Confiabilidade, disponibilidade e segurança

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K14 | Durabilidade e garantias de entrega | Garantia de não perder dados ou mensagens, retenção e replay do log, durabilidade versus velocidade. | Atomicidade entre sistemas (K11); alta disponibilidade (K15). | “confiabilidade e durabilidade herdadas do PostgreSQL”; “durabilidade do evento para consumidores offline”; “velocidade e durabilidade críticas” |
| K15 | Disponibilidade, replicação e recuperação | Alta disponibilidade, failover, réplicas, backup, PITR e pontos únicos de falha. | Durabilidade da mensagem (K14); custo de operar o backup de outro sistema (K16). | “alta disponibilidade sem licença paga”; “failover automático”; “atraso de replicação”; “backup, recuperação e replicação maduros” |
| K37 | Segurança, conformidade e governança | Segurança, auditoria, regulação, residência de dados, superfície de ataque e governança multi-sistema. | Custo de operar backup/HA (K15, K16). | “conformidade regulatória (SOC 2, HIPAA)”; “exigências legais e de auditoria”; “reduzir serviços de terceiros que tocam dados sensíveis”; “superfície de segurança e auditoria de vários bancos” |

## Complexidade operacional

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K16 | Número de sistemas a operar | Esforço, custo e complexidade de operar, monitorar e integrar mais um sistema ou vários bancos (inclui persistência poliglota). | Custo em dinheiro da infraestrutura (K21); ajuste do banco já existente (K18). | “custo operacional de mais um sistema”; “sobrecarga operacional de vários bancos de nicho”; “menos peças e velocidade de mudança”; “um serviço externo a menos” |
| K18 | Esforço de ajuste e operação do banco | Trabalho de tuning, configuração, otimização e operação do próprio PostgreSQL ou da extensão. | Operação de sistemas adicionais (K16); serviço gerenciado (K19). | “esforço da equipe com otimizações do banco”; “custo de ajuste do Postgres para ingestão rápida”; “ajuste de configuração do PostgreSQL para latência estável”; “esforço de operar o próprio PostgreSQL” |
| K19 | Operação gerenciada e facilidade de uso | Serviço gerenciado, zero operação, facilidade de começar e experiência do desenvolvedor. | Preço do serviço (K23); curva de aprendizado (K38). | “facilidade de uso e operação gerenciada”; “esforço operacional zero”; “serviço totalmente gerenciado e ausência de ajuste do banco”; “infraestrutura adicional e disponibilidade em serviços gerenciados” |
| K20 | Observabilidade e depuração | Visibilidade, monitoramento e depuração do sistema, inclusive por consultas SQL. | Backup e HA (K15); número de sistemas (K16). | “observabilidade por consultas SQL”; “ecossistema de observabilidade”; “depuração por consulta SQL”; “visibilidade dos eventos por SQL” |

## Trajetória da adoção

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K17 | Reuso de infraestrutura e dados existentes | Banco ou infraestrutura PostgreSQL já em uso, dados já no relacional, ausência de migração inicial. | Familiaridade da equipe (K38); custo de migração futura (K40). | “banco PostgreSQL já em uso”; “infraestrutura Postgres já existente”; “reuso de infraestrutura crítica já existente”; “reuso do PostgreSQL já em uso” |
| K40 | Evolução, momento e custo de migrar | Começar simples e migrar sob limite medido, migração incremental, tempo de migrar e custo de trocar de motor. | Reuso inicial (K17); medição (K41). | “começar pelo PostgreSQL e migrar só quando a restrição aparecer”; “migração incremental em vez de abandonar o relacional de uma vez”; “momento de parar de otimizar o Postgres e migrar”; “adicionar outro sistema só diante de limite medido” |

## Custo

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K21 | Custo de infraestrutura e hospedagem | Custo mensal ou anual de servidores, nuvem e infraestrutura adicional. | Custo de armazenamento/memória (K22); licença ou preço do serviço (K23); custo de pessoal (K16). | “custo de infraestrutura adicional”; “custo mensal”; “custo anual de infraestrutura”; “custo de servidores dedicados” |
| K22 | Custo de armazenamento e memória | Espaço em disco, compressão, memória do índice e quantização como fator de custo ou viabilidade. | Custo total de hospedagem (K21); volume de dados (K08). | “custo de memória do índice HNSW em grande escala”; “taxa de compressão em disco”; “custo de armazenamento por compressão colunar”; “custo com índice em disco” |
| K23 | Licença e preço do serviço | Custo de licenciamento, preço de serviço gerenciado e modelo de cobrança do produto especializado. | Risco legal e dependência da licença (K36); infraestrutura própria (K21). | “custo de licenciamento”; “custo mensal do serviço gerenciado”; “custo do Elasticsearch”; “custo do Redis como armazém de estado” |
| K24 | Custo de desenvolvimento e integração | Esforço de desenvolver, integrar, testar e entregar com mais de um sistema ou nova linguagem de consulta. | Aprendizado da equipe (K38); migração futura (K40); operação (K16). | “custo de integração de um serviço separado”; “velocidade de desenvolvimento sem reconciliação entre sistemas”; “complexidade de desenvolvimento, teste e liberação com vários bancos” |

## Qualidade do resultado

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K25 | Qualidade e relevância da busca | Relevância (BM25), tolerância a erros de digitação, idiomas, precisão da busca textual. | Recursos faltantes (K27); recall vetorial (K26). | “relevância calculada sobre todo o corpus (BM25)”; “tolerância a erros de digitação”; “qualidade da busca textual do SGBD relacional”; “precisão da busca” |
| K26 | Recall da busca vetorial aproximada | Recall/precisão do índice aproximado, inclusive perda de recall sob filtros e compromisso recall versus latência. | Latência (K01); relevância textual (K25). | “filtros de metadados muito seletivos e perda de recall”; “controle de ajuste do recall”; “recall alvo e tempo de construção” |

## Funcionalidade e recursos do motor

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K27 | Completude de recursos do motor | Recursos específicos que só o motor especializado oferece (facetas, filas mortas, prioridades, grupos de consumidores, conectores, janelas de tempo). | Suficiência do recurso nativo (K30); qualidade da relevância (K25). | “completude de recursos de busca (BM25, tokenizadores, facetas)”; “recursos prontos do broker (dead letter, prioridades, retentativas)”; “grupos de consumidores e balanceamento de carga”; “recursos do Redis e latência submilissegundo” |
| K28 | Busca híbrida e filtragem por metadados | Combinar busca lexical, vetorial e filtros relacionais/metadados na mesma consulta. | Perda de recall sob filtro (K26); junções gerais (K29). | “busca híbrida (palavra-chave e vetor) nativa”; “busca lexical e vetorial no mesmo sistema”; “desempenho da busca com filtros de metadados”; “filtragem de metadados com planejador de consultas” |
| K29 | Expressividade de consulta e junções | SQL, junções, consultas combinadas e relatórios versus linguagem própria ou consulta de grafo. | Filtros em busca vetorial (K28); modelo de dados (K31). | “junções completas do PostgreSQL”; “variedade de consultas suportadas”; “expressividade de consultas de grafo em SQL”; “consultas que combinam vetores e dados relacionais em SQL” |
| K30 | Suficiência do recurso nativo | O recurso nativo do PostgreSQL ou da extensão atende a carga típica sem motor dedicado. | Falta de recurso específico (K27); escala (K08, K09). | “suficiência da busca textual do PostgreSQL”; “busca comum de aplicações cabe no recurso nativo”; “busca textual nativa dispensa motor dedicado”; “suficiência medida do pgvector” |

## Modelo de dados e padrão de acesso

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K31 | Adequação do modelo de dados | Ajuste do modelo (relacional, documento, grafo, chave-valor, série, espacial) aos dados e à integridade referencial. | Evolução do esquema (K32); padrão de acesso (K33). | “dado não relacional”; “objetos planos que são na prática documentos”; “dados naturalmente modelados como grafo”; “simplicidade do modelo relacional” |
| K32 | Esquema e desnormalização | Flexibilidade e evolução do esquema, normalização versus desnormalização, dados sem esquema. | Adequação do modelo (K31); sincronização entre sistemas (K12). | “ausência de mudança de esquema e de desnormalização”; “duplicação e perda de independência de dados na desnormalização”; “facilidade de começar sem esquema nem índices”; “custo de dados normalizados contra desnormalizados” |
| K33 | Perfil de acesso e de escrita | Proporção leitura/escrita, atualizações e exclusões frequentes, append-only, acesso por chave, transacional contra analítico. | Vazão máxima (K02, K03); inchaço decorrente (K06). | “padrão de escrita com atualizações e exclusões frequentes”; “proporção entre leitura e escrita”; “padrão de acesso da carga”; “perfil analítico e somente de leitura da carga favorece motor colunar” |

## Maturidade do ecossistema e fornecedor

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K34 | Maturidade e estabilidade do produto | Maturidade, estabilidade e histórico do motor ou extensão, quebras de compatibilidade, recursos imaturos. | Aprisionamento (K36); comunidade e integrações (K35). | “reescritas e quebras de compatibilidade do motor”; “busca facetada ainda imatura nas extensões BM25”; “maturidade e ampla adoção do relacional”; “estabilidade histórica do SGBD para evitar migrações custosas” |
| K35 | Ecossistema, integrações e comunidade | Ferramentas, conectores, bibliotecas, documentação, comunidade e suporte disponível. | Maturidade do motor (K34); familiaridade da equipe (K38). | “ecossistema de conectores de integração”; “ferramentas e ecossistema do PostgreSQL”; “maturidade do ecossistema, documentação e comunidade”; “ecossistema SQL e integrações existentes” |
| K36 | Dependência de fornecedor e licença | Aprisionamento a fornecedor ou nuvem, abertura e restrições legais de licença. | Preço da licença (K23); maturidade (K34). | “dependência de fornecedor”; “dependência de fornecedor de nuvem e custo”; “restrições da licença do TimescaleDB”; “risco legal e de conformidade da licença do banco” |

## Competência e organização da equipe

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K38 | Familiaridade e curva de aprendizado | Conhecimento prévio da equipe, esforço de aprender e disponibilidade de profissionais. | Tamanho da equipe (K39); ecossistema (K35). | “familiaridade da equipe com a tecnologia”; “curva de aprendizado da equipe”; “domínio da equipe sobre o produto”; “rotatividade da equipe com muitas plataformas” |
| K39 | Porte e organização da equipe | Número de desenvolvedores, usuários e sistemas, autonomia por microsserviço e estrutura organizacional. | Competência técnica (K38); nº de sistemas operados (K16). | “número de usuários e de desenvolvedores”; “autonomia da equipe para escolher o modelo de cada microsserviço”; “número de sistemas em relação ao de desenvolvedores” |

## Validade da evidência e da medição

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K41 | Validade e sensibilidade da medição | Dependência do resultado de hardware, configuração, representatividade dos dados e ausência de limiar universal; necessidade de medir a própria carga. | Os desempenhos medidos em si (K01 a K05). | “hardware do teste”; “representatividade dos dados do benchmark”; “aderência da carga própria às condições dos benchmarks”; “ausência de limiar universal de vetores” |

## Outro

| Código | Critério | O que entra | O que não entra | Exemplos de fatores extraídos |
|---|---|---|---|---|
| K42 | Outro | Fator que não cabe em nenhum código acima (inclui moda tecnológica e fatores vagos). | Tudo que tem código K01 a K41. | “adoção de tecnologia por moda”; “adoção de Kafka por padrão em cargas pequenas”; “ponto de partida e não resposta universal” |

