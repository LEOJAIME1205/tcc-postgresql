# Protocolo de Revisão Multivocal da Literatura

Elaborado conforme as diretrizes de Garousi, Felderer e Mäntylä (2019) para
inclusão de literatura cinzenta em revisões de engenharia de software. A
estrutura segue o processo típico de uma MLR proposto por eles (Diretriz 1):
planejamento, busca, seleção, avaliação de qualidade, extração, síntese e
relato. As referências a tabelas e diretrizes remetem à versão aceita no
*Information and Software Technology* (arXiv 1707.02553, v4).

**Estado:** proposta de 23/11/2026, revisada pelo Léo no mesmo dia e aprovada
pelo orientador (Etapa 1.1). As decisões tomadas estão na seção 10.

## 1. Questão de revisão

**QS6:** que critérios de decisão emergem da literatura acadêmica e cinzenta para
escolher entre consolidação arquitetural em PostgreSQL e especialização por
motores dedicados?

Subquestões, para orientar a extração (Diretrizes 4 e 5):

- **QS6.1:** que critérios ou fatores as fontes apontam para essa escolha?
- **QS6.2:** para quais cargas cada critério é apontado, e em que direção:
  favorece a consolidação, favorece a especialização ou depende de uma
  condição?
- **QS6.3:** que condições ou limiares as fontes declaram para mudar de uma
  escolha para a outra? Por exemplo, volume de dados, vazão, latência ou
  tamanho da equipe.
- **QS6.4:** que tipo de evidência sustenta cada critério, e onde a literatura
  formal e a cinzenta concordam ou divergem? Os tipos considerados são
  opinião, relato de experiência, medição e estudo acadêmico.

**Cargas consideradas:** as três avaliadas no experimento (busca textual,
vetorial e híbrida; fila de tarefas; séries temporais) e as do escopo
qualitativo da proposta (documentos com `JSONB`, agregações analíticas, dados
geoespaciais e geração automática de API). Fontes que discutem a escolha em
geral, sem uma carga específica, também entram.

## 2. Por que incluir literatura cinzenta

Resposta às sete perguntas da Tabela 4 de Garousi et al. (Diretriz 3). Pelo
artigo, uma ou mais respostas "sim" indicam a inclusão de literatura cinzenta.

| # | Pergunta (Tabela 4) | Resposta | Motivo |
|---|---|---|---|
| 1 | O assunto é complexo e não se resolve só com a literatura formal? | Sim | A escolha envolve operação, custo e equipe, que a literatura formal raramente trata. |
| 2 | Falta volume ou qualidade de evidência, ou consenso sobre como medir, na literatura formal? | Sim, a confirmar na pré-busca | Comparações entre o PostgreSQL e motores especializados aparecem sobretudo em textos de fornecedores e de praticantes. |
| 3 | A informação de contexto é importante para o assunto? | Sim | A resposta depende de escala, carga e equipe. |
| 4 | O objetivo é validar ou corroborar resultados científicos com experiência prática? | Sim | O experimento do TCC e a tese de Stonebraker são confrontados com a prática. |
| 5 | O objetivo é desafiar suposições da prática com pesquisa acadêmica, ou o contrário? | Sim | O discurso de usar o PostgreSQL para tudo é confrontado com medição. |
| 6 | Uma síntese de evidências da indústria e da academia seria útil a uma delas ou a ambas? | Sim | Os critérios de decisão servem aos dois públicos. |
| 7 | Há grande volume de fontes de praticantes, indicando interesse alto? | Sim, a confirmar na pré-busca | Há muitos textos e palestras de praticantes sobre consolidar no PostgreSQL. |

## 3. Busca

### 3.1 Pré-busca e conjunto de controle

Antes da busca oficial, uma pré-busca exploratória serve a dois fins:

- **Sinônimos:** levantar os termos usados para os conceitos da busca
  (Garousi et al., Seção 5.1.1).
- **Conjunto de controle:** montar um conjunto de 5 a 10 estudos formais
  relevantes, achados de forma exploratória.

