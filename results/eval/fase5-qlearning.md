# Fase 5 do Q-Learning tabular

A bateria concluiu nove treinos, com 4,8 milhões de passos, 32.400 batalhas nas avaliações finais e 45.000 nas avaliações de checkpoints. Treino e avaliação usaram a instância isolada do Showdown na porta 8001.

## Vitória no pool geral (%)

As células mostram a média simples das três seeds, a faixa [mínimo–máximo] e o IC95 de Wilson calculado sobre as vitórias e partidas agregadas. Cada run usou a seed de avaliação 42 e disputou 1.000 batalhas no pool por oponente.

| Configuração | Oponente | Geral | Normal | Voador | Levitate |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Q-Learning 300k · immune | random | 88,8 [88,4–89,5]<br>IC 87,6–89,8 | 88,7 [88,2–89,2]<br>IC 87,4–89,9 | 92,2 [91,5–93,5]<br>IC 89,3–94,3 | 78,7 [74,5–80,9]<br>IC 71,3–84,7 |
| Q-Learning 300k · immune | maxbp | 88,6 [87,7–90,2]<br>IC 87,4–89,7 | 88,3 [87,5–89,5]<br>IC 86,9–89,5 | 92,8 [89,5–96,7]<br>IC 90,1–94,8 | 79,4 [76,6–80,9]<br>IC 72,0–85,3 |
| Q-Learning 300k · immune | heuristic | 81,0 [80,3–82,1]<br>IC 79,6–82,4 | 79,8 [79,2–80,9]<br>IC 78,2–81,4 | 86,9 [85,0–88,2]<br>IC 83,5–89,7 | 82,3 [80,9–83,0]<br>IC 75,1–87,7 |
| Q-Learning 300k · hp_delta | random | 87,6 [86,8–88,0]<br>IC 86,3–88,7 | 87,7 [86,9–88,1]<br>IC 86,3–88,9 | 88,0 [86,3–90,2]<br>IC 84,7–90,7 | 84,4 [80,9–89,4]<br>IC 77,5–89,5 |
| Q-Learning 300k · hp_delta | maxbp | 87,5 [86,5–88,8]<br>IC 86,3–88,6 | 87,6 [86,8–88,9]<br>IC 86,2–88,9 | 90,4 [89,5–91,5]<br>IC 87,4–92,8 | 75,9 [70,2–78,7]<br>IC 68,2–82,2 |
| Q-Learning 300k · hp_delta | heuristic | 80,4 [79,0–81,9]<br>IC 78,9–81,7 | 80,0 [79,1–81,2]<br>IC 78,4–81,6 | 86,1 [84,3–87,6]<br>IC 82,6–88,9 | 68,1 [59,6–74,5]<br>IC 60,0–75,2 |
| Q-Learning 1M · immune | random | 87,3 [86,5–88,0]<br>IC 86,1–88,5 | 87,2 [86,6–87,6]<br>IC 85,8–88,4 | 91,1 [89,5–92,8]<br>IC 88,1–93,3 | 78,0 [74,5–85,1]<br>IC 70,5–84,1 |
| Q-Learning 1M · immune | maxbp | 87,7 [86,9–88,8]<br>IC 86,5–88,8 | 87,5 [86,4–88,6]<br>IC 86,1–88,8 | 91,7 [89,5–93,5]<br>IC 88,8–93,9 | 78,0 [76,6–78,7]<br>IC 70,5–84,1 |
| Q-Learning 1M · immune | heuristic | 78,9 [76,6–80,2]<br>IC 77,4–80,3 | 77,8 [75,1–79,9]<br>IC 76,1–79,4 | 85,2 [81,7–88,9]<br>IC 81,6–88,1 | 76,6 [74,5–80,9]<br>IC 69,0–82,8 |
| PPO 300k · immune | random | 91,8 [91,7–92,0]<br>IC 90,8–92,8 | 92,0 [91,9–92,1]<br>IC 90,8–93,0 | 93,7 [92,8–94,8]<br>IC 91,1–95,6 | 83,7 [80,9–85,1]<br>IC 76,7–88,9 |
| PPO 300k · immune | maxbp | 90,4 [90,0–91,0]<br>IC 89,3–91,4 | 90,1 [89,5–91,1]<br>IC 88,9–91,3 | 95,0 [94,8–95,4]<br>IC 92,6–96,6 | 80,1 [76,6–83,0]<br>IC 72,8–85,9 |
| PPO 300k · immune | heuristic | 82,8 [82,3–83,3]<br>IC 81,4–84,1 | 82,1 [81,6–82,4]<br>IC 80,5–83,6 | 87,6 [86,9–88,2]<br>IC 84,2–90,3 | 80,1 [76,6–83,0]<br>IC 72,8–85,9 |
| DQN 300k · immune | random | 91,0 [90,6–91,3]<br>IC 90,0–92,0 | 91,1 [90,5–91,9]<br>IC 89,9–92,2 | 93,2 [90,2–94,8]<br>IC 90,6–95,2 | 82,3 [78,7–85,1]<br>IC 75,1–87,7 |
| DQN 300k · immune | maxbp | 91,0 [90,5–91,2]<br>IC 89,9–91,9 | 90,6 [90,0–91,0]<br>IC 89,3–91,7 | 95,6 [94,8–96,7]<br>IC 93,4–97,2 | 82,3 [80,9–83,0]<br>IC 75,1–87,7 |
| DQN 300k · immune | heuristic | 83,1 [82,9–83,3]<br>IC 81,7–84,4 | 82,1 [82,0–82,2]<br>IC 80,5–83,6 | 88,5 [87,6–89,5]<br>IC 85,2–91,1 | 82,3 [80,9–83,0]<br>IC 75,1–87,7 |

