# Síntese da revisão multivocal (Etapa 1.3)

Aplicação da seção 7 do protocolo (`docs/protocolo-mlr.md`). Os números vêm dos arquivos gerados
por programa a partir das decisões registradas: `extracao.csv` (uma linha por fonte),
`criterios.csv` (uma linha por trecho), `catalogo.csv` e `catalogo.md` (o catálogo completo),
`catalogo-cargas.csv`, `condicoes.csv` e `funil.csv`. Programas: `scripts/consolidar.py`,
`scripts/catalogo.py` e `scripts/funil.py`.

## 1. Conjunto analisado

| | Formal | Cinzenta | Total |
|---|---|---|---|
| Fontes na síntese | 84 | 293 (nível 1: 19; nível 2: 39; nível 3: 235) | 377 |
| Pela busca oficial | 59 | 176 | 235 |
| Por snowballing e por links | 25 | 117 | 142 |
| Trechos extraídos | 566 | 2.164 | 2.730 |
| Nota de qualidade (mediana) | 3,5 de 5 | 11,5 de 19 (limiar 9,5) | |

- **Ano:** a maior parte é recente. São 149 fontes de 2026, 68 de 2025 e 48 de 2024 (265 de
  377); entre as cinzentas, 225 de 293. A discussão "*just use Postgres*" é sobretudo dos últimos
  dois anos.
- **Evidência:** opinião em 139 fontes, experimento em 74, medição em 70, relato de experiência em
  53 e estudo de caso em 41.
- **Interesse declarado:** 192 fontes sem vínculo com fornecedor, 113 ligadas ao lado PostgreSQL,
  26 ao lado especializado e 46 a outro fornecedor.
- **Composição:** 78 das 293 fontes cinzentas (27%) são páginas do Tiger Data (antes Timescale),
  65 delas sobre séries temporais, quase todas trazidas pela iteração de links. A seção 6 mostra o
  que muda sem elas.
- **Cargas:** geral (114 fontes), vetorial (107), séries temporais (98), fila (64), documentos (62),
  busca textual (59), analítico (58), cache (41) e geoespacial (23). Uma fonte pode tratar de mais de
  uma carga. A literatura formal se concentra em geral (37), documentos (35), geoespacial e analítico
  (15 cada), séries temporais (14) e vetorial (13); nenhuma fonte formal trata de fila.

**Funil** (`funil.csv`, figura `funil.pdf`):

| Etapa | Formal: busca + acrescentadas | Cinzenta: busca + acrescentadas |
|---|---|---|
| Resultados | 6.230 + 3.234 | 1.849 + 2.280 |
| Fontes únicas | 3.724 + 1.732 | 1.405 + 2.277 |
| Depois do título | 615 + 419 | 621 + 345 |
| Depois do resumo (formal) | 384 + 221 | — |
| Sem texto acessível | 304 + 163 | 264 + 56 |
| Lidas por inteiro | 78 + 56 | 313 + 226 |
| Abaixo do limiar de qualidade | 1 + 2 (preprints) | 76 + 21 |
| Conjunto final | 59 + 25 | 176 + 117 |

O conjunto final conta as fontes pela natureza: três artigos revisados por pares achados pela busca
web contam como formais, e 18 preprints (arXiv, Research Square, Zenodo) achados pelos índices
formais contam como cinzenta de 1º nível, como manda o protocolo (seção 5); três deles ficaram
abaixo do limiar de qualidade.

## 2. Codificação

**Livro de códigos** (`sintese/codigos.json` e `sintese/codigos.md`). Partiu das oito categorias
iniciais do protocolo, que vêm das variáveis do experimento e da QS5. Na codificação aberta, os
fatores que tratam do mesmo critério de decisão foram agrupados, qualquer que fosse a direção; na
axial, os critérios foram organizados em categorias. Resultado: 41 critérios e um código residual,
em 13 categorias.

