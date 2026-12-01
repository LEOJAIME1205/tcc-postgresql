# Catálogo de critérios

Gerado por `scripts/catalogo.py` a partir de `criterios.csv`, `extracao.csv` e `sintese/codigos.json`.
2730 trechos de 377 fontes. Contagens por fonte; C/E/D = fontes que favorecem consolidar, especializar ou dizem que depende; apoio = soma das notas de qualidade normalizadas (cinzenta/19, formal/5) das fontes em cada direção; QS6.4 compara a direção mais apontada nas fontes formais e nas cinzentas quando cada lado tem ao menos três fontes.

## Desempenho

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K01 | Latência de consulta | 144 (53/91) | 54/94/15 | 37.66/64.05/11.01 | 19/40/5 | 35/54/10 | acordo | vetorial: 51; geral: 34; séries temporais: 32; documentos: 27; busca: 26; fila: 18; analítico: 17; cache: 16; geoespacial: 14; API: 3 |
| K02 | Vazão de escrita e ingestão | 107 (22/85) | 44/61/23 | 31.32/39.29/15.66 | 9/15/0 | 35/46/23 | acordo | séries temporais: 45; fila: 36; geral: 25; documentos: 15; busca: 13; analítico: 11; vetorial: 11; cache: 10; geoespacial: 5; API: 1 |
| K03 | Vazão de leitura e concorrência | 54 (16/38) | 24/28/14 | 16.07/21.33/10.27 | 4/14/2 | 20/14/12 | divergência | vetorial: 18; fila: 15; geral: 11; séries temporais: 11; cache: 9; documentos: 7; analítico: 7; busca: 6; API: 5; geoespacial: 4 |
| K04 | Desempenho analítico e de agregação | 62 (17/45) | 18/44/5 | 12.83/27.15/2.63 | 8/9/0 | 10/35/5 | acordo | analítico: 36; séries temporais: 32; geral: 21; busca: 15; documentos: 14; vetorial: 13; cache: 11; fila: 7; geoespacial: 4; API: 1 |
| K05 | Construção e manutenção de índice | 34 (4/30) | 7/21/7 | 4.57/14.54/5.16 | 1/2/1 | 6/19/6 | acordo | vetorial: 23; séries temporais: 6; busca: 5; documentos: 2; analítico: 2; geoespacial: 1; fila: 1; cache: 1; geral: 1 |
| K06 | Inchaço MVCC e VACUUM | 21 (0/21) | 2/19/5 | 1.18/12.76/3.26 | 0/0/0 | 2/19/5 | poucas formais | fila: 12; analítico: 4; séries temporais: 4; geral: 4; vetorial: 2; API: 2; cache: 2 |
| K07 | Interferência entre cargas | 30 (1/29) | 1/23/8 | 0.5/14.62/5.26 | 0/1/0 | 1/22/8 | poucas formais | fila: 11; vetorial: 9; geral: 8; analítico: 7; séries temporais: 5; busca: 5; cache: 4; API: 2; documentos: 2 |

## Escala

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K08 | Volume de dados | 116 (16/100) | 62/58/34 | 37.91/36.41/22.42 | 3/9/6 | 59/49/28 | divergência | vetorial: 42; séries temporais: 40; geral: 30; analítico: 24; busca: 21; documentos: 16; fila: 13; cache: 11; geoespacial: 10 |
| K09 | Escala horizontal e limite de nó único | 94 (32/62) | 19/74/13 | 12.81/48.21/9.27 | 7/27/5 | 12/47/8 | acordo | geral: 46; documentos: 25; séries temporais: 21; vetorial: 21; analítico: 16; fila: 14; geoespacial: 12; cache: 11; busca: 8; API: 3 |
| K10 | Elasticidade e picos de tráfego | 5 (0/5) | 2/3/1 | 1.32/2.05/0.61 | 0/0/0 | 2/3/1 | poucas formais | vetorial: 4; geral: 1 |

## Consistência transacional e integridade de dados

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K11 | Transações ACID e atomicidade entre dados | 108 (33/75) | 98/8/12 | 63.8/5.13/8.52 | 27/5/8 | 71/3/4 | acordo | geral: 42; vetorial: 31; documentos: 26; fila: 22; busca: 16; cache: 16; analítico: 15; séries temporais: 7; geoespacial: 6; API: 3 |
| K12 | Sincronização e duplicação entre sistemas | 72 (8/64) | 67/1/8 | 41.19/0.92/4.63 | 6/0/3 | 61/1/5 | acordo | vetorial: 33; geral: 28; busca: 24; analítico: 18; documentos: 13; cache: 13; séries temporais: 12; fila: 8; geoespacial: 3 |
| K13 | Frescor e defasagem dos dados | 17 (3/14) | 9/5/3 | 5.48/3.06/1.68 | 2/1/0 | 7/4/3 | acordo | busca: 7; analítico: 4; vetorial: 4; geral: 3; geoespacial: 2; fila: 1; séries temporais: 1 |