## Chimecho e memória de Earthquake (%)

Cada run disputou 200 batalhas contra Chimecho por política oponente. O denominador da taxa de repetição conta golpes executados após um evento de imunidade a Earthquake, e a média usa as seeds com exposição.

| Configuração | Oponente | Vitória vs Chimecho | EQ após imunidade de Chimecho | EQ após imunidade · Levitate no pool |
| :-- | :-- | :-- | :-- | :-- |
| Q-Learning 300k · immune | random | 86,0 [78,5–91,0]<br>IC 83,0–88,5 | 3,9 [0,0–10,7]<br>116/2402 | 1,4 [0,0–4,3]<br>3/169 |
| Q-Learning 300k · immune | maxbp | 74,0 [63,5–83,0]<br>IC 70,3–77,3 | 1,2 [0,0–3,2]<br>20/1338 | 4,0 [0,0–11,9]<br>5/126 |
| Q-Learning 300k · immune | heuristic | 71,8 [64,0–77,0]<br>IC 68,1–75,3 | 1,3 [0,0–3,5]<br>21/1345 | 1,8 [0,0–5,4]<br>2/89 |
| Q-Learning 300k · hp_delta | random | 82,5 [78,0–85,0]<br>IC 79,3–85,3 | 7,4 [1,5–16,4]<br>209/2778 | 5,2 [1,5–8,9]<br>8/169 |
| Q-Learning 300k · hp_delta | maxbp | 30,8 [19,5–39,5]<br>IC 27,3–34,6 | 26,5 [5,2–46,0]<br>502/1916 | 11,4 [8,7–15,2]<br>14/128 |
| Q-Learning 300k · hp_delta | heuristic | 33,5 [23,0–39,0]<br>IC 29,8–37,4 | 24,5 [3,2–44,3]<br>454/1859 | 11,1 [2,6–24,2]<br>12/117 |
| Q-Learning 1M · immune | random | 81,3 [69,0–88,5]<br>IC 78,0–84,2 | 0,0 [0,0–0,0]<br>0/2165 | 7,0 [0,0–19,7]<br>42/346 |
| Q-Learning 1M · immune | maxbp | 64,5 [46,5–78,5]<br>IC 60,6–68,2 | 0,0 [0,0–0,0]<br>0/1378 | 5,1 [0,0–15,4]<br>28/263 |
| Q-Learning 1M · immune | heuristic | 64,7 [56,5–76,0]<br>IC 60,8–68,4 | 0,0 [0,0–0,0]<br>0/1388 | 2,1 [0,0–6,3]<br>4/142 |
| PPO 300k · immune | random | 90,7 [87,0–92,5]<br>IC 88,1–92,7 | 0,0 [0,0–0,0]<br>0/2586 | 0,0 [0,0–0,0]<br>0/184 |
| PPO 300k · immune | maxbp | 83,0 [79,0–88,0]<br>IC 79,8–85,8 | 0,0 [0,0–0,0]<br>0/1599 | 0,0 [0,0–0,0]<br>0/133 |
| PPO 300k · immune | heuristic | 83,2 [81,5–85,0]<br>IC 80,0–85,9 | 0,0 [0,0–0,0]<br>0/1622 | 1,0 [0,0–2,9]<br>1/122 |
| DQN 300k · immune | random | 89,3 [88,5–90,5]<br>IC 86,6–91,6 | 3,8 [0,0–10,9]<br>100/2611 | 2,2 [0,0–4,7]<br>4/177 |
| DQN 300k · immune | maxbp | 84,0 [83,0–85,5]<br>IC 80,9–86,7 | 0,0 [0,0–0,0]<br>0/1633 | 0,0 [0,0–0,0]<br>0/101 |
| DQN 300k · immune | heuristic | 82,5 [82,0–83,0]<br>IC 79,3–85,3 | 0,0 [0,0–0,0]<br>0/1630 | 0,0 [0,0–0,0]<br>0/88 |

