# Experimento 3v3 · avaliação de MaskablePPO

Em Gen 3 Custom Game, Swampert, Charizard e Venusaur enfrentaram times de três sets do pool. A usa recompensa shaped com identidade, B usa sparse com identidade e C usa shaped com tipos. Os três treinaram contra oponente aleatório com memória de imunidade. Na avaliação, o PPO escolheu ações sem exploração, com máscara. Os três baselines jogaram com o mesmo time do agente. As médias dão o mesmo peso a cada seed, e ± indica desvio-padrão amostral entre seeds, em pontos percentuais para taxas. Contagens somam as seeds. Um traço indica denominador ausente. A avaliação final usou 1.000 batalhas por run e oponente, e a curva de checkpoints usou 500 batalhas por ponto e oponente, ambas com seed 42. A porta de teste foi 8001.

## Vitória final (%)

O IC95 de Wilson entre colchetes usa as batalhas agregadas em cada célula. É descritivo porque as seeds compartilham a sequência de times, e o desvio entre seeds representa a variação entre políticas treinadas. Os IC95 de cada run estão em [summary.csv](summary.csv).

| Configuração | Seeds | Aleatório | Max BP | Heurístico |
| --- | --- | --- | --- | --- |
| A · shaped + identidade | 3 | 97,3 ± 0,2 [96,6–97,8] | 93,9 ± 0,7 [93,0–94,7] | 81,0 ± 1,0 [79,5–82,3] |
| B · sparse + identidade | 3 | 97,4 ± 0,2 [96,8–97,9] | 93,8 ± 2,9 [92,8–94,6] | 79,3 ± 4,8 [77,8–80,7] |
| C · shaped, só tipos | 3 | 97,3 ± 0,9 [96,7–97,9] | 94,3 ± 1,1 [93,4–95,1] | 81,5 ± 1,1 [80,0–82,8] |
| Baseline random | 1 | 78,3 [75,6–80,7] | 57,4 [54,3–60,4] | 34,4 [31,5–37,4] |
| Baseline Max BP | 1 | 75,6 [72,8–78,2] | 56,5 [53,4–59,5] | 29,1 [26,4–32,0] |
| Baseline heurística | 1 | 96,0 [94,6–97,0] | 94,3 [92,7–95,6] | 80,5 [77,9–82,8] |

## Checkpoints sem exploração (%)

O alvo de 75.000 passos corresponde ao checkpoint gravado em 70.000, eleito no empate de distância com 80.000. As linhas mostram os passos efetivamente avaliados.

| Passos | A × Aleatório | B × Aleatório | C × Aleatório | A × Heurístico | B × Heurístico | C × Heurístico |
| --- | --- | --- | --- | --- | --- | --- |
| 10.000 | 89,3 ± 3,9 | 89,7 ± 2,3 | 88,1 ± 4,8 | 53,6 ± 15,4 | 54,5 ± 16,7 | 50,5 ± 12,6 |
| 20.000 | 91,8 ± 1,4 | 93,1 ± 0,3 | 92,5 ± 2,1 | 65,1 ± 2,9 | 60,9 ± 7,0 | 62,7 ± 1,4 |
| 30.000 | 92,7 ± 1,4 | 92,8 ± 1,9 | 92,9 ± 1,5 | 65,3 ± 1,4 | 60,5 ± 2,7 | 64,2 ± 1,7 |
| 50.000 | 95,5 ± 1,1 | 94,4 ± 0,2 | 94,6 ± 1,4 | 70,9 ± 1,6 | 64,5 ± 6,0 | 68,3 ± 4,8 |
| 70.000 (alvo 75.000) | 96,1 ± 1,3 | 95,1 ± 0,9 | 96,3 ± 1,2 | 73,6 ± 0,6 | 65,9 ± 1,7 | 72,5 ± 3,7 |
| 100.000 | 96,5 ± 0,3 | 96,9 ± 1,1 | 96,5 ± 0,8 | 76,2 ± 1,0 | 70,2 ± 0,3 | 75,7 ± 0,4 |
| 150.000 | 96,6 ± 0,9 | 96,6 ± 0,2 | 97,3 ± 0,6 | 76,3 ± 1,3 | 75,1 ± 5,2 | 75,7 ± 2,8 |
| 200.000 | 96,7 ± 0,8 | 97,4 ± 0,7 | 96,8 ± 0,7 | 79,7 ± 1,8 | 74,1 ± 4,0 | 76,9 ± 0,2 |
| 250.000 | 97,4 ± 0,6 | 98,7 ± 0,4 | 97,3 ± 0,3 | 79,5 ± 1,0 | 77,5 ± 3,9 | 81,3 ± 0,7 |
| 300.000 | 97,5 ± 1,1 | 97,9 ± 0,5 | 97,3 ± 0,8 | 80,6 ± 0,9 | 79,6 ± 6,2 | 79,4 ± 2,3 |

## Trocas e contexto (%)

O denominador geral é toda decisão não forçada, inclusive quando uma troca está indisponível. As taxas condicionais usam casos com a régua calculável. Fraqueza de tipo significa que pelo menos um tipo do oponente atinge os tipos fixos do ativo com multiplicador de 2× ou mais na tabela Gen 3. A fração de reserva melhor é **aproximada** entre trocas com o destino conhecido. Aplicamos `_estimate_matchup` aos tipos e à velocidade base, com o HP mostrado do oponente e o último HP do reserva enquanto esteve ativo, ou 100% quando sua estreia ainda estava pendente. Alterações de HP entre a última decisão e a saída não aparecem no CSV. O matchup do ativo já consta no log.

