# Fase 4 do DQN

Foram concluídos 12 treinos DQN, com 5,7 milhões de passos e 43.200 batalhas de avaliação. A bateria levou 1h54min12s com até quatro processos na instância isolada da porta 8001. Os resultados do PPO vêm da avaliação da Fase 3.

O DQN treinou contra a política aleatória no mesmo formato 1v1 da Fase 3. A avaliação usa argmax determinístico entre ações válidas, seed 42, 1.000 episódios do pool geral e 200 contra Chimecho para cada par de run e oponente.

## Vitória no pool geral (%)

Cada célula mostra a média simples das três seeds, a faixa observada [mínimo–máximo] e o IC95 de Wilson dos episódios reunidos. O IC mede a proporção combinada de vitórias. A faixa mostra a variação entre as seeds de treino.

| Configuração | Oponente | Geral | Normal | Voador | Levitate |
| :-- | :-- | :-- | :-- | :-- | :-- |
| DQN shaped 300k · immune | random | 91,0 [90,6–91,3]<br>IC 90,0–92,0 | 91,1 [90,5–91,9]<br>IC 89,9–92,2 | 93,2 [90,2–94,8]<br>IC 90,6–95,2 | 82,3 [78,7–85,1]<br>IC 75,1–87,7 |
| DQN shaped 300k · immune | maxbp | 91,0 [90,5–91,2]<br>IC 89,9–91,9 | 90,6 [90,0–91,0]<br>IC 89,3–91,7 | 95,6 [94,8–96,7]<br>IC 93,4–97,2 | 82,3 [80,9–83,0]<br>IC 75,1–87,7 |
| DQN shaped 300k · immune | heuristic | 83,1 [82,9–83,3]<br>IC 81,7–84,4 | 82,1 [82,0–82,2]<br>IC 80,5–83,6 | 88,5 [87,6–89,5]<br>IC 85,2–91,1 | 82,3 [80,9–83,0]<br>IC 75,1–87,7 |
| DQN shaped 300k · hp_delta | random | 91,8 [90,9–92,5]<br>IC 90,8–92,8 | 91,8 [90,9–92,8]<br>IC 90,6–92,8 | 93,9 [91,5–96,1]<br>IC 91,3–95,7 | 85,8 [83,0–89,4]<br>IC 79,1–90,6 |
| DQN shaped 300k · hp_delta | maxbp | 90,1 [89,9–90,5]<br>IC 89,0–91,1 | 89,7 [89,1–90,0]<br>IC 88,4–90,8 | 95,4 [92,8–96,7]<br>IC 93,1–97,0 | 80,1 [78,7–80,9]<br>IC 72,8–85,9 |
| DQN shaped 300k · hp_delta | heuristic | 82,3 [81,3–84,2]<br>IC 80,9–83,6 | 81,8 [80,8–83,2]<br>IC 80,2–83,3 | 87,8 [85,6–89,5]<br>IC 84,5–90,5 | 73,0 [68,1–83,0]<br>IC 65,2–79,7 |
| DQN sparse 300k · immune | random | 92,1 [91,8–92,6]<br>IC 91,1–93,0 | 92,4 [92,0–92,6]<br>IC 91,2–93,4 | 91,9 [90,2–93,5]<br>IC 89,1–94,1 | 88,7 [87,2–91,5]<br>IC 82,4–92,9 |
| DQN sparse 300k · immune | maxbp | 88,4 [87,4–89,2]<br>IC 87,2–89,5 | 88,4 [86,6–90,2]<br>IC 87,1–89,6 | 91,3 [87,6–94,8]<br>IC 88,4–93,5 | 78,7 [76,6–83,0]<br>IC 71,3–84,7 |
| DQN sparse 300k · immune | heuristic | 80,7 [78,4–82,0]<br>IC 79,2–82,1 | 79,8 [77,0–82,0]<br>IC 78,1–81,4 | 86,1 [81,7–90,8]<br>IC 82,6–88,9 | 78,7 [76,6–80,9]<br>IC 71,3–84,7 |
| DQN shaped 1M · immune | random | 91,1 [89,7–92,2]<br>IC 90,0–92,0 | 91,2 [89,8–92,4]<br>IC 90,1–92,3 | 92,2 [91,5–93,5]<br>IC 89,3–94,3 | 84,4 [83,0–85,1]<br>IC 77,5–89,5 |
| DQN shaped 1M · immune | maxbp | 90,0 [89,5–90,6]<br>IC 88,9–91,1 | 90,0 [89,5–90,8]<br>IC 88,7–91,1 | 93,9 [93,5–94,1]<br>IC 91,3–95,7 | 78,7 [76,6–83,0]<br>IC 71,3–84,7 |
| DQN shaped 1M · immune | heuristic | 82,1 [81,5–82,8]<br>IC 80,7–83,4 | 81,5 [80,5–82,8]<br>IC 79,9–83,0 | 85,6 [85,6–85,6]<br>IC 82,1–88,5 | 79,4 [74,5–85,1]<br>IC 72,0–85,3 |
| PPO shaped 300k · immune | random | 91,8 [91,7–92,0]<br>IC 90,8–92,8 | 92,0 [91,9–92,1]<br>IC 90,8–93,0 | 93,7 [92,8–94,8]<br>IC 91,1–95,6 | 83,7 [80,9–85,1]<br>IC 76,7–88,9 |
| PPO shaped 300k · immune | maxbp | 90,4 [90,0–91,0]<br>IC 89,3–91,4 | 90,1 [89,5–91,1]<br>IC 88,9–91,3 | 95,0 [94,8–95,4]<br>IC 92,6–96,6 | 80,1 [76,6–83,0]<br>IC 72,8–85,9 |
| PPO shaped 300k · immune | heuristic | 82,8 [82,3–83,3]<br>IC 81,4–84,1 | 82,1 [81,6–82,4]<br>IC 80,5–83,6 | 87,6 [86,9–88,2]<br>IC 84,2–90,3 | 80,1 [76,6–83,0]<br>IC 72,8–85,9 |