## Golpes usados no pool (%)

Médias por grupo entre as nove combinações de seed de treino e política oponente, com cada combinação ponderada igualmente.

| Configuração | Grupo | earthquake | surf | icebeam | toxic |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Q-Learning 300k · immune | normal | 50,7 | 31,2 | 15,2 | 2,9 |
| Q-Learning 300k · immune | voador | 3,8 | 26,5 | 68,2 | 1,5 |
| Q-Learning 300k · immune | levitate | 13,1 | 45,7 | 33,2 | 8,0 |
| Q-Learning 300k · hp_delta | normal | 49,1 | 32,5 | 12,9 | 5,5 |
| Q-Learning 300k · hp_delta | voador | 4,8 | 28,4 | 59,0 | 7,7 |
| Q-Learning 300k · hp_delta | levitate | 14,6 | 44,2 | 23,7 | 17,5 |
| Q-Learning 1M · immune | normal | 51,0 | 23,5 | 19,8 | 5,7 |
| Q-Learning 1M · immune | voador | 2,7 | 30,0 | 65,1 | 2,2 |
| Q-Learning 1M · immune | levitate | 16,7 | 36,0 | 31,7 | 15,6 |

## Cobertura da tabela

A tabela comporta 5508 estados de decisão. A cobertura usa como denominador a união dos estados de decisão observados no treino ou na avaliação de todos os runs do mesmo modo de memória. Essa união empírica é um limite inferior do conjunto alcançável. A coluna Q≠0 conta estados com pelo menos um valor diferente de zero.

| Run | Visitados no treino | Q≠0 | Distintos na avaliação | Alcançáveis observados | Cobertura |
| :-- | :-- | :-- | :-- | :-- | :-- |
| qlearning-shaped-300k-immune-s1 | 857 | 857 | 438 | 888 | 96,5% |
| qlearning-shaped-300k-immune-s2 | 855 | 855 | 424 | 888 | 96,3% |
| qlearning-shaped-300k-immune-s3 | 853 | 853 | 413 | 888 | 96,1% |
| qlearning-shaped-300k-s1 | 1249 | 1249 | 484 | 1312 | 95,2% |
| qlearning-shaped-300k-s2 | 1249 | 1249 | 513 | 1312 | 95,2% |
| qlearning-shaped-300k-s3 | 1240 | 1240 | 530 | 1312 | 94,5% |
| qlearning-shaped-1m-immune-s1 | 879 | 879 | 431 | 888 | 99,0% |
| qlearning-shaped-1m-immune-s2 | 882 | 882 | 431 | 888 | 99,3% |
| qlearning-shaped-1m-immune-s3 | 881 | 881 | 433 | 888 | 99,2% |

## Estados com Q zero na avaliação (%)

A métrica classifica a decisão pela linha inteira da tabela. Em um empate, a política escolhe o primeiro golpe válido na ordem Earthquake, Surf, Ice Beam e Toxic. As frações identificam decisões com Q zero sobre todas as decisões. As últimas colunas contam escolhas de Earthquake nesse caso.