| Configuração | Oponente | Régua | Troca geral | N com desv. | N sem desv. | P(troca ∣ desv.) | P(troca ∣ sem desv.) | Trocas em desv. | Reserva melhor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A · shaped + identidade | Aleatório | Matchup < −2 | 4,4 ± 0,4 | 1.793 | 30.175 | 31,8 ± 11,5 | 2,9 ± 0,7 | 38,8 ± 10,7 | 90,5 ± 2,1 |
| A · shaped + identidade | Max BP | Matchup < −2 | 3,5 ± 0,1 | 1.327 | 23.365 | 36,3 ± 16,0 | 1,7 ± 0,6 | 53,3 ± 17,3 | 93,8 ± 3,0 |
| A · shaped + identidade | Heurístico | Matchup < −2 | 2,9 ± 0,3 | 1.495 | 23.984 | 33,1 ± 14,4 | 1,1 ± 0,4 | 63,2 ± 16,6 | 91,8 ± 2,9 |
| B · sparse + identidade | Aleatório | Matchup < −2 | 3,9 ± 1,5 | 1.796 | 30.576 | 30,9 ± 6,2 | 2,4 ± 1,4 | 47,2 ± 15,7 | 87,1 ± 9,1 |
| B · sparse + identidade | Max BP | Matchup < −2 | 4,5 ± 2,3 | 1.504 | 24.066 | 30,2 ± 12,1 | 3,0 ± 2,0 | 43,4 ± 17,1 | 88,6 ± 9,6 |
| B · sparse + identidade | Heurístico | Matchup < −2 | 4,1 ± 2,1 | 1.584 | 24.486 | 31,2 ± 11,1 | 2,3 ± 1,7 | 52,6 ± 19,3 | 89,2 ± 9,3 |
| C · shaped, só tipos | Aleatório | Matchup < −2 | 4,6 ± 0,6 | 1.597 | 31.763 | 42,3 ± 1,4 | 2,7 ± 0,8 | 44,8 ± 9,4 | 89,6 ± 2,5 |
| C · shaped, só tipos | Max BP | Matchup < −2 | 3,4 ± 0,5 | 1.187 | 23.735 | 49,7 ± 4,3 | 1,1 ± 0,4 | 69,6 ± 8,5 | 95,1 ± 5,8 |
| C · shaped, só tipos | Heurístico | Matchup < −2 | 3,2 ± 0,4 | 1.399 | 24.364 | 46,2 ± 3,0 | 0,7 ± 0,3 | 78,6 ± 6,9 | 93,9 ± 7,3 |
| Baseline random | Aleatório | Matchup < −2 | 24,6 | 1.244 | 27.122 | 29,2 | 24,4 | 5,2 | 49,1 |
| Baseline random | Max BP | Matchup < −2 | 21,4 | 939 | 16.864 | 23,5 | 21,3 | 5,8 | 51,0 |
| Baseline random | Heurístico | Matchup < −2 | 21,2 | 690 | 14.371 | 24,2 | 21,1 | 5,2 | 52,9 |
| Baseline Max BP | Aleatório | Matchup < −2 | 0,0 | 1.550 | 16.790 | 0,0 | 0,0 | 0,0 | 75,0 |
| Baseline Max BP | Max BP | Matchup < −2 | 0,1 | 995 | 12.870 | 0,0 | 0,1 | 0,0 | 100,0 |
| Baseline Max BP | Heurístico | Matchup < −2 | 0,1 | 700 | 10.922 | 0,1 | 0,1 | 6,2 | 93,8 |
| Baseline heurística | Aleatório | Matchup < −2 | 2,9 | 346 | 10.700 | 83,8 | 0,2 | 91,8 | 98,1 |
| Baseline heurística | Max BP | Matchup < −2 | 2,8 | 253 | 8.228 | 92,1 | 0,0 | 99,1 | 100,0 |
| Baseline heurística | Heurístico | Matchup < −2 | 3,5 | 344 | 8.019 | 85,8 | 0,0 | 99,7 | 99,7 |
| A · shaped + identidade | Aleatório | Fraqueza de tipo | 4,4 ± 0,4 | 4.361 | 27.607 | 13,8 ± 3,1 | 3,0 ± 0,8 | 42,7 ± 10,5 | 90,5 ± 2,1 |
| A · shaped + identidade | Max BP | Fraqueza de tipo | 3,5 ± 0,1 | 3.232 | 21.460 | 16,2 ± 5,2 | 1,6 ± 0,7 | 60,7 ± 18,3 | 93,8 ± 3,0 |
| A · shaped + identidade | Heurístico | Fraqueza de tipo | 2,9 ± 0,3 | 3.840 | 21.639 | 13,0 ± 4,7 | 1,1 ± 0,4 | 65,7 ± 15,9 | 91,8 ± 2,9 |
| B · sparse + identidade | Aleatório | Fraqueza de tipo | 3,9 ± 1,5 | 4.285 | 28.087 | 13,2 ± 1,4 | 2,5 ± 1,6 | 48,5 ± 15,7 | 87,1 ± 9,1 |
| B · sparse + identidade | Max BP | Fraqueza de tipo | 4,5 ± 2,3 | 3.547 | 22.023 | 13,1 ± 4,0 | 3,1 ± 2,1 | 45,7 ± 16,3 | 88,6 ± 9,6 |
| B · sparse + identidade | Heurístico | Fraqueza de tipo | 4,1 ± 2,1 | 4.091 | 21.979 | 12,5 ± 4,0 | 2,5 ± 1,8 | 54,6 ± 19,3 | 89,2 ± 9,3 |
| C · shaped, só tipos | Aleatório | Fraqueza de tipo | 4,6 ± 0,6 | 4.532 | 28.828 | 15,6 ± 1,9 | 2,9 ± 0,8 | 46,4 ± 8,7 | 89,6 ± 2,5 |
| C · shaped, só tipos | Max BP | Fraqueza de tipo | 3,4 ± 0,5 | 3.147 | 21.775 | 18,8 ± 1,3 | 1,2 ± 0,5 | 70,0 ± 8,4 | 95,1 ± 5,8 |
| C · shaped, só tipos | Heurístico | Fraqueza de tipo | 3,2 ± 0,4 | 3.777 | 21.986 | 17,1 ± 1,0 | 0,8 ± 0,3 | 78,7 ± 6,8 | 93,9 ± 7,3 |
| Baseline random | Aleatório | Fraqueza de tipo | 24,6 | 6.452 | 21.914 | 23,9 | 24,8 | 22,1 | 49,1 |
| Baseline random | Max BP | Fraqueza de tipo | 21,4 | 3.780 | 14.023 | 19,3 | 22,0 | 19,1 | 51,0 |
| Baseline random | Heurístico | Fraqueza de tipo | 21,2 | 2.946 | 12.115 | 20,0 | 21,5 | 18,4 | 52,9 |
| Baseline Max BP | Aleatório | Fraqueza de tipo | 0,0 | 4.092 | 14.248 | 0,0 | 0,0 | 0,0 | 75,0 |
| Baseline Max BP | Max BP | Fraqueza de tipo | 0,1 | 2.654 | 11.211 | 0,3 | 0,0 | 87,5 | 100,0 |
| Baseline Max BP | Heurístico | Fraqueza de tipo | 0,1 | 2.468 | 9.154 | 0,6 | 0,0 | 93,8 | 93,8 |
| Baseline heurística | Aleatório | Fraqueza de tipo | 2,9 | 1.164 | 9.882 | 24,9 | 0,3 | 91,8 | 98,1 |
| Baseline heurística | Max BP | Fraqueza de tipo | 2,8 | 884 | 7.597 | 26,4 | 0,0 | 99,1 | 100,0 |
| Baseline heurística | Heurístico | Fraqueza de tipo | 3,5 | 1.093 | 7.270 | 27,0 | 0,0 | 99,7 | 99,7 |

## Casos nomeados (%)

As ações usam ordens enviadas. A distribuição inclui todos os golpes e destinos observados.

