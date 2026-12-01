# Fundamentação teórica e trabalhos relacionados (rascunho para o artigo)

Etapa 1.4. Rascunho das seções 2 e 3 do artigo, em português, no formato SBC. As citações usam
`\cite{chave}`: as obras de base estão em `docs/revisao/referencias-base.bib` e as fontes da
revisão multivocal, em `docs/revisao/referencias.bib`. Os números vêm de `docs/revisao/sintese.md`
e de `docs/revisao/catalogo.md`, gerados a partir das decisões registradas em `docs/revisao/`.

---

## 2. Fundamentação teórica

### 2.1 Especialização contra propósito geral

A tese de que um único sistema de banco de dados não atende bem a todas as cargas foi formulada por
Stonebraker e Çetintemel \cite{stonebraker2005one}. Eles argumentaram que motores especializados
(colunares para análise, de fluxo para eventos, de texto para busca) superariam os sistemas
relacionais de propósito geral por uma ordem de grandeza em cada domínio. Dois anos depois, o
argumento foi estendido ao processamento transacional \cite{stonebraker2007end}. A prática
correspondente ganhou nome na década seguinte: a persistência poliglota, que escolhe para cada tipo
de dado e de acesso um armazenamento próprio \cite{fowler2011polyglot, sadalage2012nosql}.

Duas respostas a essa fragmentação aparecem na literatura. A primeira é o banco multimodelo, que
reúne vários modelos de dados (documento, grafo, chave-valor, relacional) num só motor
\cite{lu2019multimodel, mihai2020multi}. A segunda é a extensão de um sistema de propósito geral:
em vez de um motor novo, o relacional absorve os tipos, os índices e os operadores de cada carga.
Vinte anos depois da tese original, Stonebraker e Pavlo \cite{stonebraker2024goes} revisitam o tema
e concluem que os sistemas relacionais incorporaram, um a um, os modelos que surgiram para
substituí-los. Na literatura cinzenta, a mesma leitura aparece como um "pêndulo" de volta aos bancos
de propósito geral \cite{ogrady2021pendulum} e como o lema "*just use Postgres*"
\cite{feng2024postgres, doerrfeld2024postgresql}.

### 2.2 O PostgreSQL como plataforma extensível

O PostgreSQL permite acrescentar tipos de dados, funções, operadores e métodos de acesso a índice
sem alterar o núcleo. Os métodos nativos GIN, GiST, BRIN e SP-GiST, somados aos que as extensões
trazem, cobrem estruturas muito diferentes da árvore B: índices invertidos para texto e JSONB,
árvores para dados espaciais, resumos por bloco para séries ordenadas no tempo. É sobre esse
mecanismo que se apoiam as extensões que disputam as cargas tradicionalmente atribuídas a motores
especializados:

- **Vetorial:** o pgvector acrescenta o tipo vetor e índices aproximados IVFFlat e HNSW
  \cite{malkov2020hnsw}; extensões como o pgvectorscale e o VectorChord trazem outros índices e
  quantização.
- **Busca textual:** o tipo `tsvector` com índice GIN e o ranqueamento `ts_rank_cd` são nativos;
  extensões como o pg\_search trazem o BM25 \cite{robertson2009bm25}, que usa estatísticas da
  coleção.
- **Séries temporais:** o TimescaleDB particiona as tabelas por tempo (hipertabelas) e comprime os
  trechos antigos em formato colunar.
- **Documentos e geoespacial:** o tipo JSONB, com índice GIN, e a extensão PostGIS.
- **Fila:** a cláusula `SELECT ... FOR UPDATE SKIP LOCKED` permite que vários consumidores retirem
  linhas de uma tabela sem bloquear uns aos outros, base de bibliotecas como PGMQ, River, Oban,
  GoodJob e Solid Queue.

### 2.3 Integração entre armazenamentos e escrita dupla

O custo da persistência poliglota não está só em operar mais sistemas. Quando o dado de negócio fica
no banco relacional e uma cópia ou um evento vai para outro armazenamento, as duas escritas não
compartilham transação. Se uma falha depois da outra, os sistemas divergem. Kleppmann
\cite{kleppmann2017designing} chama esse problema de escrita dupla e recomenda derivar os demais
armazenamentos de um registro único, por captura de mudanças. Richardson
\cite{richardson2018microservices} descreve o padrão *transactional outbox*: o evento é gravado numa
tabela do próprio banco, na mesma transação do dado, e um processo separado o publica no *broker*.
A consolidação elimina o problema por construção, porque dado, índice e fila ficam sob a mesma
transação; o preço é que todas as cargas passam a disputar os mesmos recursos.