## Chimecho e memória de Earthquake (%)

O denominador conta os golpes executados depois da condição indicada. A taxa é a média das seeds com exposição, com mínimo e máximo entre elas. As frações mostram os totais reunidos. Um travessão indica ausência de exposição.

| Configuração | Oponente | Vitória vs Chimecho | EQ após imunidade de Chimecho | EQ após zero dano em Chimecho | EQ após imunidade · Levitate no pool |
| :-- | :-- | :-- | :-- | :-- | :-- |
| DQN shaped 300k · immune | random | 89,3 [88,5–90,5]<br>IC 86,6–91,6 | 3,8 [0,0–10,9]<br>100/2611 | 2,5 [0,0–6,8]<br>62/2572 | 2,2 [0,0–4,7]<br>4/177 |
| DQN shaped 300k · immune | maxbp | 84,0 [83,0–85,5]<br>IC 80,9–86,7 | 0,0 [0,0–0,0]<br>0/1633 | 0,0 [0,0–0,0]<br>0/1633 | 0,0 [0,0–0,0]<br>0/101 |
| DQN shaped 300k · immune | heuristic | 82,5 [82,0–83,0]<br>IC 79,3–85,3 | 0,0 [0,0–0,0]<br>0/1630 | 0,0 [0,0–0,0]<br>0/1630 | 0,0 [0,0–0,0]<br>0/88 |
| DQN shaped 300k · hp_delta | random | 91,3 [87,0–94,0]<br>IC 88,8–93,3 | 1,8 [0,6–2,9]<br>51/2848 | 1,4 [0,6–2,1]<br>39/2821 | 13,2 [2,9–18,7]<br>37/260 |
| DQN shaped 300k · hp_delta | maxbp | 78,0 [75,0–80,0]<br>IC 74,5–81,1 | 0,0 [0,0–0,0]<br>0/1712 | 0,0 [0,0–0,0]<br>0/1712 | 19,1 [4,2–31,2]<br>51/217 |
| DQN shaped 300k · hp_delta | heuristic | 77,7 [74,5–81,5]<br>IC 74,2–80,8 | 0,0 [0,0–0,0]<br>0/1716 | 0,0 [0,0–0,0]<br>0/1716 | 14,3 [0,0–35,2]<br>24/168 |
| DQN sparse 300k · immune | random | 89,3 [88,0–92,0]<br>IC 86,6–91,6 | 0,1 [0,0–0,4]<br>2/2422 | 0,1 [0,0–0,3]<br>1/2270 | 3,8 [0,0–11,5]<br>3/148 |
| DQN sparse 300k · immune | maxbp | 84,3 [83,5–86,0]<br>IC 81,2–87,0 | 0,0 [0,0–0,0]<br>0/1147 | 0,0 [0,0–0,0]<br>0/1147 | 16,1 [0,0–48,4]<br>15/109 |
| DQN sparse 300k · immune | heuristic | 85,2 [84,5–86,5]<br>IC 82,1–87,8 | 0,0 [0,0–0,0]<br>0/1168 | 0,0 [0,0–0,0]<br>0/1168 | 2,8 [0,0–8,3]<br>1/73 |
| DQN shaped 1M · immune | random | 91,2 [90,0–92,5]<br>IC 88,6–93,2 | 2,2 [0,0–4,5]<br>61/2605 | 2,2 [0,0–4,5]<br>59/2603 | 8,8 [4,4–14,3]<br>19/194 |
| DQN shaped 1M · immune | maxbp | 81,7 [79,5–83,0]<br>IC 78,4–84,6 | 0,0 [0,0–0,0]<br>0/1604 | 0,0 [0,0–0,0]<br>0/1604 | 4,5 [0,0–13,5]<br>5/117 |
| DQN shaped 1M · immune | heuristic | 82,3 [81,0–84,0]<br>IC 79,1–85,2 | 0,0 [0,0–0,0]<br>0/1611 | 0,0 [0,0–0,0]<br>0/1611 | 1,0 [0,0–2,9]<br>1/109 |
| PPO shaped 300k · immune | random | 90,7 [87,0–92,5]<br>IC 88,1–92,7 | 0,0 [0,0–0,0]<br>0/2586 | 0,0 [0,0–0,0]<br>0/2586 | 0,0 [0,0–0,0]<br>0/184 |
| PPO shaped 300k · immune | maxbp | 83,0 [79,0–88,0]<br>IC 79,8–85,8 | 0,0 [0,0–0,0]<br>0/1599 | 0,0 [0,0–0,0]<br>0/1599 | 0,0 [0,0–0,0]<br>0/133 |
| PPO shaped 300k · immune | heuristic | 83,2 [81,5–85,0]<br>IC 80,0–85,9 | 0,0 [0,0–0,0]<br>0/1622 | 0,0 [0,0–0,0]<br>0/1622 | 1,0 [0,0–2,9]<br>1/122 |