| Caso | Configuração | Oponente | Decisões | P(troca) | Distribuição de ações |
| --- | --- | --- | --- | --- | --- |
| Swampert × Grama | A · shaped + identidade | Aleatório | 1.326 | 45,5 ± 20,3 | Earthquake 8,3 ± 3,5 · Surf 12,3 ± 11,3 · Ice Beam 33,8 ± 34,2 · Toxic 0,1 ± 0,1 · → Charizard 41,5 ± 19,0 · → Venusaur 4,0 ± 1,3 |
| Swampert × Grama | A · shaped + identidade | Max BP | 963 | 51,4 ± 24,7 | Earthquake 12,5 ± 5,8 · Surf 7,3 ± 6,6 · Ice Beam 28,8 ± 36,0 · → Charizard 48,3 ± 24,4 · → Venusaur 3,1 ± 2,2 |
| Swampert × Grama | A · shaped + identidade | Heurístico | 1.000 | 49,9 ± 22,4 | Earthquake 8,3 ± 3,2 · Surf 9,6 ± 8,6 · Ice Beam 32,1 ± 33,8 · → Charizard 46,7 ± 23,4 · → Venusaur 3,2 ± 1,9 |
| Swampert × Grama | B · sparse + identidade | Aleatório | 1.227 | 47,9 ± 17,7 | Earthquake 16,2 ± 6,5 · Surf 0,8 ± 0,7 · Ice Beam 34,1 ± 23,7 · Toxic 1,1 ± 1,3 · → Charizard 46,6 ± 17,9 · → Venusaur 1,2 ± 2,0 |
| Swampert × Grama | B · sparse + identidade | Max BP | 939 | 50,8 ± 24,3 | Earthquake 14,2 ± 5,4 · Surf 0,1 ± 0,1 · Ice Beam 33,3 ± 30,1 · Toxic 1,6 ± 2,5 · → Charizard 49,1 ± 23,9 · → Venusaur 1,6 ± 2,8 |
| Swampert × Grama | B · sparse + identidade | Heurístico | 960 | 53,8 ± 24,9 | Earthquake 9,4 ± 1,7 · Surf 0,1 ± 0,2 · Ice Beam 35,2 ± 25,7 · Toxic 1,5 ± 2,3 · → Charizard 52,5 ± 24,8 · → Venusaur 1,3 ± 2,2 |
| Swampert × Grama | C · shaped, só tipos | Aleatório | 1.025 | 66,0 ± 3,3 | Earthquake 4,4 ± 4,3 · Surf 15,6 ± 12,1 · Ice Beam 13,8 ± 13,6 · Toxic 0,2 ± 0,4 · → Charizard 60,4 ± 3,8 · → Venusaur 5,5 ± 0,6 |
| Swampert × Grama | C · shaped, só tipos | Max BP | 733 | 81,1 ± 11,8 | Earthquake 4,8 ± 6,6 · Surf 9,2 ± 8,5 · Ice Beam 4,7 ± 7,1 · Toxic 0,1 ± 0,2 · → Charizard 76,7 ± 9,7 · → Venusaur 4,4 ± 2,0 |
| Swampert × Grama | C · shaped, só tipos | Heurístico | 869 | 74,4 ± 4,7 | Earthquake 3,7 ± 4,8 · Surf 12,4 ± 9,3 · Ice Beam 9,5 ± 10,6 · → Charizard 70,1 ± 3,2 · → Venusaur 4,3 ± 1,7 |
| Swampert × Grama | Baseline random | Aleatório | 875 | 30,3 | Earthquake 18,9 · Surf 16,9 · Ice Beam 17,1 · Toxic 16,8 · → Charizard 14,6 · → Venusaur 15,7 |
| Swampert × Grama | Baseline random | Max BP | 634 | 25,1 | Earthquake 21,9 · Surf 18,0 · Ice Beam 18,6 · Toxic 16,4 · → Charizard 12,1 · → Venusaur 12,9 |
| Swampert × Grama | Baseline random | Heurístico | 539 | 23,9 | Earthquake 17,6 · Surf 19,9 · Ice Beam 18,4 · Toxic 20,2 · → Charizard 12,1 · → Venusaur 11,9 |
| Swampert × Grama | Baseline Max BP | Aleatório | 1.408 | 0,0 | Earthquake 90,7 · Surf 9,1 · Ice Beam 0,2 |
| Swampert × Grama | Baseline Max BP | Max BP | 791 | 0,0 | Earthquake 97,1 · Surf 2,8 · Ice Beam 0,1 |
| Swampert × Grama | Baseline Max BP | Heurístico | 598 | 0,2 | Earthquake 98,3 · Surf 1,5 · → Charizard 0,2 |
| Swampert × Grama | Baseline heurística | Aleatório | 274 | 93,4 | Earthquake 3,6 · Ice Beam 2,9 · → Charizard 79,9 · → Venusaur 13,5 |
| Swampert × Grama | Baseline heurística | Max BP | 205 | 99,0 | Earthquake 1,0 · → Charizard 87,3 · → Venusaur 11,7 |
| Swampert × Grama | Baseline heurística | Heurístico | 244 | 95,9 | Earthquake 1,2 · Ice Beam 2,9 · → Charizard 82,4 · → Venusaur 13,5 |
| Charizard × Água/Pedra/Elétrico | A · shaped + identidade | Aleatório | 1.777 | 0,0 ± 0,0 | Flamethrower 100,0 ± 0,0 |
| Charizard × Água/Pedra/Elétrico | A · shaped + identidade | Max BP | 1.188 | 0,0 ± 0,0 | Flamethrower 100,0 ± 0,0 |
| Charizard × Água/Pedra/Elétrico | A · shaped + identidade | Heurístico | 1.411 | 0,0 ± 0,0 | Flamethrower 100,0 ± 0,0 |
| Charizard × Água/Pedra/Elétrico | B · sparse + identidade | Aleatório | 2.022 | 0,0 ± 0,0 | Flamethrower 98,3 ± 2,3 · Dragon Claw 1,7 ± 2,3 |
| Charizard × Água/Pedra/Elétrico | B · sparse + identidade | Max BP | 1.422 | 0,0 ± 0,0 | Flamethrower 98,3 ± 1,5 · Dragon Claw 1,7 ± 1,5 |
| Charizard × Água/Pedra/Elétrico | B · sparse + identidade | Heurístico | 1.641 | 0,0 ± 0,0 | Flamethrower 95,4 ± 6,0 · Dragon Claw 3,9 ± 4,9 · Aerial Ace 0,7 ± 1,2 |
| Charizard × Água/Pedra/Elétrico | C · shaped, só tipos | Aleatório | 1.998 | 0,1 ± 0,1 | Flamethrower 99,0 ± 1,3 · Dragon Claw 0,9 ± 1,3 · → Venusaur 0,1 ± 0,1 |
| Charizard × Água/Pedra/Elétrico | C · shaped, só tipos | Max BP | 1.262 | 0,0 ± 0,0 | Flamethrower 99,0 ± 1,4 · Dragon Claw 1,0 ± 1,4 |
| Charizard × Água/Pedra/Elétrico | C · shaped, só tipos | Heurístico | 1.487 | 0,0 ± 0,0 | Flamethrower 98,3 ± 2,9 · Dragon Claw 1,7 ± 2,9 |
| Charizard × Água/Pedra/Elétrico | Baseline random | Aleatório | 1.622 | 26,9 | Earthquake 18,6 · Flamethrower 19,2 · Dragon Claw 17,3 · Aerial Ace 17,9 · → Swampert 12,7 · → Venusaur 14,2 |
| Charizard × Água/Pedra/Elétrico | Baseline random | Max BP | 924 | 21,3 | Earthquake 17,6 · Flamethrower 19,6 · Dragon Claw 21,0 · Aerial Ace 20,5 · → Swampert 9,5 · → Venusaur 11,8 |
| Charizard × Água/Pedra/Elétrico | Baseline random | Heurístico | 684 | 23,7 | Earthquake 20,0 · Flamethrower 20,0 · Dragon Claw 20,0 · Aerial Ace 16,2 · → Swampert 11,0 · → Venusaur 12,7 |
| Charizard × Água/Pedra/Elétrico | Baseline Max BP | Aleatório | 455 | 0,0 | Earthquake 95,8 · Flamethrower 4,2 |
| Charizard × Água/Pedra/Elétrico | Baseline Max BP | Max BP | 554 | 0,0 | Earthquake 89,9 · Flamethrower 10,1 |
| Charizard × Água/Pedra/Elétrico | Baseline Max BP | Heurístico | 446 | 0,0 | Earthquake 97,1 · Flamethrower 2,9 |
| Charizard × Água/Pedra/Elétrico | Baseline heurística | Aleatório | 468 | 7,3 | Earthquake 41,5 · Flamethrower 10,3 · Dragon Claw 21,4 · Aerial Ace 19,7 · → Swampert 3,4 · → Venusaur 3,8 |
| Charizard × Água/Pedra/Elétrico | Baseline heurística | Max BP | 346 | 8,7 | Earthquake 48,3 · Flamethrower 6,4 · Dragon Claw 19,1 · Aerial Ace 17,6 · → Swampert 2,6 · → Venusaur 6,1 |
| Charizard × Água/Pedra/Elétrico | Baseline heurística | Heurístico | 423 | 14,4 | Earthquake 51,8 · Flamethrower 6,9 · Dragon Claw 13,5 · Aerial Ace 13,5 · → Swampert 5,2 · → Venusaur 9,2 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | A · shaped + identidade | Aleatório | 1.258 | 4,4 ± 1,2 | Giga Drain 47,1 ± 3,2 · Sludge Bomb 37,2 ± 8,7 · Sleep Powder 10,0 ± 7,9 · Synthesis 1,3 ± 1,5 · → Swampert 0,7 ± 0,8 · → Charizard 3,7 ± 1,2 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | A · shaped + identidade | Max BP | 1.081 | 6,0 ± 4,9 | Giga Drain 55,6 ± 6,4 · Sludge Bomb 36,0 ± 5,7 · Sleep Powder 1,5 ± 1,0 · Synthesis 0,8 ± 1,4 · → Charizard 6,0 ± 4,9 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | A · shaped + identidade | Heurístico | 1.429 | 1,3 ± 1,0 | Giga Drain 62,0 ± 7,1 · Sludge Bomb 35,4 ± 6,7 · Sleep Powder 0,7 ± 0,4 · Synthesis 0,6 ± 1,0 · → Charizard 1,3 ± 1,0 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | B · sparse + identidade | Aleatório | 1.036 | 1,6 ± 0,5 | Giga Drain 27,3 ± 23,1 · Sludge Bomb 68,6 ± 22,9 · Sleep Powder 2,5 ± 2,3 · → Charizard 1,6 ± 0,5 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | B · sparse + identidade | Max BP | 1.186 | 2,5 ± 1,6 | Giga Drain 35,3 ± 20,6 · Sludge Bomb 61,3 ± 19,4 · Sleep Powder 0,9 ± 1,6 · → Charizard 2,5 ± 1,6 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | B · sparse + identidade | Heurístico | 1.490 | 1,5 ± 1,0 | Giga Drain 34,7 ± 16,0 · Sludge Bomb 63,8 ± 16,5 · → Charizard 1,5 ± 1,0 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | C · shaped, só tipos | Aleatório | 1.509 | 1,5 ± 0,6 | Giga Drain 37,3 ± 6,0 · Sludge Bomb 48,6 ± 14,1 · Sleep Powder 9,4 ± 8,7 · Synthesis 0,5 ± 0,7 · → Swampert 0,2 ± 0,4 · → Charizard 1,3 ± 0,8 · Outra 2,8 ± 4,8 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | C · shaped, só tipos | Max BP | 1.152 | 0,3 ± 0,4 | Giga Drain 49,9 ± 15,8 · Sludge Bomb 48,5 ± 17,0 · Sleep Powder 1,2 ± 1,2 · → Charizard 0,3 ± 0,4 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | C · shaped, só tipos | Heurístico | 1.421 | 0,1 ± 0,1 | Giga Drain 50,8 ± 18,3 · Sludge Bomb 48,5 ± 19,5 · Sleep Powder 0,6 ± 1,1 · → Charizard 0,1 ± 0,1 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline random | Aleatório | 3.955 | 21,3 | Giga Drain 16,4 · Sludge Bomb 19,1 · Sleep Powder 20,3 · Synthesis 18,2 · → Swampert 12,2 · → Charizard 9,1 · Outra 4,7 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline random | Max BP | 2.222 | 16,7 | Giga Drain 18,6 · Sludge Bomb 20,1 · Sleep Powder 19,1 · Synthesis 20,7 · → Swampert 8,6 · → Charizard 8,2 · Outra 4,7 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline random | Heurístico | 1.723 | 17,3 | Giga Drain 20,3 · Sludge Bomb 19,4 · Sleep Powder 20,9 · Synthesis 19,0 · → Swampert 8,5 · → Charizard 8,8 · Outra 3,1 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline Max BP | Aleatório | 2.229 | 0,0 | Giga Drain 3,9 · Sludge Bomb 74,8 · Sleep Powder 7,4 · Synthesis 2,2 · Outra 11,7 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline Max BP | Max BP | 1.309 | 0,5 | Giga Drain 0,8 · Sludge Bomb 96,3 · Sleep Powder 1,8 · Synthesis 0,6 · → Charizard 0,5 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline Max BP | Heurístico | 1.424 | 1,0 | Giga Drain 2,2 · Sludge Bomb 86,4 · Sleep Powder 5,1 · Synthesis 1,7 · → Charizard 1,0 · Outra 3,7 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline heurística | Aleatório | 422 | 0,0 | Giga Drain 26,1 · Sludge Bomb 70,9 · Sleep Powder 3,1 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline heurística | Max BP | 333 | 0,0 | Giga Drain 35,7 · Sludge Bomb 64,3 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline heurística | Heurístico | 426 | 0,0 | Giga Drain 26,3 · Sludge Bomb 73,7 |