As strings formais são ajustadas até recuperar todos os estudos do conjunto de
controle indexados em cada base. As versões testadas e a final ficam
registradas.

### 3.2 Literatura formal

- **Bases:**
  - Scopus, a base de cobertura ampla;
  - ACM Digital Library e IEEE Xplore, as bases de texto completo mais
    usadas em engenharia de software e bancos de dados.
- **Campos:** título, resumo e palavras-chave.
- **Período:** de 2010 até a data da busca. Cobre o período em que a
  persistência poliglota se firmou como prática (Sadalage e Fowler, 2012) e a
  evolução do PostgreSQL extensível discutida no trabalho. As obras de
  Stonebraker e Çetintemel (2005) e Stonebraker et al. (2007), anteriores ao
  período, entram na fundamentação como referências, não como fontes da
  revisão.
- **Strings iniciais,** sujeitas ao ajuste da pré-busca, com a sintaxe adaptada
  a cada base:

  | Bloco | Termos |
  |---|---|
  | F1, consolidação em geral | `postgres*` AND (`"polyglot persistence"` OR `"multi-model"` OR `"one size fits all"` OR `"general-purpose database"` OR `"specialized database"` OR `"purpose-built database"` OR `consolidat*`) |
  | F2, busca | `postgres*` AND (`elasticsearch` OR `opensearch` OR `lucene` OR `"full-text search"` OR `"vector database"` OR `pgvector` OR `"hybrid search"`) |
  | F3, fila | `postgres*` AND (`"message queue"` OR `"message broker"` OR `"job queue"` OR `rabbitmq` OR `kafka` OR `"skip locked"`) |
  | F4, séries temporais | `postgres*` AND (`"time series"` OR `"time-series"` OR `timescaledb` OR `influxdb`) |
  | F5, escopo qualitativo | `postgres*` AND (`mongodb` OR `jsonb` OR `"data warehouse"` OR `postgis` OR `postgrest`) |

  Cada bloco é uma busca separada, com as contagens registradas por bloco e
  por base.
- **Snowballing:** uma iteração para trás e para frente (Wohlin, 2014), a
  partir das fontes formais incluídas, pelo Google Scholar. Não sai das obras
  de fundamentação: a de Stonebraker e Çetintemel tem milhares de citações e
  tornaria o snowballing para frente inviável.

### 3.3 Literatura cinzenta

**Tipos e produtores** (Diretriz 6):

- documentação e blogs técnicos de fornecedores, tanto do lado do PostgreSQL
  quanto dos motores especializados;
- blogs de engenharia de empresas usuárias;
- artigos e blogs de praticantes;
- palestras de conferências de praticantes;
- *white papers*;
- preprints no arXiv, que a Tabela 1 de Garousi et al. põe na literatura
  cinzenta.

**Meios de busca** (Diretriz 7):

- **Google**, o buscador geral.
  - Sessão anônima, sem login, em `google.com` com idioma inglês.
  - Uma busca por string, com a data e a lista de resultados de cada página
    registradas, porque os resultados mudam com o tempo.
- **YouTube**, para palestras, com as mesmas strings.
- **arXiv**, com as strings formais F1 a F5.
- **Links das fontes incluídas** (Garousi et al., Seção 5.1.1), seguidos por
  uma iteração.

Strings do Google e do YouTube, iniciais e sujeitas à pré-busca. O Google
aceita poucos operadores, por isso as strings são curtas:

| String | Texto |
|---|---|
| G1 | `"just use postgres" OR "postgres for everything"` |
| G2 | `postgres instead of elasticsearch` |
| G3 | `pgvector vs vector database` |
| G4 | `postgres as a message queue vs rabbitmq` |
| G5 | `timescaledb vs influxdb` |
| G6 | `polyglot persistence vs single database postgres` |

**Critério de parada** (Diretriz 8): limitado por esforço, como na MLR usada de
exemplo pelo artigo. Os 100 primeiros resultados de cada string, e mais uma
página enquanto a última página examinada ainda trouxer alguma fonte
relevante nova.