## Curvas de vitória no treino (%)

Cada bloco cobre 50 mil passos e conta episódios concluídos dentro do intervalo. Cada célula mostra a média simples das taxas das três seeds e a faixa [mínimo–máximo]. O treino inclui exploração e usa a política aleatória como oponente.

![Curvas de vitória no treino por bloco de 50 mil passos](dqn-curvas/vitoria-treino.svg)

| Passos (mil) | DQN shaped 300k · immune | DQN shaped 300k · hp_delta | DQN sparse 300k · immune | DQN shaped 1M · immune | PPO shaped 300k · immune |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 0–50 | 76,8 [76,6–76,9] | 76,2 [76,1–76,5] | 76,2 [75,6–76,5] | 74,4 [73,8–74,9] | 85,2 [84,8–85,6] |
| 50–100 | 82,1 [81,9–82,2] | 82,1 [82,0–82,2] | 81,4 [81,2–81,8] | 76,3 [76,1–76,4] | 89,6 [89,1–90,1] |
| 100–150 | 86,0 [85,9–86,3] | 85,8 [85,6–85,9] | 85,7 [84,8–86,4] | 78,0 [77,7–78,2] | 90,5 [89,9–90,9] |
| 150–200 | 89,5 [88,8–89,9] | 89,4 [89,2–89,7] | 89,3 [88,9–89,5] | 80,1 [79,8–80,4] | 90,8 [90,4–91,1] |
| 200–250 | 90,6 [90,5–90,8] | 90,4 [89,9–90,8] | 90,3 [89,9–90,6] | 81,5 [81,3–81,8] | 91,1 [90,9–91,3] |
| 250–300 | 91,0 [91,0–91,0] | 90,6 [90,3–90,9] | 90,4 [90,3–90,4] | 83,1 [82,5–83,5] | 91,1 [91,0–91,3] |
| 300–350 | — | — | — | 84,4 [84,3–84,6] | — |
| 350–400 | — | — | — | 85,5 [85,4–85,6] | — |
| 400–450 | — | — | — | 87,0 [86,7–87,2] | — |
| 450–500 | — | — | — | 87,3 [87,0–87,4] | — |
| 500–550 | — | — | — | 88,7 [88,4–89,1] | — |
| 550–600 | — | — | — | 89,6 [89,4–90,1] | — |
| 600–650 | — | — | — | 90,4 [90,3–90,7] | — |
| 650–700 | — | — | — | 90,8 [90,5–91,2] | — |
| 700–750 | — | — | — | 90,9 [90,6–91,2] | — |
| 750–800 | — | — | — | 90,9 [90,6–91,0] | — |
| 800–850 | — | — | — | 90,8 [90,7–90,8] | — |
| 850–900 | — | — | — | 91,1 [91,0–91,3] | — |
| 900–950 | — | — | — | 90,9 [90,6–91,1] | — |
| 950–1000 | — | — | — | 90,6 [90,4–90,8] | — |

## Ações inválidas e tempo por run

O DQN do SB3 seleciona ações sem máscara no treino. Quando o índice escolhido está indisponível e há golpes válidos, o ambiente sorteia um deles uniformemente, registra a substituição e aplica a recompensa da batalha. O replay buffer do SB3 mantém o índice que a política propôs. Em um turno sem nenhum dos quatro golpes disponíveis, o poke-env resolve a ação forçada e a máscara aceita todos os índices. A coluna de inválidas soma o CSV de episódios concluídos, e a taxa divide esse total pelos passos de treino.