## Primeiro contato (%)

O primeiro contato é a primeira decisão não forçada com cada espécie adversária ativa no episódio. Exposição a Earthquake imune exige Swampert ou Charizard ativo e oponente Voador ou com Levitate como única habilidade possível. A medida é **aproximada** pela ordem enviada e pela imunidade do alvo no momento da decisão. Toxic e Sleep Powder usam todas as decisões não forçadas daquele grupo com oponente identificado. A classificação usa `env.groups.opponent_group`. A tabela mostra até três ações mais frequentes por grupo. A distribuição completa está em [primeiro_contato.csv](primeiro_contato.csv).

| Configuração | Oponente | Grupo | Contatos | Expostos | EQ imune por contato | EQ imune por exposição | Toxic | Sleep Powder | Ações mais frequentes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A · shaped + identidade | Aleatório | geral | 8.730 | 1.706 | 0,6 ± 0,3 | 3,3 ± 1,7 | 0,8 ± 0,5 | 0,4 ± 0,2 | Earthquake 55,5 ± 1,4 · Ice Beam 13,6 ± 2,9 · Flamethrower 10,0 ± 1,4 |
| A · shaped + identidade | Aleatório | normal | 6.968 | 0 | 0,0 ± 0,0 | — | 0,3 ± 0,3 | 0,0 ± 0,0 | Earthquake 68,8 ± 1,4 · Flamethrower 10,5 ± 1,4 · → Charizard 8,8 ± 1,2 |
| A · shaped + identidade | Aleatório | voador | 1.310 | 1.271 | 1,5 ± 1,5 | 1,6 ± 1,5 | 2,2 ± 2,9 | 1,5 ± 1,5 | Ice Beam 67,2 ± 9,5 · Surf 13,6 ± 8,9 · Flamethrower 8,1 ± 2,2 |
| A · shaped + identidade | Aleatório | levitate | 452 | 435 | 7,9 ± 10,0 | 8,2 ± 10,4 | 3,2 ± 3,1 | 1,9 ± 2,1 | Surf 39,2 ± 11,4 · Ice Beam 29,0 ± 9,1 · Flamethrower 8,4 ± 0,7 |
| A · shaped + identidade | Max BP | geral | 8.937 | 1.666 | 0,6 ± 0,4 | 3,4 ± 1,9 | 0,6 ± 0,3 | 0,3 ± 0,1 | Earthquake 49,8 ± 2,0 · Flamethrower 16,8 ± 0,4 · Ice Beam 11,2 ± 2,8 |
| A · shaped + identidade | Max BP | normal | 7.167 | 0 | 0,0 ± 0,0 | — | 0,2 ± 0,2 | 0,3 ± 0,2 | Earthquake 61,3 ± 2,1 · Flamethrower 17,4 ± 0,3 · → Charizard 7,9 ± 0,9 |
| A · shaped + identidade | Max BP | voador | 1.321 | 1.243 | 1,5 ± 1,7 | 1,6 ± 1,8 | 1,0 ± 1,6 | 0,4 ± 0,3 | Ice Beam 58,8 ± 10,5 · Flamethrower 14,5 ± 1,5 · Surf 12,3 ± 10,4 |
| A · shaped + identidade | Max BP | levitate | 449 | 423 | 8,3 ± 11,1 | 8,7 ± 11,7 | 4,2 ± 6,2 | 0,0 ± 0,0 | Surf 35,8 ± 10,0 · Ice Beam 19,1 ± 5,4 · Flamethrower 15,4 ± 1,2 |
| A · shaped + identidade | Heurístico | geral | 8.777 | 1.590 | 0,7 ± 0,4 | 3,8 ± 2,1 | 0,5 ± 0,3 | 0,1 ± 0,0 | Earthquake 45,2 ± 1,9 · Flamethrower 19,5 ± 0,6 · Ice Beam 11,2 ± 2,9 |
| A · shaped + identidade | Heurístico | normal | 7.044 | 0 | 0,0 ± 0,0 | — | 0,2 ± 0,1 | 0,0 ± 0,0 | Earthquake 55,5 ± 2,2 · Flamethrower 20,3 ± 0,6 · Giga Drain 7,5 ± 1,2 |
| A · shaped + identidade | Heurístico | voador | 1.292 | 1.198 | 1,7 ± 2,0 | 1,8 ± 2,2 | 1,1 ± 1,8 | 0,3 ± 0,2 | Ice Beam 56,9 ± 9,1 · Flamethrower 15,5 ± 1,1 · Surf 12,2 ± 10,9 |
| A · shaped + identidade | Heurístico | levitate | 441 | 392 | 8,8 ± 11,8 | 9,7 ± 13,1 | 3,7 ± 6,3 | 0,2 ± 0,3 | Surf 29,8 ± 8,4 · Ice Beam 19,7 ± 7,0 · Flamethrower 17,5 ± 0,2 |
| B · sparse + identidade | Aleatório | geral | 8.723 | 1.711 | 1,1 ± 0,8 | 5,8 ± 4,4 | 1,6 ± 0,3 | 0,3 ± 0,3 | Earthquake 51,7 ± 0,6 · Flamethrower 12,6 ± 4,6 · → Charizard 11,1 ± 5,0 |
| B · sparse + identidade | Aleatório | normal | 6.968 | 0 | 0,0 ± 0,0 | — | 0,4 ± 0,2 | 0,3 ± 0,4 | Earthquake 63,3 ± 1,0 · Flamethrower 13,5 ± 5,0 · → Charizard 8,9 ± 2,4 |
| B · sparse + identidade | Aleatório | voador | 1.304 | 1.270 | 3,1 ± 0,7 | 3,2 ± 0,7 | 2,8 ± 2,5 | 0,5 ± 0,5 | Ice Beam 43,2 ± 26,2 · → Charizard 21,1 ± 17,3 · Surf 14,9 ± 0,7 |
| B · sparse + identidade | Aleatório | levitate | 451 | 441 | 13,2 ± 16,3 | 13,6 ± 17,0 | 11,4 ± 0,8 | 0,0 ± 0,0 | Toxic 21,7 ± 12,2 · Ice Beam 20,8 ± 24,5 · → Charizard 16,4 ± 14,7 |
| B · sparse + identidade | Max BP | geral | 8.934 | 1.649 | 1,0 ± 0,6 | 5,7 ± 3,2 | 1,2 ± 0,4 | 0,3 ± 0,6 | Earthquake 44,4 ± 0,9 · Flamethrower 18,4 ± 4,1 · → Charizard 10,1 ± 5,0 |
| B · sparse + identidade | Max BP | normal | 7.169 | 0 | 0,0 ± 0,0 | — | 0,5 ± 0,4 | 0,1 ± 0,2 | Earthquake 54,0 ± 1,7 · Flamethrower 19,3 ± 4,5 · → Charizard 8,2 ± 3,0 |
| B · sparse + identidade | Max BP | voador | 1.316 | 1.232 | 3,2 ± 1,0 | 3,4 ± 1,1 | 1,5 ± 1,4 | 0,3 ± 0,6 | Ice Beam 38,3 ± 21,6 · → Charizard 18,8 ± 15,7 · Flamethrower 13,3 ± 2,9 |
| B · sparse + identidade | Max BP | levitate | 449 | 417 | 11,4 ± 12,6 | 12,5 ± 13,9 | 7,7 ± 3,9 | 2,2 ± 3,8 | Toxic 20,7 ± 9,4 · Flamethrower 18,3 ± 2,6 · → Charizard 14,7 ± 13,6 |
| B · sparse + identidade | Heurístico | geral | 8.770 | 1.566 | 0,9 ± 0,7 | 5,1 ± 3,9 | 1,1 ± 0,5 | 0,2 ± 0,2 | Earthquake 40,8 ± 0,3 · Flamethrower 20,6 ± 2,5 · → Charizard 9,6 ± 5,0 |
| B · sparse + identidade | Heurístico | normal | 7.035 | 0 | 0,0 ± 0,0 | — | 0,5 ± 0,4 | 0,3 ± 0,3 | Earthquake 49,8 ± 0,7 · Flamethrower 21,9 ± 2,7 · → Charizard 8,0 ± 3,2 |
| B · sparse + identidade | Heurístico | voador | 1.292 | 1.177 | 2,8 ± 0,9 | 3,1 ± 1,0 | 1,6 ± 1,6 | 0,0 ± 0,0 | Ice Beam 38,8 ± 18,3 · → Charizard 17,3 ± 14,9 · Flamethrower 13,8 ± 3,2 |
| B · sparse + identidade | Heurístico | levitate | 443 | 389 | 9,6 ± 11,7 | 11,3 ± 14,1 | 7,1 ± 3,9 | 0,2 ± 0,4 | Flamethrower 19,2 ± 2,4 · Toxic 18,9 ± 9,9 · Ice Beam 14,7 ± 14,5 |
| C · shaped, só tipos | Aleatório | geral | 8.749 | 1.698 | 1,8 ± 0,7 | 9,3 ± 3,8 | 1,3 ± 0,1 | 1,0 ± 1,0 | Earthquake 48,3 ± 3,1 · Surf 14,5 ± 6,7 · Flamethrower 11,8 ± 0,8 |
| C · shaped, só tipos | Aleatório | normal | 6.989 | 0 | 0,0 ± 0,0 | — | 0,5 ± 0,2 | 0,7 ± 0,8 | Earthquake 58,1 ± 3,1 · Surf 13,2 ± 4,1 · Flamethrower 12,6 ± 0,7 |
| C · shaped, só tipos | Aleatório | voador | 1.309 | 1.260 | 1,0 ± 1,7 | 1,0 ± 1,7 | 2,3 ± 1,0 | 2,3 ± 2,5 | Ice Beam 60,0 ± 21,1 · Surf 17,5 ± 20,2 · Flamethrower 7,7 ± 1,6 |
| C · shaped, só tipos | Aleatório | levitate | 451 | 438 | 32,2 ± 14,1 | 33,3 ± 15,2 | 8,2 ± 2,5 | 0,0 ± 0,1 | Earthquake 32,2 ± 14,1 · Surf 25,6 ± 22,0 · Toxic 15,5 ± 2,7 |
| C · shaped, só tipos | Max BP | geral | 8.939 | 1.647 | 1,8 ± 0,4 | 9,9 ± 2,6 | 0,9 ± 0,3 | 0,1 ± 0,1 | Earthquake 43,9 ± 2,8 · Flamethrower 17,6 ± 0,2 · Surf 14,0 ± 8,2 |
| C · shaped, só tipos | Max BP | normal | 7.175 | 0 | 0,0 ± 0,0 | — | 0,4 ± 0,0 | 0,0 ± 0,0 | Earthquake 52,4 ± 3,1 · Flamethrower 18,3 ± 0,5 · Surf 12,9 ± 5,6 |
| C · shaped, só tipos | Max BP | voador | 1.314 | 1.229 | 1,0 ± 1,7 | 1,1 ± 1,8 | 1,4 ± 0,8 | 0,4 ± 0,4 | Ice Beam 48,7 ± 18,5 · Surf 18,3 ± 20,0 · Flamethrower 13,5 ± 3,6 |
| C · shaped, só tipos | Max BP | levitate | 450 | 418 | 33,4 ± 10,6 | 36,2 ± 12,7 | 7,2 ± 2,8 | 0,0 ± 0,0 | Earthquake 33,4 ± 10,6 · Flamethrower 19,6 ± 1,7 · Surf 19,5 ± 16,5 |
| C · shaped, só tipos | Heurístico | geral | 8.774 | 1.589 | 1,7 ± 0,6 | 9,3 ± 3,4 | 0,9 ± 0,3 | 0,2 ± 0,2 | Earthquake 39,6 ± 2,8 · Flamethrower 20,0 ± 0,6 · Surf 13,1 ± 7,5 |
| C · shaped, só tipos | Heurístico | normal | 7.035 | 0 | 0,0 ± 0,0 | — | 0,3 ± 0,0 | 0,2 ± 0,2 | Earthquake 47,4 ± 3,1 · Flamethrower 21,3 ± 0,6 · Surf 12,0 ± 5,1 |
| C · shaped, só tipos | Heurístico | voador | 1.296 | 1.198 | 1,5 ± 2,5 | 1,6 ± 2,7 | 1,5 ± 1,0 | 0,2 ± 0,4 | Ice Beam 48,0 ± 20,5 · Surf 17,1 ± 19,9 · Flamethrower 12,7 ± 1,8 |
| C · shaped, só tipos | Heurístico | levitate | 443 | 391 | 28,9 ± 13,8 | 32,8 ± 15,6 | 8,0 ± 2,9 | 0,0 ± 0,0 | Earthquake 28,9 ± 13,8 · Flamethrower 19,9 ± 1,3 · Surf 18,9 ± 15,3 |
| Baseline random | Aleatório | geral | 2.956 | 468 | 2,7 | 16,9 | 6,8 | 8,0 | Earthquake 14,2 · → Charizard 13,1 · → Venusaur 13,0 |
| Baseline random | Aleatório | normal | 2.368 | 0 | 0,0 | — | 6,6 | 8,1 | Earthquake 14,4 · → Charizard 13,4 · → Venusaur 12,9 |
| Baseline random | Aleatório | voador | 437 | 352 | 13,0 | 16,2 | 6,7 | 7,7 | → Venusaur 14,2 · Earthquake 13,0 · Ice Beam 12,4 |
| Baseline random | Aleatório | levitate | 151 | 116 | 14,6 | 19,0 | 8,9 | 7,7 | Earthquake 14,6 · Surf 14,6 · → Charizard 13,2 |
| Baseline random | Max BP | geral | 2.769 | 443 | 3,6 | 22,6 | 7,4 | 7,8 | Earthquake 15,7 · → Venusaur 12,1 · Toxic 11,6 |
| Baseline random | Max BP | normal | 2.219 | 0 | 0,0 | — | 7,3 | 8,0 | Earthquake 15,1 · → Venusaur 12,3 · Toxic 11,8 |
| Baseline random | Max BP | voador | 408 | 329 | 18,9 | 23,4 | 7,5 | 6,6 | Earthquake 18,9 · → Charizard 11,5 · Ice Beam 10,8 |
| Baseline random | Max BP | levitate | 142 | 114 | 16,2 | 20,2 | 9,3 | 8,2 | Toxic 16,9 · Earthquake 16,2 · Ice Beam 12,0 |
| Baseline random | Heurístico | geral | 2.526 | 400 | 2,7 | 17,0 | 7,7 | 7,8 | Earthquake 14,8 · Ice Beam 12,1 · Toxic 12,0 |
| Baseline random | Heurístico | normal | 2.018 | 0 | 0,0 | — | 7,6 | 7,9 | Earthquake 15,1 · Ice Beam 12,0 · Toxic 11,9 |
| Baseline random | Heurístico | voador | 383 | 308 | 12,5 | 15,6 | 8,3 | 6,8 | Toxic 13,6 · Earthquake 12,5 · Ice Beam 12,5 |
| Baseline random | Heurístico | levitate | 125 | 92 | 16,0 | 21,7 | 7,7 | 8,2 | Earthquake 16,0 · → Venusaur 13,6 · Ice Beam 12,0 |
| Baseline Max BP | Aleatório | geral | 2.872 | 579 | 20,1 | 99,8 | 0,0 | 1,4 | Earthquake 96,3 · Sludge Bomb 3,5 · Surf 0,1 |
| Baseline Max BP | Aleatório | normal | 2.279 | 0 | 0,0 | — | 0,0 | 1,0 | Earthquake 96,0 · Sludge Bomb 3,8 · Surf 0,2 |
| Baseline Max BP | Aleatório | voador | 442 | 433 | 97,7 | 99,8 | 0,1 | 2,5 | Earthquake 97,7 · Sludge Bomb 2,0 · Flamethrower 0,2 |
| Baseline Max BP | Aleatório | levitate | 151 | 146 | 96,7 | 100,0 | 0,0 | 0,0 | Earthquake 96,7 · Sludge Bomb 3,3 |
| Baseline Max BP | Max BP | geral | 2.655 | 461 | 16,9 | 97,4 | 0,1 | 0,5 | Earthquake 83,3 · Sludge Bomb 12,2 · Surf 2,6 |
| Baseline Max BP | Max BP | normal | 2.124 | 0 | 0,0 | — | 0,1 | 0,6 | Earthquake 83,0 · Sludge Bomb 11,9 · Surf 2,9 |
| Baseline Max BP | Max BP | voador | 398 | 348 | 85,4 | 97,7 | 0,0 | 0,5 | Earthquake 85,4 · Sludge Bomb 12,6 · Surf 1,3 |
| Baseline Max BP | Max BP | levitate | 133 | 113 | 82,0 | 96,5 | 0,0 | 0,0 | Earthquake 82,0 · Sludge Bomb 15,0 · Surf 2,3 |
| Baseline Max BP | Heurístico | geral | 2.402 | 409 | 16,8 | 98,8 | 0,1 | 0,8 | Earthquake 83,3 · Sludge Bomb 14,2 · Surf 1,2 |
| Baseline Max BP | Heurístico | normal | 1.908 | 0 | 0,0 | — | 0,1 | 0,3 | Earthquake 83,7 · Sludge Bomb 13,4 · Flamethrower 1,4 |
| Baseline Max BP | Heurístico | voador | 373 | 315 | 83,6 | 99,0 | 0,0 | 2,0 | Earthquake 83,6 · Sludge Bomb 15,5 · Surf 0,5 |
| Baseline Max BP | Heurístico | levitate | 121 | 94 | 76,0 | 97,9 | 0,0 | 0,0 | Earthquake 76,0 · Sludge Bomb 22,3 · Surf 1,7 |
| Baseline heurística | Aleatório | geral | 2.921 | 570 | 3,7 | 19,1 | 0,3 | 0,6 | Earthquake 52,8 · Surf 17,9 · Ice Beam 10,2 |
| Baseline heurística | Aleatório | normal | 2.330 | 0 | 0,0 | — | 0,0 | 0,8 | Earthquake 61,5 · Surf 18,5 · → Charizard 8,4 |
| Baseline heurística | Aleatório | voador | 440 | 424 | 0,2 | 0,2 | 1,8 | 0,5 | Ice Beam 65,5 · Surf 17,7 · Flamethrower 7,3 |
| Baseline heurística | Aleatório | levitate | 151 | 146 | 71,5 | 74,0 | 0,0 | 0,0 | Earthquake 71,5 · Surf 9,3 · Flamethrower 6,0 |
| Baseline heurística | Max BP | geral | 2.970 | 545 | 3,1 | 17,1 | 0,1 | 0,0 | Earthquake 48,6 · Surf 15,9 · Flamethrower 9,7 |
| Baseline heurística | Max BP | normal | 2.385 | 0 | 0,0 | — | 0,1 | 0,0 | Earthquake 56,6 · Surf 16,6 · Flamethrower 9,2 |
| Baseline heurística | Max BP | voador | 437 | 407 | 0,0 | 0,0 | 0,0 | 0,0 | Ice Beam 58,4 · Surf 15,3 · Flamethrower 11,9 |
| Baseline heurística | Max BP | levitate | 148 | 138 | 62,8 | 67,4 | 0,0 | 0,0 | Earthquake 62,8 · Flamethrower 11,5 · Surf 6,8 |
| Baseline heurística | Heurístico | geral | 2.911 | 520 | 3,1 | 17,3 | 0,1 | 0,0 | Earthquake 46,7 · Surf 13,7 · Flamethrower 10,2 |
| Baseline heurística | Heurístico | normal | 2.337 | 0 | 0,0 | — | 0,1 | 0,0 | Earthquake 54,3 · Surf 14,2 · Flamethrower 10,0 |
| Baseline heurística | Heurístico | voador | 428 | 393 | 0,0 | 0,0 | 0,0 | 0,0 | Ice Beam 58,2 · Surf 13,6 · Flamethrower 11,9 |
| Baseline heurística | Heurístico | levitate | 146 | 127 | 61,6 | 70,9 | 0,0 | 0,0 | Earthquake 61,6 · Flamethrower 8,9 · Giga Drain 8,9 |