- As oito categorias iniciais ficaram, todas com sustentação nos dados. Desempenho foi desdobrado
  em sete critérios, porque "desempenho" sozinho não tem direção interpretável: latência, vazão de
  escrita e de leitura, analítico, manutenção de índice, inchaço do MVCC e interferência entre
  cargas aparecem com direções e condições diferentes.
- Surgiram dos dados cinco categorias: funcionalidade e recursos do motor; modelo de dados e padrão
  de acesso; confiabilidade, disponibilidade e segurança; trajetória da adoção (reuso do que já
  existe e momento de migrar); e validade da evidência, um meta-critério que alimenta a QS6.4.

**Atribuição.** Cada um dos 2.730 trechos recebeu um código principal (e um secundário, quando
tratava claramente de dois critérios), decidido pelo trecho e pelo fator juntos. A direção
registrada na extração foi conferida contra o trecho e corrigida em três casos. O código residual
ficou com 42 trechos (1,5%).

**Concordância.** Duas segundas codificações independentes, sem acesso à primeira, de amostras
aleatórias de 10% (165 trechos da busca oficial e 110 dos acrescentados) concordaram com a primeira
em 84,4% dos critérios (kappa de Cohen de 0,836) e em 89,5% das categorias (kappa de 0,881). Pela
escala de Landis e Koch (1977), é concordância quase perfeita.

## 3. Critérios que pesam na escolha (QS6.1)

O catálogo completo, com as contagens por tipo, nível, evidência, interesse e carga, está em
`catalogo.md`. Os critérios citados por mais fontes:

| Critério | Fontes (formal/cinzenta) | Consolidar / especializar / depende |
|---|---|---|
| K16 Número de sistemas a operar | 185 (26/159) | 174 / 3 / 11 |
| K01 Latência de consulta | 144 (53/91) | 54 / 94 / 15 |
| K08 Volume de dados | 116 (16/100) | 62 / 58 / 34 |
| K11 Transações ACID e atomicidade entre dados | 108 (33/75) | 98 / 8 / 12 |
| K02 Vazão de escrita e ingestão | 107 (22/85) | 44 / 61 / 23 |
| K29 Expressividade de consulta e junções | 100 (20/80) | 95 / 16 / 6 |
| K09 Escala horizontal e limite de nó único | 94 (32/62) | 19 / 74 / 13 |
| K31 Adequação do modelo de dados | 84 (29/55) | 28 / 52 / 16 |
| K12 Sincronização e duplicação entre sistemas | 72 (8/64) | 67 / 1 / 8 |
| K22 Custo de armazenamento e memória | 68 (14/54) | 23 / 34 / 13 |
| K27 Completude de recursos do motor | 65 (12/53) | 15 / 50 / 8 |
| K38 Familiaridade e curva de aprendizado | 65 (9/56) | 52 / 9 / 9 |
| K04 Desempenho analítico e de agregação | 62 (17/45) | 18 / 44 / 5 |

Uma fonte que afirma o critério nas duas direções conta nas duas; por isso as três colunas podem
somar mais que o total de fontes.

Os critérios se dividem em dois blocos, com direções quase opostas:

- **Os que favorecem consolidar** são de arquitetura e de operação: o número de sistemas a operar
  (K16, 174 de 185 fontes), a sincronização entre sistemas (K12, 67 de 72), as transações que cobrem
  o dado e o índice, a fila ou o evento (K11, 98 de 108), as junções e o SQL sobre todos os dados
  (K29, 95 de 100), a suficiência do recurso nativo para a carga típica (K30, 43 de 51), a
  familiaridade da equipe (K38, 52 de 65), o reuso do que já existe (K17), o custo de
  desenvolvimento (K24) e o custo de infraestrutura (K21, 31 contra 10). Quase ninguém argumenta em
  sentido contrário nesses critérios: o desacordo está no peso que têm, não na direção.