## Confiabilidade, disponibilidade e segurança

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K14 | Durabilidade e garantias de entrega | 20 (1/19) | 8/6/7 | 5.45/3.63/4.83 | 0/0/1 | 8/6/6 | poucas formais | fila: 14; séries temporais: 4; cache: 3; geral: 3; busca: 2; API: 1; vetorial: 1; geoespacial: 1; documentos: 1 |
| K15 | Disponibilidade, replicação e recuperação | 34 (2/32) | 19/11/4 | 12.16/7.24/2.32 | 1/0/1 | 18/11/3 | poucas formais | fila: 12; geral: 11; vetorial: 11; cache: 8; séries temporais: 8; analítico: 7; busca: 5; documentos: 4; API: 2; geoespacial: 2 |
| K37 | Segurança, conformidade e governança | 22 (4/18) | 14/7/1 | 8.65/3.91/0.61 | 3/1/0 | 11/6/1 | acordo | vetorial: 12; geral: 9; busca: 5; séries temporais: 5; cache: 4; fila: 3; documentos: 3; analítico: 1; geoespacial: 1 |

## Complexidade operacional

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K16 | Número de sistemas a operar | 185 (26/159) | 174/3/11 | 110.6/1.82/6.57 | 22/1/3 | 152/2/8 | acordo | vetorial: 60; geral: 51; fila: 44; busca: 36; séries temporais: 35; documentos: 24; cache: 23; analítico: 22; geoespacial: 5; API: 3 |
| K18 | Esforço de ajuste e operação do banco | 19 (3/16) | 3/11/5 | 1.89/7.18/3.71 | 0/0/3 | 3/11/2 | divergência | vetorial: 6; fila: 4; séries temporais: 3; geral: 3; busca: 2; analítico: 2; geoespacial: 2; documentos: 1 |
| K19 | Operação gerenciada e facilidade de uso | 27 (2/25) | 5/15/7 | 3.11/9.62/4.26 | 1/1/0 | 4/14/7 | poucas formais | vetorial: 14; busca: 9; séries temporais: 8; geral: 6; fila: 5; analítico: 3; documentos: 2; cache: 1; geoespacial: 1 |
| K20 | Observabilidade e depuração | 8 (1/7) | 8/0/0 | 5.66/0/0 | 1/0/0 | 7/0/0 | poucas formais | geral: 3; fila: 2; documentos: 2; vetorial: 2; analítico: 1; busca: 1; cache: 1 |

## Trajetória da adoção

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K17 | Reuso de infraestrutura e dados existentes | 33 (5/28) | 29/3/4 | 19.82/2.05/2.77 | 5/0/2 | 24/3/2 | acordo | vetorial: 17; fila: 8; busca: 6; séries temporais: 5; geral: 3; analítico: 2; geoespacial: 2; documentos: 2; cache: 1 |
| K40 | Evolução, momento e custo de migrar | 61 (5/56) | 30/13/22 | 19.83/8.03/14.62 | 3/0/2 | 27/13/20 | acordo | geral: 23; séries temporais: 18; fila: 17; vetorial: 17; busca: 13; analítico: 13; cache: 10; documentos: 7; geoespacial: 5; API: 2 |

## Custo

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K21 | Custo de infraestrutura e hospedagem | 41 (5/36) | 31/10/5 | 18.93/6.03/2.66 | 3/1/2 | 28/9/3 | acordo | vetorial: 23; séries temporais: 8; fila: 7; geral: 6; documentos: 4; busca: 4; cache: 4; analítico: 3 |
| K22 | Custo de armazenamento e memória | 68 (14/54) | 23/34/13 | 16.05/23.97/9.08 | 5/8/1 | 18/26/12 | acordo | vetorial: 27; séries temporais: 25; busca: 11; documentos: 7; geral: 7; analítico: 7; geoespacial: 4; cache: 4; fila: 3 |
| K23 | Licença e preço do serviço | 25 (2/23) | 19/3/4 | 11.93/1.74/2.19 | 1/0/1 | 18/3/3 | poucas formais | vetorial: 8; séries temporais: 8; geral: 7; analítico: 5; fila: 4; busca: 3; documentos: 2; cache: 1 |
| K24 | Custo de desenvolvimento e integração | 27 (4/23) | 21/1/5 | 14.14/0.79/2.54 | 2/0/2 | 19/1/3 | empate num dos lados | geral: 12; séries temporais: 7; vetorial: 6; documentos: 5; busca: 4; fila: 4; analítico: 4; cache: 2 |

## Qualidade do resultado

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K25 | Qualidade e relevância da busca | 16 (2/14) | 4/10/4 | 2.89/6.43/2.39 | 0/2/0 | 4/8/4 | poucas formais | busca: 16; vetorial: 6; geral: 3; documentos: 3; analítico: 2; séries temporais: 1; fila: 1; cache: 1 |
| K26 | Recall da busca vetorial aproximada | 20 (1/19) | 8/6/9 | 5.45/4.72/6.47 | 0/1/0 | 8/5/9 | poucas formais | vetorial: 20; busca: 4; analítico: 1 |