## Duração e Pokémon restantes

| Configuração | Oponente | Turnos | Restantes do agente | Restantes do oponente | Truncadas |
| --- | --- | --- | --- | --- | --- |
| A · shaped + identidade | Aleatório | 10,66 ± 0,22 | 2,54 ± 0,01 | 0,03 ± 0,00 | 0 |
| A · shaped + identidade | Max BP | 8,23 ± 0,11 | 2,12 ± 0,01 | 0,08 ± 0,01 | 0 |
| A · shaped + identidade | Heurístico | 8,49 ± 0,06 | 1,64 ± 0,01 | 0,26 ± 0,01 | 0 |
| B · sparse + identidade | Aleatório | 10,79 ± 0,04 | 2,45 ± 0,04 | 0,03 ± 0,00 | 0 |
| B · sparse + identidade | Max BP | 8,52 ± 0,33 | 2,05 ± 0,13 | 0,08 ± 0,04 | 0 |
| B · sparse + identidade | Heurístico | 8,69 ± 0,25 | 1,55 ± 0,11 | 0,28 ± 0,07 | 0 |
| C · shaped, só tipos | Aleatório | 11,12 ± 0,34 | 2,52 ± 0,02 | 0,03 ± 0,01 | 0 |
| C · shaped, só tipos | Max BP | 8,31 ± 0,13 | 2,12 ± 0,03 | 0,07 ± 0,02 | 0 |
| C · shaped, só tipos | Heurístico | 8,59 ± 0,05 | 1,62 ± 0,03 | 0,26 ± 0,01 | 0 |
| Baseline random | Aleatório | 28,36 | 1,52 | 0,30 | 0 |
| Baseline random | Max BP | 17,79 | 0,97 | 0,63 | 0 |
| Baseline random | Heurístico | 15,06 | 0,53 | 1,17 | 0 |
| Baseline Max BP | Aleatório | 18,34 | 1,63 | 0,33 | 0 |
| Baseline Max BP | Max BP | 13,87 | 1,13 | 0,76 | 0 |
| Baseline Max BP | Heurístico | 11,62 | 0,53 | 1,33 | 0 |
| Baseline heurística | Aleatório | 11,05 | 2,44 | 0,05 | 0 |
| Baseline heurística | Max BP | 8,48 | 2,10 | 0,09 | 0 |
| Baseline heurística | Heurístico | 8,36 | 1,68 | 0,29 | 0 |