| Configuração | Oponente | Pool geral | Normal | Voador | Levitate | Chimecho | EQ em Q zero · Pool | EQ em Q zero · Chimecho | EQ em Q zero e após imunidade · Chimecho |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| Q-Learning 300k · immune | random | 0,0 [0,0–0,0]<br>0/10701 | 0,0 [0,0–0,0]<br>0/8413 | 0,0 [0,0–0,0]<br>0/1623 | 0,0 [0,0–0,0]<br>0/665 | 0,0 [0,0–0,0]<br>0/3462 | 0/0 | 0/0 | 0 |
| Q-Learning 300k · immune | maxbp | 0,0 [0,0–0,0]<br>0/8444 | 0,0 [0,0–0,0]<br>0/6658 | 0,0 [0,0–0,0]<br>0/1303 | 0,0 [0,0–0,0]<br>0/483 | 0,0 [0,0–0,0]<br>0/2462 | 0/0 | 0/0 | 0 |
| Q-Learning 300k · immune | heuristic | 0,0 [0,0–0,0]<br>0/8227 | 0,0 [0,0–0,0]<br>0/6563 | 0,0 [0,0–0,0]<br>0/1233 | 0,0 [0,0–0,0]<br>0/431 | 0,0 [0,0–0,0]<br>0/2482 | 0/0 | 0/0 | 0 |
| Q-Learning 300k · hp_delta | random | 0,0 [0,0–0,0]<br>0/11034 | 0,0 [0,0–0,0]<br>0/8648 | 0,0 [0,0–0,0]<br>0/1721 | 0,0 [0,0–0,0]<br>0/665 | 0,0 [0,0–0,0]<br>0/3463 | 0/0 | 0/0 | 0 |
| Q-Learning 300k · hp_delta | maxbp | 0,0 [0,0–0,0]<br>0/8944 | 0,0 [0,0–0,0]<br>0/7104 | 0,0 [0,0–0,0]<br>0/1353 | 0,0 [0,0–0,0]<br>0/487 | 0,0 [0,0–0,0]<br>0/2931 | 0/0 | 0/0 | 0 |
| Q-Learning 300k · hp_delta | heuristic | 0,0 [0,0–0,0]<br>1/8610 | 0,0 [0,0–0,0]<br>0/6889 | 0,0 [0,0–0,0]<br>0/1272 | 0,2 [0,0–0,7]<br>1/449 | 0,0 [0,0–0,0]<br>0/2858 | 1/1 | 0/0 | 0 |
| Q-Learning 1M · immune | random | 0,0 [0,0–0,0]<br>0/10945 | 0,0 [0,0–0,0]<br>0/8477 | 0,0 [0,0–0,0]<br>0/1672 | 0,0 [0,0–0,0]<br>0/796 | 0,0 [0,0–0,0]<br>0/3802 | 0/0 | 0/0 | 0 |
| Q-Learning 1M · immune | maxbp | 0,0 [0,0–0,0]<br>0/8691 | 0,0 [0,0–0,0]<br>0/6850 | 0,0 [0,0–0,0]<br>0/1270 | 0,0 [0,0–0,0]<br>0/571 | 0,0 [0,0–0,0]<br>0/2660 | 0/0 | 0/0 | 0 |
| Q-Learning 1M · immune | heuristic | 0,0 [0,0–0,0]<br>0/8399 | 0,0 [0,0–0,0]<br>0/6650 | 0,0 [0,0–0,0]<br>0/1288 | 0,0 [0,0–0,0]<br>0/461 | 0,0 [0,0–0,0]<br>0/2655 | 0/0 | 0/0 | 0 |

## Checkpoints com políticas determinísticas (%)

Cada célula mostra média [mínimo–máximo] e IC95 sobre 1.500 batalhas contra `random`, com 500 partidas por seed de treino e seed de avaliação 42. Para 75 mil passos, os checkpoints de 70 mil e 80 mil estavam à mesma distância nas nove execuções. O ponto da tabela e do CSV usa 70 mil. O ponto de 300 mil usa o modelo final de cada run.

![Vitória determinística por checkpoint](qlearning-curvas/vitoria-checkpoints.svg)

