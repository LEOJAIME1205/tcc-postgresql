# Guia da triagem por título e resumo

Aplicação dos critérios da seção 4 de `docs/protocolo-mlr.md`, com os esclarecimentos do piloto
(`docs/revisao/diario.md`). Vale para a literatura formal e para a cinzenta.

**Questão.** Que critérios de decisão a literatura acadêmica e cinzenta aponta para escolher entre
consolidar uma carga no PostgreSQL (com ou sem extensões: pgvector, TimescaleDB, PostGIS, JSONB,
pg_search, pgmq etc.) e usar um motor especializado (Elasticsearch, OpenSearch, Qdrant, Pinecone,
Milvus, RabbitMQ, Kafka, Redis, InfluxDB, ClickHouse, MongoDB etc.). Também entram fontes que
discutem banco único ou multimodelo contra persistência poliglota em geral.

## Fases

1. **Título.** Cada registro é lido pelo título (e, na cinzenta, pelo endereço, pelo canal e pelo
   trecho). Sai quem o título já mostra fora dos critérios. Na literatura formal, os demais seguem
   para a fase 2; na cinzenta, que não tem resumo, seguem para a leitura completa.
2. **Resumo** (só literatura formal). Os registros que passaram pela fase 1 são lidos pelo título e
   pelo resumo. Sem resumo disponível, decide-se pelo título.

Na dúvida, em qualquer fase, a fonte segue adiante: a leitura completa resolve.

## Critérios

**Inclusão (todos precisam valer, até onde o que foi lido deixa ver):**
- **I1:** discute ou compara atender uma carga no PostgreSQL (com ou sem extensões) e atendê-la
  com um motor especializado; ou discute banco único/multimodelo contra persistência poliglota.
- **I2:** traz ou promete ao menos um critério, fator, condição ou evidência que pese nessa
  escolha (medição, relato de experiência ou argumento).
- **I3:** texto em inglês ou português (nos vídeos, a transcrição se confere na leitura completa).
- **I4:** publicado em 2010 ou depois (sem ano visível, não se exclui por isso nesta etapa).

**Exclusão (basta uma):**
- **E1:** anúncio de produto, notas de versão, tutorial, guia de instalação ou documentação de uso
  sem discussão de prós e contras; listas de links; páginas de comparação geradas automaticamente
  que só listam características (DB-Engines, StackShare, G2, Capterra e semelhantes).
- **E2:** compara só motores especializados entre si (InfluxDB contra QuestDB, Kafka contra
  RabbitMQ, Pinecone contra Qdrant) ou só configurações e extensões do próprio PostgreSQL
  (pgvector contra pgvectorscale, GIN contra BM25 no PostgreSQL, TimescaleDB contra particionamento
  nativo), sem a escolha entre consolidar e especializar.
- **E3:** duplicata ou outra versão de uma fonte presente no mesmo conjunto (sai a menos completa).
- **E4/E5:** sem data ou sem autoria identificável; nesta etapa, só quando for evidente.
- **3.3:** discussão de fórum ou espelho de fórum (Hacker News e clones, Reddit e espelhos, fóruns
  de produto, listas de e-mail), fora de escopo pela seção 3.3 do protocolo.

## Esclarecimentos do piloto

1. Extensões contam como o lado PostgreSQL: TimescaleDB contra InfluxDB, pgvector contra Qdrant e
   PostGIS contra MongoDB geoespacial atendem o I1.
2. Usar o PostgreSQL e um motor especializado juntos numa arquitetura ("sistema IoT com PostgreSQL
   e Kafka", "pipeline com Debezium, Postgres e Kafka"), sem discutir a escolha entre eles, não
   atende o I1.
3. PostgreSQL contra outro banco relacional de uso geral (MySQL, SQL Server, Oracle, SQLite,
   MariaDB) não atende o I1, salvo se a comparação incluir também um motor especializado.
4. Benchmarks de bancos temporais ou vetoriais que incluem o PostgreSQL, o TimescaleDB ou o
   pgvector entre os sistemas comparados atendem o I1.
5. Aplicações de GIS, sistemas web, ferramentas e plataformas que só usam PostgreSQL ou PostGIS
   como armazenamento não atendem o I1.
6. Textos que defendem ou criticam usar o PostgreSQL para tudo, ou que comparam extensões do
   PostgreSQL com o produto especializado equivalente, atendem o I1.
7. Fila: PostgreSQL (SKIP LOCKED, pgmq, Solid Queue, GoodJob, River, Oban) contra RabbitMQ, Kafka,
   SQS ou Redis (Sidekiq, BullMQ) atende o I1. O padrão outbox atende quando pesa a escolha entre
   escrever na tabela e publicar no broker; o tutorial de como implementá-lo sai pelo E1.
8. Cache: PostgreSQL (tabelas UNLOGGED etc.) contra Redis atende o I1.
9. Vídeos: palestras e podcasts sobre o tema seguem adiante; vídeos curtos de apresentação de
   produto ("X in 100 seconds", "what is X") saem pelo E1.

## Registro

Uma linha por fonte: código, decisão (`incluir`, `excluir` ou, na fase 1 da formal, `resumo`),
critério (`I1-I4` quando segue; o código que exclui quando sai) e justificativa curta.