- **Os que favorecem especializar** são de desempenho e de recursos no limite: latência (K01, 94
  contra 54), escala horizontal (K09, 74 contra 19), escrita sustentada (K02, 61 contra 44), análise
  sobre muitas linhas (K04, 44 contra 18), recursos que só o motor especializado tem (K27, 50 contra
  15), modelo de dados (K31, 52 contra 28), armazenamento (K22, 34 contra 23), interferência entre
  cargas (K07, 23 contra 1), construção de índice (K05, 21 contra 7) e inchaço do MVCC em filas
  (K06, 19 contra 2).
- **Os que dependem** de uma condição são o volume de dados (K08, 62/58/34), o perfil de acesso
  (K33, 18/23/26) e o momento da decisão (K40, 30/13/22). É neles que se concentram os limiares da
  QS6.3.

## 4. Cargas e direção (QS6.2)

Contagens de fontes em `catalogo-cargas.csv`. O padrão geral se repete em todas as cargas: o número
de sistemas e a sincronização favorecem consolidar; latência e escrita, especializar. O que muda é o
critério dominante de cada carga:

- **Vetorial (107 fontes).** A carga mais discutida depois da geral. Latência pende para
  especializar (19 consolidar, 32 especializar), volume divide (27 e 24, com 12 em "depende") e a
  busca híbrida com filtros também (16 e 19). Memória e construção do índice HNSW pesam para
  especializar (K22: 16 contra 7; K05: 19 contra 2); transações e sincronização, para consolidar
  (K11: 31 contra 0; K12: 30 contra 0). As fontes que medem o pgvector com a extensão pgvectorscale
  em 50 milhões de vetores chegam a resultados favoráveis ao PostgreSQL; quase todas são do mesmo
  fornecedor, ou o citam.
- **Busca textual (59).** Recursos do motor (facetas, tolerância a erros de digitação, analisadores
  por idioma) e relevância pesam para especializar (K27: 17 contra 0; K25: 10 contra 4); a
  suficiência do recurso nativo (K30, 17 contra 0) e a sincronização (K12, 23 contra 0), para
  consolidar. Extensões com BM25 (pg\_search, pg\_textsearch, VectorChord-BM25) aparecem como o que
  muda a escolha a favor do PostgreSQL.
- **Fila (64).** Escrita divide (18 consolidar, 22 especializar), com limiar declarado. A
  atomicidade entre o dado e o job (K11, 21 contra 0) e o número de sistemas (43 contra 1) pesam
  para consolidar; recursos de *broker* (grupos de consumidores, *replay*, roteamento, filas
  mortas; K27, 21 contra 3), latência (13 contra 5) e o inchaço do MVCC (K06, 12 contra 2), para
  especializar.
- **Séries temporais (98).** Escrita (24 especializar, 17 consolidar), análise (21 contra 11) e
  armazenamento (11 contra 9) pesam para o motor especializado; o SQL e as junções com os dados
  relacionais (K29, 45 contra 10) e o número de sistemas (31 contra 0), para o TimescaleDB. Dois
  terços das fontes desta carga são do Tiger Data (seção 6).
- **Documentos (62).** O modelo de dados (K31, 20 especializar, 9 consolidar), a escala horizontal
  (K09, 22 contra 4) e a flexibilidade do esquema (K32, 16 contra 3) pesam para o MongoDB; as
  transações (K11, 23 contra 4), para o PostgreSQL com JSONB. É a carga em que a literatura formal
  mais aparece, em geral com *benchmarks* de leitura e escrita.
- **Analítico (58).** O desempenho de agregação (K04, 26 contra 9) e o modelo colunar pesam para
  especializar (ClickHouse, DuckDB); a sincronização (K12, 17 contra 1), para consolidar.
- **Cache (41).** Latência pesa para o Redis (15 contra 2); número de sistemas e sincronização,
  para o PostgreSQL com tabelas UNLOGGED.
- **Geral (114).** Fontes que discutem banco único contra persistência poliglota, sem uma carga
  específica. Modelo de dados (39 especializar, 13 consolidar), escala horizontal (36 contra 10) e
  latência (29 contra 7) sustentam a persistência poliglota; número de sistemas (48 contra 0),
  transações (38 contra 5) e sincronização (27 contra 0), o banco único.