| Run | Passos | Episódios | Inválidas | Inválidas/passos | Tempo | Passos/s |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| dqn-shaped-300k-immune-s1 | 300000 | 78832 | 1715 | 0,6% | 0:18:57 | 263,9 |
| dqn-shaped-300k-immune-s2 | 300000 | 78324 | 2010 | 0,7% | 0:18:54 | 264,4 |
| dqn-shaped-300k-immune-s3 | 300000 | 79026 | 1946 | 0,6% | 0:19:04 | 262,2 |
| dqn-shaped-300k-s1 | 300000 | 78103 | 1961 | 0,7% | 0:18:52 | 265,1 |
| dqn-shaped-300k-s2 | 300000 | 76942 | 1828 | 0,6% | 0:24:53 | 200,9 |
| dqn-shaped-300k-s3 | 300000 | 78209 | 1978 | 0,7% | 0:24:54 | 200,8 |
| dqn-sparse-300k-immune-s1 | 300000 | 75328 | 2359 | 0,8% | 0:24:46 | 201,9 |
| dqn-sparse-300k-immune-s2 | 300000 | 73901 | 2537 | 0,8% | 0:24:43 | 202,2 |
| dqn-sparse-300k-immune-s3 | 300000 | 75106 | 2224 | 0,7% | 0:22:52 | 218,7 |
| dqn-shaped-1m-immune-s1 | 1000000 | 268298 | 5361 | 0,5% | 1:07:22 | 247,4 |
| dqn-shaped-1m-immune-s2 | 1000000 | 264354 | 6043 | 0,6% | 1:07:10 | 248,1 |
| dqn-shaped-1m-immune-s3 | 1000000 | 267271 | 5322 | 0,5% | 1:07:05 | 248,4 |

## Decisão de ajuste

A configuração principal fez 91,0% contra `random` e passou o limiar de 88% previsto para o ajuste. A bateria usou os hiperparâmetros padrão.

## Leitura dos resultados

- **DQN e PPO a 300 mil passos.** Com `shaped` e `immune`, o DQN atingiu 91,0%, 91,0% e 83,1% de vitória geral contra `random`, `maxbp` e `heuristic`. O PPO atingiu 91,8%, 90,4% e 82,8%. Os intervalos de Wilson se sobrepõem nos três confrontos.
- **Memória de imunidade.** Contra Chimecho controlado por `random`, o DQN `hp_delta` repetiu Earthquake após imunidade em 1,8% dos golpes, ante 42,9% no PPO base da Fase 3. No grupo Levitate do pool, a flag explícita reduziu as taxas do DQN de 13,2%, 19,1% e 14,3% para 2,2%, 0,0% e 0,0%, na ordem dos três oponentes. Contra Chimecho controlado por `random`, o DQN principal teve 100 repetições em 2.611 golpes após imunidade. A seed 3 concentrou 94 delas, em 865 golpes. O PPO com `immune` teve zero repetições em 5.807 golpes contra Chimecho nas três políticas oponentes.
- **`sparse` e `shaped`.** Com `immune` a 300 mil passos, `sparse` ficou 1,1 ponto percentual à frente contra `random`. A recompensa `shaped` ficou 2,6 pontos à frente contra `maxbp` e 2,4 contra `heuristic`. A vantagem dependeu do oponente.
- **Eficiência de amostra.** Aumentar o orçamento de 300 mil para 1 milhão manteve praticamente a mesma vitória geral contra `random` e reduziu cerca de um ponto percentual contra `maxbp` e `heuristic`. O DQN já estava próximo do PPO a 300 mil no protocolo determinístico. Na curva de treino, a exploração do DQN decai ao longo dos primeiros 65% do orçamento, até 195 mil passos no run curto e 650 mil no longo. Essa diferença também afeta as vitórias observadas durante o treino.
- **Uso de golpes.** No DQN principal, Earthquake respondeu por 66,8% dos golpes em confrontos normais e 0,4% contra Voadores, em média entre seeds e políticas oponentes. Ice Beam foi o mais usado contra Voadores (51,0%) e Surf contra Levitate (52,4%). O padrão mais concentrado de repetição apareceu na seed 3 contra Chimecho com `random`.

## Verificação

`POKEIA_SHOWDOWN_PORT=8001 .venv/bin/python -m pytest -q` retornou `13 passed in 1.64s`. As 288 linhas novas do resumo foram conferidas contra os 72 CSVs de avaliação. As 456 linhas anteriores foram comparadas por chave e por campo e permaneceram idênticas.