| Passos reais | PPO | DQN | Q-Learning |
| :-- | :-- | :-- | :-- |
| 10000 | 84,9 [83,4–86,0]<br>IC 83,0–86,6 | 89,2 [88,2–90,4]<br>IC 87,5–90,7 | 85,2 [82,6–87,0]<br>IC 83,3–86,9 |
| 20000 | 87,8 [84,6–89,8]<br>IC 86,0–89,4 | 86,6 [84,6–88,0]<br>IC 84,8–88,2 | 83,8 [82,0–87,2]<br>IC 81,8–85,6 |
| 30000 | 88,7 [87,4–90,0]<br>IC 87,0–90,2 | 90,5 [89,4–91,8]<br>IC 88,9–91,9 | 86,6 [86,4–86,8]<br>IC 84,8–88,2 |
| 50000 | 90,7 [90,0–92,0]<br>IC 89,2–92,1 | 89,3 [88,0–90,4]<br>IC 87,6–90,7 | 85,9 [83,8–87,6]<br>IC 84,1–87,6 |
| 70000 | 92,9 [91,8–93,6]<br>IC 91,5–94,1 | 91,0 [90,0–92,2]<br>IC 89,4–92,3 | 86,4 [85,4–87,0]<br>IC 84,6–88,0 |
| 100000 | 89,7 [88,4–90,4]<br>IC 88,1–91,2 | 91,6 [90,4–92,2]<br>IC 90,1–92,9 | 88,7 [86,6–90,0]<br>IC 87,0–90,2 |
| 150000 | 92,5 [91,2–93,6]<br>IC 91,1–93,8 | 91,6 [90,6–92,6]<br>IC 90,1–92,9 | 85,9 [84,0–87,2]<br>IC 84,1–87,6 |
| 200000 | 91,6 [90,2–92,6]<br>IC 90,1–92,9 | 91,9 [91,6–92,2]<br>IC 90,4–93,1 | 87,0 [86,0–88,0]<br>IC 85,2–88,6 |
| 250000 | 90,9 [90,0–92,4]<br>IC 89,4–92,3 | 90,9 [90,2–92,0]<br>IC 89,4–92,3 | 88,6 [87,2–89,6]<br>IC 86,9–90,1 |
| 300000 | 92,5 [92,0–93,0]<br>IC 91,0–93,7 | 91,6 [91,0–92,4]<br>IC 90,1–92,9 | 90,0 [88,6–91,6]<br>IC 88,4–91,4 |

## Curvas de treino em blocos de 50 mil passos (%)

Os episódios entram no bloco em que foram concluídos. Cada célula mostra a média simples e a faixa entre as três seeds. As curvas de treino incluem exploração.

![Vitória durante o treino por bloco de 50 mil passos](qlearning-curvas/vitoria-treino.svg)

| Passos (mil) | Q-Learning 300k · immune | Q-Learning 300k · hp_delta | Q-Learning 1M · immune | PPO 300k · immune | DQN 300k · immune |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 0–50 | 75,7 [75,6–75,9] | 75,5 [75,1–75,8] | 73,8 [73,0–74,2] | 85,2 [84,8–85,6] | 76,8 [76,6–76,9] |
| 50–100 | 79,8 [79,8–79,8] | 79,5 [79,1–79,8] | 75,4 [75,0–75,7] | 89,6 [89,1–90,1] | 82,1 [81,9–82,2] |
| 100–150 | 83,2 [82,9–83,5] | 82,7 [82,5–83,0] | 77,1 [76,6–78,1] | 90,5 [89,9–90,9] | 86,0 [85,9–86,3] |
| 150–200 | 85,9 [85,8–86,1] | 85,7 [84,8–86,5] | 77,8 [77,6–78,1] | 90,8 [90,4–91,1] | 89,5 [88,8–89,9] |
| 200–250 | 87,5 [87,3–87,7] | 87,2 [86,8–87,5] | 79,2 [78,8–79,7] | 91,1 [90,9–91,3] | 90,6 [90,5–90,8] |
| 250–300 | 87,7 [86,9–88,5] | 87,1 [86,6–87,8] | 80,7 [80,4–80,9] | 91,1 [91,0–91,3] | 91,0 [91,0–91,0] |
| 300–350 | — | — | 81,2 [81,0–81,6] | — | — |
| 350–400 | — | — | 82,5 [82,0–83,2] | — | — |
| 400–450 | — | — | 83,4 [83,2–83,6] | — | — |
| 450–500 | — | — | 84,0 [83,4–84,6] | — | — |
| 500–550 | — | — | 84,8 [84,7–85,0] | — | — |
| 550–600 | — | — | 86,0 [85,5–86,4] | — | — |
| 600–650 | — | — | 86,9 [86,8–87,1] | — | — |
| 650–700 | — | — | 87,3 [86,6–87,8] | — | — |
| 700–750 | — | — | 87,5 [86,8–88,1] | — | — |
| 750–800 | — | — | 87,6 [87,6–87,7] | — | — |
| 800–850 | — | — | 87,8 [87,7–87,9] | — | — |
| 850–900 | — | — | 87,8 [87,5–88,2] | — | — |
| 900–950 | — | — | 88,1 [87,8–88,4] | — | — |
| 950–1000 | — | — | 88,2 [88,2–88,3] | — | — |