### 2.4 Cargas e métricas

- **Busca híbrida** combina um ramo léxico (ranqueamento por termos, como o BM25
  \cite{robertson2009bm25}) e um ramo vetorial (vizinhos mais próximos aproximados, como o HNSW
  \cite{malkov2020hnsw}), e funde as duas listas, em geral pela fusão por posição recíproca (RRF)
  \cite{cormack2009rrf}. A qualidade se mede por métricas de recuperação, como recall@k e nDCG@k.
- **Fila** se mede pela vazão sustentável (a maior vazão de consumo sem a fila crescer) e pela
  latência fim a fim de cada mensagem.
- **Séries temporais** se medem pela taxa de ingestão, pela amplificação de escrita, pela razão de
  compressão e pelo tempo das consultas de agregação.

## 3. Trabalhos relacionados

Os trabalhos relacionados vêm da revisão multivocal descrita na seção de metodologia
\cite{garousi2019guidelines}. Das 377 fontes analisadas, 84 são formais e 293 cinzentas; os
preprints contam como cinzenta de 1º nível, como manda o protocolo.

### 3.1 Comparações experimentais acadêmicas

Esta seção reúne os artigos revisados por pares e os preprints acadêmicos (arXiv); a revisão conta
os preprints como literatura cinzenta de 1º nível, e a distinção aparece nas contagens da síntese.

**Documentos e geoespacial.** É a carga com mais comparações formais, quase todas do PostgreSQL
contra o MongoDB. Makris et al. \cite{makris2020mongodb} comparam os dois com dados espaço-temporais
de navios; Zawawi et al. \cite{zawawi2026postgresql} e Urnikienė et al.
\cite{urnikiene2026comparative} medem leitura e escrita em comércio eletrônico; outros estudos
tratam de dados LiDAR \cite{bejarmartos2022strategies}, BIM e 3D GIS \cite{ellul2024exploring} e
dados geoquímicos \cite{cheng2021comprehensive}. Os resultados dependem do padrão de acesso e do
desenho do esquema. O MongoDB tende a ganhar na leitura do documento inteiro sem junção e na escrita
em grande volume \cite{zawawi2026postgresql, olszak2025impact}; o PostgreSQL, em consultas com
junções e agregações \cite{urnikiene2026comparative}, em consultas espaço-temporais
\cite{makris2020mongodb} e na escrita transacional sob concorrência alta \cite{zawawi2026postgresql}.
Os próprios estudos ressalvam que embutir ou normalizar os dados muda o resultado.

**Séries temporais.** Os *benchmarks* formais incluem o TimescaleDB ao lado de motores dedicados:
IoTDB-Benchmark \cite{liu2019benchmark}, SciTS \cite{mostafa2022scits}, a avaliação em computação de
borda de Grzesik e Mrozek \cite{grzesik2020comparative}, o estudo com dados financeiros de alta
frequência \cite{barez2023benchmarking} e as seis dimensões de avaliação de Mostafa et al.
\cite{mostafa2026six}. Na maioria, o motor especializado ganha em ingestão sustentada, em espaço
e em agregações sobre muitas séries; o TimescaleDB, em consultas pontuais e por faixa de tempo sobre
poucas séries, e oferece o SQL completo \cite{liu2019benchmark, mostafa2022scits, shah2022performance}.
Num dispositivo de borda, a inserção e as agregações favoreceram o TimescaleDB
\cite{grzesik2020comparative}.

**Vetorial.** É a carga com os trabalhos mais recentes. Comparações de bancos vetoriais que incluem
o pgvector \cite{patel2026benchmarking, ramasubbareddy2026unified, rashmiks2026comprehensive} e a
avaliação da busca aproximada com filtros \cite{amanbayev2026filtered} mostram o pgvector competitivo
em latência em conjuntos de dezenas de milhares a poucos milhões de vetores. Ele fica atrás em vazão
de consultas, em memória (16 GB de RAM sustentam de 1 a 2 milhões de vetores com HNSW
\cite{patel2026benchmarking}), no tempo de construção do índice e na estabilidade do *recall* com
filtros seletivos. Zhang et al. \cite{zhang2024icde24} e Liu et al.
\cite{liu2026fast, liu2026building} propõem desacoplar a busca vetorial do executor do PostgreSQL
para fechar essa diferença, o que confirma onde ela está.