## Espécies difíceis (%)

Até 12 espécies de menor vitória na configuração com maior média contra cada oponente. A espécie entra na conta se esteve no time adversário, inclusive quando não foi revelada. O corte de 30 batalhas se aplica à soma das seeds para cada configuração e oponente. As seeds repetem a amostra de times. As demais espécies elegíveis e o recorte com os três tipos de oponente juntos estão em [especies.csv](especies.csv).

| Oponente | Espécie | A | B | C |
| --- | --- | --- | --- | --- |
| Aleatório | latias | 84,2 ± 10,5 (n=57) | 80,7 ± 8,0 (n=57) | 82,5 ± 11,0 (n=57) |
| Aleatório | lugia | 88,1 ± 4,1 (n=42) | 83,3 ± 18,0 (n=42) | 90,5 ± 8,2 (n=42) |
| Aleatório | marowak | 97,0 ± 5,2 (n=33) | 84,8 ± 5,2 (n=33) | 97,0 ± 5,2 (n=33) |
| Aleatório | walrein | 94,9 ± 8,9 (n=39) | 89,7 ± 11,8 (n=39) | 94,9 ± 4,4 (n=39) |
| Aleatório | kyogre | 87,0 ± 11,5 (n=69) | 89,9 ± 5,0 (n=69) | 92,8 ± 6,6 (n=69) |
| Aleatório | slaking | 96,8 ± 2,7 (n=63) | 92,1 ± 7,3 (n=63) | 93,7 ± 11,0 (n=63) |
| Aleatório | deoxys | 94,9 ± 4,4 (n=39) | 92,3 ± 0,0 (n=39) | 100,0 ± 0,0 (n=39) |
| Aleatório | kingdra | 90,5 ± 10,9 (n=42) | 92,9 ± 7,1 (n=42) | 90,5 ± 4,1 (n=42) |
| Aleatório | milotic | 85,7 ± 7,1 (n=42) | 92,9 ± 12,4 (n=42) | 90,5 ± 10,9 (n=42) |
| Aleatório | muk | 92,9 ± 7,1 (n=42) | 92,9 ± 0,0 (n=42) | 95,2 ± 4,1 (n=42) |
| Aleatório | regirock | 92,9 ± 12,4 (n=42) | 92,9 ± 7,1 (n=42) | 95,2 ± 8,2 (n=42) |
| Aleatório | chimecho | 100,0 ± 0,0 (n=30) | 93,3 ± 5,8 (n=30) | 90,0 ± 10,0 (n=30) |
| Max BP | latias | 35,1 ± 3,0 (n=57) | 42,1 ± 18,2 (n=57) | 42,1 ± 9,1 (n=57) |
| Max BP | slaking | 60,3 ± 2,7 (n=63) | 69,8 ± 5,5 (n=63) | 68,3 ± 2,7 (n=63) |
| Max BP | articuno | 75,4 ± 6,1 (n=57) | 78,9 ± 10,5 (n=57) | 73,7 ± 5,3 (n=57) |
| Max BP | grumpig | 80,6 ± 6,4 (n=72) | 73,6 ± 19,7 (n=72) | 75,0 ± 7,2 (n=72) |
| Max BP | lugia | 81,0 ± 10,9 (n=42) | 85,7 ± 0,0 (n=42) | 76,2 ± 10,9 (n=42) |
| Max BP | fearow | 83,3 ± 20,8 (n=30) | 86,7 ± 15,3 (n=30) | 80,0 ± 10,0 (n=30) |
| Max BP | altaria | 74,4 ± 4,4 (n=39) | 76,9 ± 7,7 (n=39) | 82,1 ± 4,4 (n=39) |
| Max BP | dunsparce | 87,2 ± 4,4 (n=39) | 94,9 ± 4,4 (n=39) | 82,1 ± 4,4 (n=39) |
| Max BP | moltres | 92,3 ± 7,7 (n=39) | 97,4 ± 4,4 (n=39) | 82,1 ± 17,8 (n=39) |
| Max BP | ninetales | 71,8 ± 4,4 (n=39) | 82,1 ± 11,8 (n=39) | 82,1 ± 8,9 (n=39) |
| Max BP | deoxys | 87,2 ± 8,9 (n=39) | 89,7 ± 4,4 (n=39) | 84,6 ± 13,3 (n=39) |
| Max BP | shedinja | 69,2 ± 7,7 (n=39) | 94,9 ± 4,4 (n=39) | 84,6 ± 0,0 (n=39) |
| Heurístico | latias | 19,3 ± 3,0 (n=57) | 22,8 ± 3,0 (n=57) | 38,6 ± 3,0 (n=57) |
| Heurístico | ninetales | 35,9 ± 8,9 (n=39) | 56,4 ± 22,2 (n=39) | 43,6 ± 11,8 (n=39) |
| Heurístico | gyarados | 41,7 ± 16,7 (n=36) | 38,9 ± 12,7 (n=36) | 44,4 ± 17,3 (n=36) |
| Heurístico | kyogre | 40,6 ± 5,0 (n=69) | 44,9 ± 24,7 (n=69) | 46,4 ± 6,6 (n=69) |
| Heurístico | moltres | 56,4 ± 8,9 (n=39) | 51,3 ± 11,8 (n=39) | 48,7 ± 11,8 (n=39) |
| Heurístico | lugia | 52,4 ± 10,9 (n=42) | 57,1 ± 14,3 (n=42) | 50,0 ± 14,3 (n=42) |
| Heurístico | miltank | 56,9 ± 3,4 (n=51) | 64,7 ± 20,4 (n=51) | 51,0 ± 14,8 (n=51) |
| Heurístico | articuno | 68,4 ± 5,3 (n=57) | 70,2 ± 3,0 (n=57) | 52,6 ± 5,3 (n=57) |
| Heurístico | marowak | 66,7 ± 13,9 (n=33) | 57,6 ± 18,9 (n=33) | 54,5 ± 27,3 (n=33) |
| Heurístico | deoxys | 53,8 ± 7,7 (n=39) | 53,8 ± 13,3 (n=39) | 56,4 ± 4,4 (n=39) |
| Heurístico | slaking | 58,7 ± 12,0 (n=63) | 60,3 ± 9,9 (n=63) | 58,7 ± 7,3 (n=63) |
| Heurístico | milotic | 81,0 ± 4,1 (n=42) | 64,3 ± 12,4 (n=42) | 61,9 ± 10,9 (n=42) |