## Execução e artefatos

| Run | Passos | Episódios concluídos | Tempo | Passos/s |
| :-- | :-- | :-- | :-- | :-- |
| qlearning-shaped-300k-immune-s1 | 300000 | 75128 | 0:18:00 | 277,8 |
| qlearning-shaped-300k-immune-s2 | 300000 | 74546 | 0:18:00 | 277,9 |
| qlearning-shaped-300k-immune-s3 | 300000 | 75071 | 0:18:00 | 277,8 |
| qlearning-shaped-300k-s1 | 300000 | 73887 | 0:17:55 | 279,0 |
| qlearning-shaped-300k-s2 | 300000 | 73526 | 0:17:06 | 292,3 |
| qlearning-shaped-300k-s3 | 300000 | 74046 | 0:17:09 | 291,6 |
| qlearning-shaped-1m-immune-s1 | 1000000 | 248268 | 0:52:45 | 316,0 |
| qlearning-shaped-1m-immune-s2 | 1000000 | 247922 | 0:52:45 | 316,0 |
| qlearning-shaped-1m-immune-s3 | 1000000 | 248299 | 0:46:39 | 357,2 |

A janela dos treinos foi de 1:21:46. A avaliação final e a de checkpoints levaram juntas 0:05:32.

Foram verificadas 216 linhas novas e 744 linhas anteriores por chave e por campo. O CSV dos checkpoints contém 90 pontos com 500 partidas cada.

Com `immune`, o bit tabular passa a indicar um evento confirmado de imunidade a Earthquake. Com `hp_delta`, o bit registra que Earthquake já foi usado sem perda líquida de HP. O `config.json` e o `model.json` registram a semântica usada, e o carregador aplica a mesma regra na avaliação e no demo. A tabela mantém a forma 17 × 18 × 3 × 3 × 2 × 4.

`POKEIA_SHOWDOWN_PORT=8001 .venv/bin/python -m pytest -q` retornou `18 passed in 1.50s`. Os testes cobrem os dois significados do bit, o carregamento de checkpoint, o desempate entre ações válidas e a preferência pelo modelo final no último ponto.

## Leitura dos resultados

- **Q-Learning, PPO e DQN.** A 300 mil passos, com recompensa `shaped` e memória `immune`, o tabular venceu 88,8%, 88,6% e 81,0% contra `random`, `maxbp` e `heuristic`. PPO e DQN tiveram médias gerais mais altas nos três confrontos. No recorte Levitate contra `heuristic`, o tabular chegou a 82,3%, igual ao DQN nesse recorte.
- **Eficiência de amostra.** Nos checkpoints contra `random`, a primeira média de pelo menos 90% apareceu a 30 mil passos no DQN (90,5%), a 50 mil no PPO (90,7%) e a 300 mil no tabular (90,0%). Esses são os primeiros pontos medidos que atingiram o limiar. As curvas oscilaram entre pontos e a avaliação de 300 mil usa uma amostra de 500 batalhas por seed, separada da avaliação final de 1.000.
- **Sinal explícito contra Chimecho.** Trocar o bit ruidoso pelo evento de imunidade elevou a vitória de 30,8% para 74,0% contra `maxbp` e de 33,5% para 71,8% contra `heuristic`. A repetição de Earthquake após imunidade caiu de 26,5% para 1,2% e de 24,5% para 1,3% nesses confrontos. Contra `random`, o ganho foi de 82,5% para 86,0% de vitória.
- **Mais treino e escolha de golpes.** A cobertura observada de `immune` subiu de 96,1%–96,5% para 99,0%–99,3% com 1 milhão de passos. Nessa configuração houve zero repetições após imunidade contra Chimecho em 4.931 golpes, e a taxa geral de vitória caiu diante de cada política oponente. Na amostra forçada de Chimecho, o uso médio de Toxic passou de 0,0% para 20,2%, e o de Surf caiu de 64,7% para 44,8%.
- **Estados com Q zero.** Uma única decisão dentre 110.770 consultou uma linha inteiramente zerada (0,0009%). A seed 1 com `hp_delta` escolheu Earthquake pelo desempate em uma batalha contra Gengar com `heuristic`. O golpe escolhido não chegou a ser executado. Nessa amostra, as repetições após imunidade ocorreram em linhas com valores já aprendidos.