## 5. Condições e limiares (QS6.3)

Das 1.788 condições declaradas (`condicoes.csv`), 402 trazem um número. Os limiares que mais se
repetem, com o critério e a direção:

- **Vetorial, volume (K08).** Consolidar abaixo de 1 a 10 milhões de vetores é o limiar mais citado
  ("abaixo de 5 a 10 milhões", "abaixo de 10 milhões", "menos de 5 milhões e centenas de consultas
  por segundo"). Fontes do lado PostgreSQL, com pgvectorscale, levam o limiar a 50 milhões, 100
  milhões ou 500 milhões de vetores. Acima de 1 bilhão de vetores com p99 abaixo de 10 ms, as fontes
  concordam em especializar. A memória é a razão mais citada (cerca de 3 GB por milhão de vetores de
  alta dimensão; 16 GB de RAM sustentam de 1 a 2 milhões de vetores com HNSW).
- **Vetorial, latência (K01).** Especializar quando o p99 exigido fica abaixo de 20 a 50 ms sob alta
  concorrência.
- **Fila, escrita (K02).** Consolidar abaixo de cerca de 5 mil mensagens por segundo num nó de 4
  vCPU, ou de 10 mil *jobs* triviais por segundo numa máquina comum; especializar acima de cerca de
  5 mil eventos por segundo sustentados, segundo um preprint de estudo de caso, ou de 20 mil
  mensagens por segundo, segundo relatos. Há relatos de 100 mil eventos por segundo no PostgreSQL depois de tratar
  inchaço, índices e retentativas, e de 240 mil mensagens por segundo em 96 vCPU num *benchmark*.
  Latência de entrega abaixo de um segundo e *replay* de eventos também levam ao *broker*.
- **Séries temporais.** Abaixo de cerca de 2 mil linhas por segundo, a inserção não decide; acima
  de 10 mil linhas por segundo e em alta cardinalidade (até 1 milhão de séries), as fontes pendem
  para o motor especializado. Compressão de 20 a 40 vezes contra 10 a 15 aparece como critério de
  armazenamento.
- **Busca textual.** Consolidar até dezenas de milhões de documentos com consultas por segundo
  moderadas; especializar em centenas de milhões de documentos com p99 abaixo de 10 ms.
- **Documentos.** Os *benchmarks* formais situam a troca entre 100 e 400 clientes concorrentes e
  entre 1 e 10 mil consultas por segundo; acima de 4 *shards*, o MongoDB.
- **Equipe.** Equipes de 2 a 5 engenheiros sem experiência em sistemas distribuídos aparecem como
  condição para consolidar; equipe que já opera Kafka, para especializar.
- **Geral.** "99% dos casos cabem numa máquina" e "dados de 10 a 100 GB num único nó" sustentam
  consolidar; 30 a 50 mil requisições por segundo, com a escrita saturando uma instância, sustentam
  especializar.

Duas observações sobre os limiares:

1. Eles variam por uma ordem de grandeza entre fontes para a mesma carga, conforme o hardware, a
   extensão e o requisito de latência. O meta-critério K41 (validade da medição, 17 fontes, 16 em
   "depende") registra exatamente isso: o resultado depende do hardware, da configuração e da
   representatividade dos dados, e a recomendação mais repetida é medir a própria carga.
2. O momento da decisão (K40, 61 fontes) aparece como condição temporal: começar consolidado e
   migrar quando um limite medido for atingido, com o custo de migrar como contrapeso.

## 6. Evidência, acordo entre formal e cinzenta e sensibilidade (QS6.4)

**Tipo de evidência.** Nos trechos das fontes com experimento, as direções se equilibram (41%
consolidar, 42% especializar). Nas de opinião, relato de experiência, medição e estudo de caso,
consolidar fica entre 51% e 55%. Os critérios de operação (K16, K12, K11) se apoiam sobretudo em
opinião e relato de experiência; os de desempenho (K01, K02, K04), em medição e experimento.

**Formal contra cinzenta.** A literatura formal se divide por igual (40% consolidar, 40%
especializar, 20% depende); a cinzenta pende para consolidar (53% contra 33%). Por critério, com ao
menos três fontes de cada lado, há acordo em 21 critérios, divergência em 8 e empate num dos lados
em 1:

| Critério | Formal (C/E/D) | Cinzenta (C/E/D) | Leitura |
|---|---|---|---|
| K08 Volume de dados | 3/9/6 | 59/49/28 | A formal mede o PostgreSQL perdendo com o volume; a cinzenta recente, com extensões e *hardware* atual, desloca o limiar para cima |
| K03 Vazão de leitura | 4/14/2 | 20/14/12 | Os *benchmarks* formais (sobretudo MongoDB e bancos temporais) favorecem o especializado; os relatos cinzentos, o PostgreSQL bem ajustado |
| K32 Esquema | 1/16/2 | 9/8/0 | A formal favorece o esquema flexível do MongoDB; a cinzenta lembra que o JSONB dá a mesma flexibilidade |
| K28 Busca híbrida e filtros | 2/1/1 | 16/18/5 | A formal vê vantagem em combinar filtro relacional e vetor no PostgreSQL; a cinzenta se divide sobre a perda de *recall* com filtros |
| K33 Perfil de acesso | 2/4/10 | 16/19/16 | A formal condiciona ao perfil (depende); a cinzenta toma partido |
| K26 *Recall* vetorial | 0/3/2 | 8/3/7 | A formal mede a perda de *recall* do índice aproximado; a cinzenta a considera aceitável |
| K18 Ajuste do banco | 0/0/3 | 3/11/2 | A formal trata o ajuste como condição; a cinzenta, como custo do PostgreSQL |
| K27 Recursos do motor | 7/4/3 | 8/46/5 | A formal valoriza recursos do PostgreSQL (tipos, extensões); a cinzenta, os do motor especializado |
| K38 Familiaridade da equipe | 4/2/5 | 48/7/4 | A formal condiciona (depende); quase só a cinzenta usa a familiaridade com o PostgreSQL como argumento |

Doze critérios têm menos de três fontes formais e não entram na comparação. São quase todos de
operação, custo e organização: disponibilidade (K15), operação gerenciada (K19), preço e licença
(K23, K36), porte da equipe (K39), interferência entre cargas (K07), inchaço do MVCC (K06),
durabilidade (K14), *recall* vetorial (K26), relevância da busca (K25), observabilidade (K20) e
elasticidade (K10). A
literatura acadêmica quase não mede custo de operação nem organização da equipe; o número de
sistemas (K16) é a exceção, com 26 fontes formais que concordam com a cinzenta. É essa a lacuna
que a QS5 do experimento cobre.

**Interesse declarado.** Nos trechos de fontes ligadas ao lado PostgreSQL, 60% favorecem
consolidar; nas ligadas ao lado especializado, 52% favorecem especializar; nas sem vínculo, 46%
consolidar e 37% especializar. Por fonte, 91 das 113 ligadas ao lado PostgreSQL pendem para
consolidar, e 15 das 26 ligadas ao lado especializado, para especializar. O vínculo pesa na
direção, como o protocolo previa (seção 5), e por isso o catálogo traz o interesse ao lado de cada
critério.

**Sensibilidade à composição.** Sem as 78 páginas do Tiger Data, as direções dos critérios se
mantêm, exceto uma:

- **Volume de dados (K08)** passa de 62 consolidar contra 58 especializar para 42 contra 48. Em
  séries temporais, de 21 contra 14 para 2 contra 5. O resultado que favorece consolidar com
  volumes grandes vem em boa parte de um fornecedor.
- **Expressividade e junções (K29)** cai de 95 para 55 fontes a favor de consolidar, mas continua
  quase unânime (6 contra).
- **Número de sistemas (K16), transações (K11), latência (K01), escala horizontal (K09) e modelo de
  dados (K31)** mudam pouco; as direções se mantêm.
- A cinzenta sem essas páginas fica com 50% dos trechos a favor de consolidar e 36% a favor de
  especializar, contra 53% e 33% com elas.

## 7. Triangulação com o experimento

Comparação dos critérios do catálogo com os resultados do experimento (`docs/leitura-dos-resultados.md`).
Corroborar quer dizer que a medição vai na direção que a maioria das fontes aponta; contradizer,
que vai na direção contrária.

| Critério da literatura | Direção da maioria | Experimento | Resultado |
|---|---|---|---|
| K01 Latência (busca textual) | especializar | Eixo A: consolidada 100 a 450 vezes mais lenta desde 1 cliente | corrobora |
| K25 Relevância da busca | especializar | Eixo A: ramo léxico com nDCG@10 de 0,027 contra 0,292 (`ts_rank_cd` contra BM25) | corrobora; o experimento mostra o mecanismo (sem IDF) |
| K26 *Recall* vetorial | consolidar ou depende | Eixo A: ramo vetorial igual (nDCG@10 de 0,498 contra 0,498) | corrobora |
| K02 Escrita (fila) | especializar acima de um limiar | Eixo B: consolidada sustenta 5,7 mil/s sem crescer a fila; a *outbox*, 14,9 mil/s | corrobora; limiar dentro da faixa de 5 a 20 mil/s citada |
| K01 Latência (fila) | especializar | Eixo B: p50 de 8 a 20 vezes e p99 perto de 100 ms, fixado pelo intervalo de espera | corrobora, condicionado à configuração de espera |
| K06 Inchaço do MVCC em filas | especializar | Eixo B, 12 h a 2.800/s: a tabela não incha, a vazão não cai, o p99 melhora | contradiz, nessa taxa e duração |
| K11 Atomicidade dado-job | consolidar | Eixo B: a consolidada e a *outbox* têm a mesma garantia; a ingênua não | não testado diretamente (fixado no desenho) |
| K02 Escrita (séries temporais) | especializar | Eixo C: TimescaleDB ingere de 1,9 a 2,3 vezes mais, com 6 vezes menos CPU | contradiz |
| K04 Análise (séries temporais) | especializar | Eixo C: TimescaleDB mais rápido em 12 de 15 consultas; degrada em 12 h sem compressão | contradiz com compressão; corrobora sem ela |
| K22 Armazenamento | especializar | Eixo C: comprimido, 1,7 vez o InfluxDB; de 2,5 a 3,5 vezes mais escrita no SSD | corrobora |
| K07 Interferência entre cargas | especializar | Mista: interferência pequena nas duas; a consolidada degrada menos no p99 a 1 milhão/s | contradiz em termos relativos |
| K16 Número de sistemas | consolidar | QS5: 1 ou 2 serviços contra 3 ou 4; 5 dependências contra 35 | corrobora |
| K18 Esforço de configuração | especializar | QS5: o lado PostgreSQL tem mais linhas de configuração em todos os eixos | corrobora |
| K21 Custo de infraestrutura | consolidar | QS5: custo em nuvem igual ou maior na consolidada | contradiz |
| K08, K09 Volume e escala horizontal | depende; especializar | volume fixo por eixo, sem escala horizontal | não testado |
| K27 Recursos do motor | especializar | só as funções nativas no Eixo A; extensões com BM25 não medidas | não testado |

Três leituras para a discussão do artigo:

1. O experimento corrobora a literatura onde ela é mais concreta: latência e relevância da busca
   textual nativa, limiar de vazão da fila e armazenamento das séries temporais.
2. Contradiz três argumentos repetidos sobretudo na cinzenta contra a consolidação: inchaço do MVCC
   em filas, interferência entre cargas e escrita em séries temporais (com a extensão). Também
   contradiz um argumento a favor dela, o custo de infraestrutura menor.
3. Não testa o que a literatura mais condiciona: volume e escala horizontal, que é onde estão os
   limiares (QS6.3) e onde a direção depende de quem escreve (seção 6), e as extensões que mudam a
   escolha na busca textual.