Ficam de fora o contato direto com autores e as discussões em fórums como o
Hacker News. Os comentários desses fóruns são literatura de 3º nível, e os
artigos que eles discutem aparecem na busca do Google.

**Idiomas:** as strings são em inglês, e entram fontes em inglês e em
português.

## 4. Seleção

A seleção da literatura formal e da cinzenta corre de forma coordenada, com os
mesmos critérios de conteúdo e o mesmo registro (Diretriz 10). Parte da
avaliação de qualidade é usada já na seleção (Diretriz 9).

**Inclusão.** A fonte precisa atender a todos:

- **I1:** discute ou compara atender uma carga no PostgreSQL, com ou sem
  extensões, e atendê-la com um motor especializado; ou discute banco único
  contra persistência poliglota.
- **I2:** apresenta ao menos um critério, fator, condição ou evidência que
  pese nessa escolha: uma medição, um relato de experiência ou um argumento.
- **I3:** tem texto completo acessível, ou transcrição ou legenda no caso de
  vídeos, em inglês ou português.
- **I4:** foi publicada de 2010 em diante.

**Exclusão:**

- **E1:** anúncio de produto, notas de versão, tutorial ou documentação de uso
  sem discussão de prós e contras;
- **E2:** compara só motores especializados entre si, ou só configurações do
  PostgreSQL, sem a escolha entre consolidar e especializar;
- **E3:** duplicata ou outra versão de uma fonte já incluída, ficando a mais
  completa;
- **E4:** sem data identificável, pelo critério *Date* da Tabela 7, usado na
  seleção;
- **E5:** sem autoria identificável, de pessoa ou de organização.

**Etapas:**

1. remoção de duplicatas;
2. leitura do título e do resumo, ou do título e do trecho do resultado de
   busca;
3. leitura completa;
4. avaliação de qualidade, só para a literatura cinzenta;
5. snowballing e links, com os mesmos critérios.

Cada decisão fica registrada com o critério que a motivou. Antes da busca
oficial, os critérios são testados num piloto com cerca de 20 fontes da
pré-busca.

## 5. Avaliação de qualidade

**Literatura cinzenta** (Diretriz 11, Tabela 7): a lista de verificação da
Tabela 7, adaptada.

- **Pontuação:** cada pergunta recebe 1 (sim), 0,5 (em parte) ou 0 (não),
  como sugere o artigo (Seção 5.3).
- **Perguntas:**
  - autoridade do produtor (4);
  - metodologia (6);
  - objetividade (4);
  - data (1);
  - posição em relação a outras fontes (1);
  - novidade (2);
  - tipo de veículo (1): 1º nível vale 1, 2º nível 0,5 e 3º nível 0, conforme a
    Tabela 7. Preprints do arXiv e relatórios técnicos contam como 1º nível.
- **Adaptação:** o critério *Impact* sai. Ele depende de contagens de
  backlinks e de compartilhamentos que não estão disponíveis de forma
  uniforme, e a Diretriz 11 admite reduzir a lista. Ficam 19 perguntas.
- **Limiar:** metade da pontuação máxima, 9,5 de 19, como no exemplo do artigo
  (Seção 5.3, Tabela 9). As fontes abaixo dele saem da síntese e ficam
  registradas.
