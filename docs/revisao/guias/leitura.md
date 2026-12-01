# Guia da leitura completa, da avaliação de qualidade e da extração

Aplicação das seções 4 (etapa 3), 5 e 6 de `docs/protocolo-mlr.md`. O texto inteiro de cada fonte
é lido antes de qualquer decisão.

**Questão e subquestões.** QS6.1 que critérios ou fatores pesam na escolha entre consolidar no
PostgreSQL e especializar; QS6.2 para quais cargas e em que direção (favorece consolidar, favorece
especializar, depende); QS6.3 que condições ou limiares mudam a escolha (volume, vazão, latência,
tamanho da equipe); QS6.4 que tipo de evidência sustenta cada critério.

## 1. Decisão na leitura completa

Os critérios da triagem (`guias/triagem.md`), agora sobre o texto inteiro:
- **I1:** discute ou compara atender uma carga no PostgreSQL (com ou sem extensões) e atendê-la
  com um motor especializado; ou banco único/multimodelo contra persistência poliglota.
- **I2:** apresenta ao menos um critério, fator, condição ou evidência que pese nessa escolha.
- **I3:** texto em inglês ou português acessível (vídeo: transcrição publicada fora do player).
- **I4:** de 2010 em diante.
- **E1** a **E5** e os esclarecimentos do piloto, como na triagem.

## 2. Qualidade

**Literatura cinzenta:** Tabela 7 de Garousi, Felderer e Mäntylä (2019), sem o critério *Impact*.
Cada pergunta vale 1 (sim), 0,5 (em parte) ou 0 (não); máximo de 19; limiar de 9,5. As perguntas
sobre opinião subjetiva e interesse declarado são pontuadas invertidas, como na Tabela 9 do artigo.

| Código | Pergunta |
|---|---|
| a1 | A organização que publica é reputada? |
| a2 | O autor está ligado a uma organização reputada? |
| a3 | O autor publicou outros trabalhos na área? |
| a4 | O autor tem experiência na área (cargo, histórico)? |
| m1 | A fonte declara claramente o objetivo? |
| m2 | A fonte declara um método (como chegou às conclusões, como mediu)? |
| m3 | É apoiada em referências reconhecidas e atuais (links para fontes sólidas contam)? |
| m4 | Declara limites ou ressalvas? |
| m5 | Trata de uma questão específica? |
| m6 | Refere-se a uma população ou caso particular (um sistema, uma empresa, uma carga)? |
| o1 | A apresentação é equilibrada (mostra também o outro lado)? |
| o2 | É objetiva, e não só opinião subjetiva? (1 = objetiva, com evidência) |
| o3 | Está livre de interesse declarado? (1 = sem vínculo com fornecedor do que defende) |
| o4 | As conclusões decorrem dos dados apresentados? |
| d1 | Tem data clara? |
| p1 | Liga ou discute fontes relacionadas importantes, formais ou cinzentas? |
| n1 | Acrescenta algo próprio à questão? |
| n2 | Reforça ou refuta uma posição corrente? |
| t1 | Nível do veículo: 1 para livros, revistas, teses, relatórios governamentais, *white papers*, preprints do arXiv e relatórios técnicos; 0,5 para notícias, apresentações, vídeos e podcasts, sites de perguntas, wikis e veículos editoriais (InfoQ, The New Stack); 0 para blogs, inclusive blogs e páginas de "learn", documentação ou comparação de fornecedores, Medium, DEV, Hackernoon e DZone |

**Literatura formal:** cinco perguntas, mesma escala, só para o peso na síntese: f1 objetivo
claro; f2 método descrito; f3 carga e ambiente descritos; f4 limitações declaradas; f5 conclusões
decorrem dos dados.

## 3. Extração

| Campo | Conteúdo |
|---|---|
| tipo | `formal` ou `cinzenta` |
| nivel | nível da cinzenta (1, 2 ou 3) |
| ano | ano de publicação |
| autoria | pessoas e/ou organização |
| interesse | `lado PostgreSQL` (Timescale/Tiger Data, Supabase, Neon, ParadeDB, Crunchy, EDB, Xata, Nile, Tembo...), `lado especializado` (Elastic, InfluxData, Pinecone, Qdrant, Zilliz, ClickHouse, Confluent, CloudAMQP, MongoDB...), `outro fornecedor` ou `nenhum` |
| carga | `busca`, `vetorial`, `fila`, `séries temporais`, `documentos`, `analítico`, `geoespacial`, `cache`, `API` ou `geral` |
| lado_pg | versão e extensões citadas |
| lado_especializado | motores citados |
| evidencia | `opinião`, `relato de experiência`, `medição`, `estudo de caso` ou `experimento` |
| escala | volume, vazão, latência ou tamanho de equipe informados |
| criterios | para cada critério: `trecho` literal (até 40 palavras, sem alterar nada), `fator` (o critério em poucas palavras), `direcao` (`consolidar`, `especializar` ou `depende`) e `condicao` (limiar ou condição declarada para mudar a escolha) |

O trecho é sempre cópia exata do texto. O critério é registrado na direção que a fonte afirma, a
favor ou contra a consolidação.