## Funcionalidade e recursos do motor

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K27 | Completude de recursos do motor | 65 (12/53) | 15/50/8 | 10.91/32.27/5.23 | 7/4/3 | 8/46/5 | divergência | fila: 23; vetorial: 19; séries temporais: 18; busca: 17; geral: 12; documentos: 9; geoespacial: 8; analítico: 6; cache: 6 |
| K28 | Busca híbrida e filtragem por metadados | 38 (3/35) | 18/19/6 | 11.93/13.29/4.09 | 2/1/1 | 16/18/5 | divergência | vetorial: 36; busca: 11; analítico: 3; séries temporais: 1; fila: 1; geral: 1 |
| K29 | Expressividade de consulta e junções | 100 (20/80) | 95/16/6 | 62.36/11.37/4.43 | 19/3/1 | 76/13/5 | acordo | séries temporais: 49; geral: 23; vetorial: 23; documentos: 16; analítico: 10; busca: 9; cache: 8; geoespacial: 8; fila: 5; API: 1 |
| K30 | Suficiência do recurso nativo | 51 (10/41) | 43/1/9 | 28.38/0.61/6.14 | 9/0/1 | 34/1/8 | acordo | geral: 21; busca: 20; fila: 15; analítico: 15; vetorial: 14; séries temporais: 12; cache: 11; documentos: 8; geoespacial: 4; API: 1 |

## Modelo de dados e padrão de acesso

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K31 | Adequação do modelo de dados | 84 (29/55) | 28/52/16 | 16.67/32.47/9.37 | 10/18/7 | 18/34/9 | acordo | geral: 53; documentos: 30; séries temporais: 23; analítico: 15; cache: 12; vetorial: 9; geoespacial: 9; busca: 8; fila: 4 |
| K32 | Esquema e desnormalização | 34 (19/15) | 10/24/2 | 6.5/17.17/1.9 | 1/16/2 | 9/8/0 | divergência | documentos: 19; geral: 15; séries temporais: 8; geoespacial: 6; analítico: 6; cache: 5; busca: 5; vetorial: 4 |
| K33 | Perfil de acesso e de escrita | 60 (13/47) | 18/23/26 | 11.64/15.1/18.28 | 2/4/10 | 16/19/16 | divergência | geral: 27; séries temporais: 23; analítico: 20; documentos: 12; vetorial: 10; busca: 10; cache: 8; fila: 7; API: 2; geoespacial: 1 |

## Maturidade do ecossistema e fornecedor

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K34 | Maturidade e estabilidade do produto | 32 (5/27) | 26/4/2 | 16.42/2.21/1.3 | 4/0/1 | 22/4/1 | acordo | séries temporais: 14; vetorial: 11; busca: 7; geral: 6; documentos: 4; analítico: 3; geoespacial: 3; fila: 2; cache: 2 |
| K35 | Ecossistema, integrações e comunidade | 38 (8/30) | 27/10/2 | 17.05/6.37/1.8 | 6/0/2 | 21/10/0 | acordo | séries temporais: 22; analítico: 9; geral: 7; vetorial: 7; fila: 6; busca: 4; geoespacial: 3; documentos: 2; cache: 1 |
| K36 | Dependência de fornecedor e licença | 19 (1/18) | 15/2/4 | 9.0/1.29/2.46 | 0/0/1 | 15/2/3 | poucas formais | séries temporais: 9; geral: 8; vetorial: 3; analítico: 3; fila: 3; documentos: 1; busca: 1 |

## Competência e organização da equipe

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K38 | Familiaridade e curva de aprendizado | 65 (9/56) | 52/9/9 | 32.55/5.66/5.8 | 4/2/5 | 48/7/4 | divergência | séries temporais: 29; geral: 21; vetorial: 12; analítico: 11; fila: 9; busca: 8; documentos: 7; geoespacial: 4; cache: 3 |
| K39 | Porte e organização da equipe | 24 (0/24) | 14/9/5 | 8.45/5.61/3.58 | 0/0/0 | 14/9/5 | poucas formais | geral: 11; fila: 9; vetorial: 9; documentos: 6; séries temporais: 6; cache: 5; analítico: 4; busca: 3; geoespacial: 2 |

## Validade da evidência e da medição

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K41 | Validade e sensibilidade da medição | 17 (3/14) | 1/0/16 | 0.71/0/10.97 | 0/0/3 | 1/0/13 | acordo | vetorial: 9; geral: 4; séries temporais: 3; busca: 2; analítico: 2; cache: 1; documentos: 1; fila: 1 |

## Outro

| Código | Critério | Fontes (F/C) | C/E/D | Apoio C/E/D | Formal C/E/D | Cinzenta C/E/D | QS6.4 | Cargas |
|---|---|---|---|---|---|---|---|---|
| K42 | Outro | 33 (16/17) | 5/5/26 | 2.88/3.32/17.17 | 1/1/16 | 4/4/10 | acordo | geral: 23; documentos: 13; analítico: 8; séries temporais: 7; vetorial: 5; busca: 4; cache: 4; fila: 3 |