- **Interesse declarado:** o vínculo do autor com um fornecedor (pergunta "*Is
  there vested interest?*") é registrado também como campo da extração. Muitas
  fontes do tema vêm de fornecedores, tanto do lado do PostgreSQL quanto dos
  motores especializados. Elas não são excluídas por isso, mas o vínculo pesa
  na síntese.

**Literatura formal:** passou por revisão por pares e não é excluída por
qualidade. Cinco perguntas, com a mesma escala, dão o peso na síntese:

1. o objetivo está claro?
2. o método está descrito?
3. a carga e o ambiente estão descritos?
4. as limitações estão declaradas?
5. as conclusões decorrem dos dados?

## 6. Extração

Uma planilha com um registro por fonte, com o vínculo explícito entre cada dado
extraído e a fonte (Diretriz 12). Campos:

| Campo | Conteúdo |
|---|---|
| Identificação | código, referência completa, URL, link arquivado (Wayback Machine) e data de acesso |
| Tipo | formal ou cinzenta; nível da cinzenta |
| Ano | ano de publicação |
| Autoria | pessoa ou organização |
| Interesse | vínculo com fornecedor: do lado PostgreSQL, do lado especializado ou nenhum |
| Carga | busca, fila, séries temporais, documentos, analítico, geoespacial, API ou geral |
| Lado PostgreSQL | versão e extensões citadas |
| Lado especializado | motores citados |
| Evidência | opinião, relato de experiência, medição, estudo de caso ou experimento |
| Escala | volume de dados, vazão, latência ou tamanho de equipe informados |
| Critérios | trecho literal de cada critério, com o código atribuído na síntese |
| Direção | por critério: favorece consolidar, favorece especializar ou depende |
| Condição | limiar ou condição declarada para a mudança de escolha |
| Qualidade | nota da seção 5 |

Os arquivos ficam em `docs/revisao/`: `buscas.csv`, `triagem.csv`,
`qualidade.csv` e `extracao.csv`.

## 7. Síntese

Codificação qualitativa dos critérios (Diretriz 13), como na MLR usada de
exemplo pelo artigo (Seção 5.5):

1. **Categorias iniciais:** desempenho, escala, consistência transacional,
   complexidade operacional, custo, qualidade do resultado, maturidade do
   ecossistema e competência da equipe. Elas vêm das variáveis do experimento
   e da QS5.
2. **Codificação aberta e axial** dos trechos extraídos. Novas categorias
   surgem dos dados, e as iniciais podem ser fundidas ou descartadas.
3. **Catálogo de critérios.** Para cada critério:
   - a descrição;
   - a direção e a condição;
   - as cargas;
   - o número de fontes, por tipo e por nível;
   - o apoio ponderado pela qualidade;
   - os pontos de acordo e de divergência entre a literatura formal e a
     cinzenta (QS6.4).
4. **Triangulação com o experimento,** numa etapa separada, feita depois do
   catálogo: quais critérios as medições corroboram, quais contradizem e quais
   o experimento não testa. É o que alimenta a discussão do artigo e os
   critérios de decisão (proposta, seção 8, item 5).

Não há metanálise: as fontes cinzentas raramente relatam a dispersão das
medidas (Diretriz 13).

## 8. Funil de seleção

Contagens registradas em cada etapa e por fonte de busca, para a figura do
artigo (proposta, seção 6.1):

1. resultados por base e por string;
2. depois das duplicatas;
3. depois do título e do resumo ou trecho;
4. depois da leitura completa;
5. depois da avaliação de qualidade, só na cinzenta;
6. fontes acrescentadas por snowballing e por links;
7. conjunto final, separado entre formal e cinzenta e por nível.

## 9. Ameaças à validade da revisão

- **Resultados do Google variam** com o tempo e o usuário. Para mitigar, a
  busca é anônima, e a data e as listas de resultados ficam registradas.
- **Familiaridade maior do autor com o PostgreSQL,** a mesma ameaça declarada
  no experimento. Para mitigar:
  - os critérios de seleção são simétricos;
  - o vínculo com fornecedores é registrado dos dois lados;
  - a extração registra o critério na direção que a fonte afirma, a favor ou
    contra a consolidação.

## 10. Decisões

Tomadas pelo Léo em 23/11/2026, sobre as recomendações da proposta:

| # | Ponto | Decisão |
|---|---|---|
| 1 | Bases formais | Scopus, ACM DL e IEEE Xplore |
| 2 | Fontes cinzentas | Google, YouTube, arXiv e links das fontes incluídas |
| 3 | Parada no Google | 100 resultados por string, mais uma página enquanto houver fonte nova |
| 4 | Período | De 2010 em diante |
| 5 | Critério *Impact* da Tabela 7 | Retirado, ficando 19 perguntas |
| 6 | Limiar de qualidade | 9,5 de 19, metade do máximo |

## 11. Revisão de 23/11/2026: meios de busca na execução

**Contexto.** As buscas da execução são feitas por programa, sem acesso
institucional. Conferido em 23/11/2026, antes da busca oficial:

- **IEEE Xplore e YouTube:** respondem às consultas da própria interface de
  busca do site.
- **arXiv, OpenAlex, Semantic Scholar e Wayback Machine:** respondem por API
  aberta.

1. **Literatura formal:**
   - **IEEE Xplore** consultado pela interface de busca do site, no
     campo *All Metadata* (título, resumo, termos de indexação, autores e
     veículo), o mais próximo de título, resumo e palavras-chave que a
     consulta aceita sem passar do limite de termos.
   - **OpenAlex** índice aberto de cobertura ampla (Priem
     et al., 2022), com busca booleana em título e resumo
     (`title_and_abstract.search`).
   - **Semantic Scholar** índice voltado à computação que
     inclui as publicações da ACM, com busca em título e resumo e prefixo
     (`postgres*`) (Kinney et al., 2023).
   - Strings F1 a F5 com a sintaxe de cada índice. Onde não há prefixo,
     `postgres*` vira `postgres OR postgresql`, e `consolidat*` vira as formas
     da palavra. Período de 2010 em diante. Todos os resultados de cada
     string.
   - **Classificação pelo veículo:** artigo de periódico ou de conferência com
     revisão por pares é literatura formal. Preprint, tese, dissertação,
     capítulo sem revisão e relatório técnico vão para a cinzenta, conforme a
     Tabela 1 de Garousi et al.
2. **Literatura cinzenta:**
   - **Buscador web da ferramenta** Cada consulta devolve
     cerca de 15 resultados, sem paginação, e faz o papel de uma página. Para
     cada string G1 a G6, roda-se a string e variantes formadas com os
     sinônimos da pré-busca até somar 100 resultados distintos, e mais uma
     consulta enquanto a última trouxer fonte relevante nova.
   - **YouTube** Pela página de busca do site em inglês, com a regra
     de parada da seção 3.3: os 100 primeiros resultados de cada string, e
     mais uma página enquanto a última trouxer fonte relevante nova. Um vídeo passa no
     I3 só com transcrição ou versão escrita publicada fora do player, como as
     transcrições que alguns podcasts publicam no próprio site.
   - **arXiv** e **links das fontes incluídas,** sem mudança.
3. **Snowballing** pelo OpenAlex (referências e citações de cada fonte formal
   incluída), completado pelo Semantic Scholar.
4. **Texto completo:** procurado na página do editor e nas versões abertas que
   o OpenAlex e o Semantic Scholar indicam, inclusive no arXiv.
5. **Registro:** cada consulta guarda a data, o texto exato, o meio e os
   resultados na ordem devolvida, em `docs/revisao/buscas/`. Os programas ficam em `docs/revisao/scripts/`.


## Referências do protocolo

- GAROUSI, V.; FELDERER, M.; MÄNTYLÄ, M. V. Guidelines for including grey
  literature and conducting multivocal literature reviews in software
  engineering. *Information and Software Technology*, v. 106, 2019.
- KINNEY, R. et al. The Semantic Scholar Open Data Platform. arXiv:2301.10140,
  2023.
- KITCHENHAM, B.; CHARTERS, S. *Guidelines for performing Systematic Literature
  Reviews in Software Engineering*. EBSE Technical Report EBSE-2007-01, 2007.
- PRIEM, J.; PIWOWAR, H.; ORR, R. OpenAlex: a fully-open index of scholarly
  works, authors, venues, institutions, and concepts. arXiv:2205.01833, 2022.
- WOHLIN, C. Guidelines for snowballing in systematic literature studies and a
  replication in software engineering. In: *EASE*, 2014.