**Persistência poliglota e multimodelo.** Os trabalhos se dividem entre propostas de arquitetura e
de método \cite{silva2026methodology, kazanavicius2022approach}, estudos de caso
\cite{suman2025hybrid, lhoucine2026experimental} e revisões \cite{lajam2022revisiting, mihai2020multi}.
Glake et al. \cite{glake2022towards} sistematizam os problemas de pesquisa abertos dos repositórios
poliglotas. Nenhum deles compara, sob carga medida, a consolidação num banco extensível com a
especialização.

**Fila.** Nenhuma fonte formal incluída avalia o PostgreSQL como fila. Toda a evidência sobre essa
carga é cinzenta: relatos de produção \cite{rudderstack2021rudderstack, rudderstack2026scaling,
dagster2022skip}, *benchmarks* de bibliotecas \cite{chanks2019turning, leach2023river,
astudillo2026bullmq} e o debate sobre os limites de vazão \cite{jamison20251, morling2025you}.

### 3.2 Literatura cinzenta

A literatura cinzenta é mais numerosa e mais recente: 225 das 293 fontes cinzentas são de 2024 a
2026. Também é concentrada: 78 delas (27%) são páginas de um mesmo fornecedor, o Tiger Data,
sobretudo sobre séries temporais. Ela traz o que a formal quase não mede: custo de operação, número de sistemas, organização da
equipe e momento de migrar. Também traz *benchmarks* em escala de produção, sobretudo de
fornecedores: o pgvector com pgvectorscale contra o Pinecone e o Qdrant em 50 milhões de vetores
\cite{sewrathan2024make, data2025pgvector}, o TimescaleDB contra o InfluxDB \cite{timescale2023timescaledb}
e o PostgreSQL contra o Elasticsearch na busca \cite{victor2022postgres, ying2024full}. Há também
relatos de migração em empresas, como a busca da Instacart, levada do Elasticsearch para o
PostgreSQL \cite{mittal2025instacart}.

O interesse declarado pesa na direção. Nos critérios extraídos de fontes ligadas ao lado PostgreSQL,
60% favorecem consolidar; nos de fontes ligadas aos motores especializados, 52% favorecem
especializar. Por isso a revisão registra o vínculo de cada fonte e pondera o apoio pela nota de
qualidade.

### 3.3 Critérios de decisão na literatura

A síntese dos 2.730 trechos extraídos resultou em 41 critérios em 13 categorias. A codificação foi
conferida por uma segunda codificação independente de 10% dos trechos, com kappa de Cohen de 0,84
\cite{cohen1960kappa, landis1977kappa}. Os critérios se dividem em dois blocos de direção quase oposta:

- **Os de arquitetura e operação favorecem consolidar:** número de sistemas a operar (174 de 185
  fontes), sincronização entre armazenamentos (67 de 72), transações que cobrem dado, índice e fila
  (98 de 108) e SQL com junções sobre todos os dados (95 de 100). Quase nenhuma fonte argumenta em
  sentido contrário; o desacordo é sobre o peso desses critérios, não sobre a direção.
- **Os de desempenho no limite favorecem especializar:** latência (94 contra 54 fontes), escrita
  sustentada (61 contra 44), escala horizontal (74 contra 19), análise sobre muitas linhas (44
  contra 18) e recursos que só o motor especializado oferece (50 contra 15).

Entre os dois blocos estão os critérios condicionados, que concentram os limiares. Os mais
repetidos são de 1 a 10 milhões de vetores para a busca vetorial (estendidos a 50 milhões ou mais
pelas fontes do lado PostgreSQL), de 5 mil a 20 mil mensagens por segundo para a fila, cerca de 10
mil linhas por segundo e alta cardinalidade para as séries temporais, e dezenas de milhões de
documentos para a busca textual. Os limiares variam por uma ordem de grandeza entre fontes, e a
recomendação mais frequente é medir a própria carga.

Comparadas por critério, a literatura formal e a cinzenta concordam em 21 critérios e divergem em 8.
A maior divergência é sobre o volume de dados: a formal mede o PostgreSQL perdendo com o volume, e
a cinzenta recente, com extensões e *hardware* atual, desloca o limiar para cima. Essa direção
depende de quem escreve: sem as páginas do Tiger Data, a maioria das fontes passa a favorecer o
motor especializado também nesse critério (48 contra 42). Os critérios de
operação e de custo quase não têm fontes formais.

Essas lacunas orientam o experimento deste trabalho. A literatura não mede, sob a mesma bancada, a
consolidação contra a especialização com garantias transacionais equivalentes. Não avalia a fila do
PostgreSQL de forma controlada. E não mede a interferência entre cargas nem o custo de operação por
indicadores objetivos. São as questões QS2, QS4 e QS5.