## Treinos concluídos

| Run | Passos | Episódios | Tempo | Passos/s |
| --- | --- | --- | --- | --- |
| 3v3-ppo-shaped-id-300k-s1 | 301.056 | 22.868 | 0:15:39 | 320,7 |
| 3v3-ppo-shaped-id-300k-s2 | 301.056 | 22.724 | 0:15:32 | 323,0 |
| 3v3-ppo-shaped-id-300k-s3 | 301.056 | 23.566 | 0:16:07 | 311,5 |
| 3v3-ppo-shaped-noid-300k-s1 | 301.056 | 22.208 | 0:15:26 | 325,3 |
| 3v3-ppo-shaped-noid-300k-s2 | 301.056 | 22.723 | 0:16:07 | 311,2 |
| 3v3-ppo-shaped-noid-300k-s3 | 301.056 | 22.502 | 0:10:30 | 477,5 |
| 3v3-ppo-sparse-id-300k-s1 | 301.056 | 20.697 | 0:15:21 | 327,0 |
| 3v3-ppo-sparse-id-300k-s2 | 301.056 | 21.139 | 0:15:52 | 316,1 |
| 3v3-ppo-sparse-id-300k-s3 | 301.056 | 20.992 | 0:15:53 | 315,8 |

## Comparação com o 1v1

O 1v1 usa as três seeds de `ppo-shaped-300k-immune`. O 3v3 usa a configuração C com shaped, tipos e memória de imunidade. Cada ganho subtrai a taxa da baseline aleatória com o mesmo time no formato correspondente.

| Formato | Oponente | Baseline random (%) | PPO (%) | Ganho (pp) |
| --- | --- | --- | --- | --- |
| 1v1 | Aleatório | 75,6 | 91,8 ± 0,2 | 16,2 ± 0,2 |
| 1v1 | Max BP | 71,9 | 90,4 ± 0,5 | 18,5 ± 0,5 |
| 1v1 | Heurístico | 59,2 | 82,8 ± 0,5 | 23,6 ± 0,5 |
| 3v3 | Aleatório | 78,3 | 97,3 ± 0,9 | 19,0 ± 0,9 |
| 3v3 | Max BP | 57,4 | 94,3 ± 1,1 | 36,9 ± 1,1 |
| 3v3 | Heurístico | 34,4 | 81,5 ± 1,1 | 47,1 ± 1,1 |

## Verificações dos dados

- A maior amplitude de vitórias entre seeds foi de 8,3 pp em B contra heurístico, de 73,8% na seed 1 a 82,1% na seed 3.
- A maior taxa de troca foi de 24,6% em `baseline-random` contra random.
- Swampert de A trocou diante de Grama contra o heurístico em 24,0% na seed 1 (n=387), 61,9% na seed 2 (n=318), 63,7% na seed 3 (n=295).
- Contra o heurístico, Max BP escolheu Earthquake em 404 de 409 primeiros contatos com alvo imune e Earthquake no set.
- A avaliação final registrou 0 truncamentos em 36.000 batalhas.
