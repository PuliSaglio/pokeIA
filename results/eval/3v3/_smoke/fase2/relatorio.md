# Experimento 3v3 · avaliação de MaskablePPO

Em Gen 3 Custom Game, Swampert, Charizard e Venusaur enfrentaram times de três sets do pool. A usa recompensa shaped com identidade, B usa sparse com identidade e C usa shaped com tipos. Os três treinaram contra oponente aleatório com memória de imunidade. Na avaliação, o PPO escolheu ações sem exploração, com máscara. Os três baselines jogaram com o mesmo time do agente. As médias dão o mesmo peso a cada seed, e ± indica desvio-padrão amostral entre seeds, em pontos percentuais para taxas. Contagens somam as seeds. Um traço indica denominador ausente. Esta execução usa as avaliações de smoke e o checkpoint antigo contra aleatório.

## Vitória final (%)

O IC95 de Wilson entre colchetes usa as batalhas agregadas em cada célula. É descritivo porque as seeds compartilham a sequência de times, e o desvio entre seeds representa a variação entre políticas treinadas. Os IC95 de cada run estão em [summary.csv](summary.csv).

| Configuração | Seeds | Aleatório | Max BP | Heurístico |
| --- | --- | --- | --- | --- |
| PPO smoke | 1 | 99,0 [94,6–99,8] | 88,0 [80,2–93,0] | 67,0 [57,3–75,4] |
| Baseline random | 1 | 82,0 [73,3–88,3] | 54,0 [44,3–63,4] | 31,0 [22,8–40,6] |
| Baseline Max BP | 1 | 61,0 [51,2–70,0] | 59,0 [49,2–68,1] | 33,0 [24,6–42,7] |
| Baseline heurística | 1 | 98,0 [93,0–99,4] | 93,0 [86,3–96,6] | 81,0 [72,2–87,5] |

## Checkpoints sem exploração (%)

A amostra de smoke contém apenas checkpoints contra aleatório.

| Passos | Smoke × Aleatório | Smoke × Heurístico |
| --- | --- | --- |
| 10.000 | 95,0 | — |
| 20.000 | 92,0 | — |
| 20.480 | 92,0 | — |

## Trocas e contexto (%)

O denominador geral é toda decisão não forçada, inclusive quando uma troca está indisponível. As taxas condicionais usam casos com a régua calculável. Fraqueza de tipo significa que pelo menos um tipo do oponente atinge os tipos fixos do ativo com multiplicador de 2× ou mais na tabela Gen 3. A fração de reserva melhor é **aproximada** entre trocas com o destino conhecido. Aplicamos `_estimate_matchup` aos tipos e à velocidade base, com o HP mostrado do oponente e o último HP do reserva enquanto esteve ativo, ou 100% quando sua estreia ainda estava pendente. Alterações de HP entre a última decisão e a saída não aparecem no CSV. O matchup do ativo já consta no log.

| Configuração | Oponente | Régua | Troca geral | N com desv. | N sem desv. | P(troca ∣ desv.) | P(troca ∣ sem desv.) | Trocas em desv. | Reserva melhor |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PPO smoke | Aleatório | Matchup < −2 | 0,2 | 112 | 1.485 | 0,0 | 0,2 | 0,0 | 33,3 |
| PPO smoke | Max BP | Matchup < −2 | 0,0 | 78 | 1.068 | 0,0 | 0,0 | — | — |
| PPO smoke | Heurístico | Matchup < −2 | 0,0 | 39 | 976 | 0,0 | 0,0 | — | — |
| Baseline random | Aleatório | Matchup < −2 | 25,5 | 113 | 2.740 | 34,5 | 25,1 | 5,4 | 50,0 |
| Baseline random | Max BP | Matchup < −2 | 23,0 | 93 | 1.835 | 16,1 | 23,4 | 3,4 | 47,7 |
| Baseline random | Heurístico | Matchup < −2 | 20,7 | 68 | 1.510 | 26,5 | 20,5 | 5,5 | 51,7 |
| Baseline Max BP | Aleatório | Matchup < −2 | 0,0 | 96 | 1.890 | 0,0 | 0,0 | — | — |
| Baseline Max BP | Max BP | Matchup < −2 | 0,0 | 68 | 1.499 | 0,0 | 0,0 | — | — |
| Baseline Max BP | Heurístico | Matchup < −2 | 0,0 | 45 | 1.302 | 0,0 | 0,0 | — | — |
| Baseline heurística | Aleatório | Matchup < −2 | 2,5 | 29 | 1.110 | 89,7 | 0,2 | 92,9 | 96,4 |
| Baseline heurística | Max BP | Matchup < −2 | 2,7 | 25 | 856 | 96,0 | 0,0 | 100,0 | 100,0 |
| Baseline heurística | Heurístico | Matchup < −2 | 2,2 | 26 | 984 | 84,6 | 0,0 | 100,0 | 100,0 |
| PPO smoke | Aleatório | Fraqueza de tipo | 0,2 | 291 | 1.306 | 0,0 | 0,2 | 0,0 | 33,3 |
| PPO smoke | Max BP | Fraqueza de tipo | 0,0 | 202 | 944 | 0,0 | 0,0 | — | — |
| PPO smoke | Heurístico | Fraqueza de tipo | 0,0 | 166 | 849 | 0,0 | 0,0 | — | — |
| Baseline random | Aleatório | Fraqueza de tipo | 25,5 | 649 | 2.204 | 26,2 | 25,3 | 23,4 | 50,0 |
| Baseline random | Max BP | Fraqueza de tipo | 23,0 | 414 | 1.514 | 21,5 | 23,4 | 20,0 | 47,7 |
| Baseline random | Heurístico | Fraqueza de tipo | 20,7 | 282 | 1.296 | 19,9 | 20,9 | 17,1 | 51,7 |
| Baseline Max BP | Aleatório | Fraqueza de tipo | 0,0 | 313 | 1.673 | 0,0 | 0,0 | — | — |
| Baseline Max BP | Max BP | Fraqueza de tipo | 0,0 | 328 | 1.239 | 0,0 | 0,0 | — | — |
| Baseline Max BP | Heurístico | Fraqueza de tipo | 0,0 | 336 | 1.011 | 0,0 | 0,0 | — | — |
| Baseline heurística | Aleatório | Fraqueza de tipo | 2,5 | 74 | 1.065 | 35,1 | 0,2 | 92,9 | 96,4 |
| Baseline heurística | Max BP | Fraqueza de tipo | 2,7 | 78 | 803 | 30,8 | 0,0 | 100,0 | 100,0 |
| Baseline heurística | Heurístico | Fraqueza de tipo | 2,2 | 237 | 773 | 9,3 | 0,0 | 100,0 | 100,0 |

## Casos nomeados (%)

As ações usam ordens enviadas. A distribuição inclui todos os golpes e destinos observados.

| Caso | Configuração | Oponente | Decisões | P(troca) | Distribuição de ações |
| --- | --- | --- | --- | --- | --- |
| Swampert × Grama | PPO smoke | Aleatório | 112 | 0,0 | Earthquake 73,2 · Surf 26,8 |
| Swampert × Grama | PPO smoke | Max BP | 72 | 0,0 | Earthquake 77,8 · Surf 22,2 |
| Swampert × Grama | PPO smoke | Heurístico | 36 | 0,0 | Earthquake 83,3 · Surf 16,7 |
| Swampert × Grama | Baseline random | Aleatório | 71 | 32,4 | Earthquake 19,7 · Surf 16,9 · Ice Beam 18,3 · Toxic 12,7 · → Charizard 16,9 · → Venusaur 15,5 |
| Swampert × Grama | Baseline random | Max BP | 54 | 20,4 | Earthquake 24,1 · Surf 18,5 · Ice Beam 22,2 · Toxic 14,8 · → Charizard 5,6 · → Venusaur 14,8 |
| Swampert × Grama | Baseline random | Heurístico | 42 | 23,8 | Earthquake 14,3 · Surf 11,9 · Ice Beam 23,8 · Toxic 26,2 · → Charizard 19,0 · → Venusaur 4,8 |
| Swampert × Grama | Baseline Max BP | Aleatório | 85 | 0,0 | Earthquake 97,6 · Surf 2,4 |
| Swampert × Grama | Baseline Max BP | Max BP | 61 | 0,0 | Earthquake 83,6 · Surf 14,8 · Ice Beam 1,6 |
| Swampert × Grama | Baseline Max BP | Heurístico | 35 | 0,0 | Earthquake 100,0 |
| Swampert × Grama | Baseline heurística | Aleatório | 23 | 100,0 | → Charizard 73,9 · → Venusaur 26,1 |
| Swampert × Grama | Baseline heurística | Max BP | 19 | 100,0 | → Charizard 73,7 · → Venusaur 26,3 |
| Swampert × Grama | Baseline heurística | Heurístico | 18 | 94,4 | Earthquake 5,6 · → Charizard 72,2 · → Venusaur 22,2 |
| Charizard × Água/Pedra/Elétrico | PPO smoke | Aleatório | 0 | — | — |
| Charizard × Água/Pedra/Elétrico | PPO smoke | Max BP | 17 | 0,0 | Flamethrower 100,0 |
| Charizard × Água/Pedra/Elétrico | PPO smoke | Heurístico | 24 | 0,0 | Flamethrower 100,0 |
| Charizard × Água/Pedra/Elétrico | Baseline random | Aleatório | 174 | 33,9 | Earthquake 17,8 · Flamethrower 16,7 · Dragon Claw 15,5 · Aerial Ace 16,1 · → Swampert 16,7 · → Venusaur 17,2 |
| Charizard × Água/Pedra/Elétrico | Baseline random | Max BP | 118 | 19,5 | Earthquake 19,5 · Flamethrower 18,6 · Dragon Claw 19,5 · Aerial Ace 22,9 · → Swampert 9,3 · → Venusaur 10,2 |
| Charizard × Água/Pedra/Elétrico | Baseline random | Heurístico | 71 | 23,9 | Earthquake 14,1 · Flamethrower 18,3 · Dragon Claw 21,1 · Aerial Ace 22,5 · → Swampert 15,5 · → Venusaur 8,5 |
| Charizard × Água/Pedra/Elétrico | Baseline Max BP | Aleatório | 37 | 0,0 | Earthquake 100,0 |
| Charizard × Água/Pedra/Elétrico | Baseline Max BP | Max BP | 53 | 0,0 | Earthquake 100,0 |
| Charizard × Água/Pedra/Elétrico | Baseline Max BP | Heurístico | 39 | 0,0 | Earthquake 97,4 · Flamethrower 2,6 |
| Charizard × Água/Pedra/Elétrico | Baseline heurística | Aleatório | 26 | 11,5 | Earthquake 38,5 · Flamethrower 7,7 · Dragon Claw 42,3 · → Swampert 7,7 · → Venusaur 3,8 |
| Charizard × Água/Pedra/Elétrico | Baseline heurística | Max BP | 33 | 15,2 | Earthquake 36,4 · Flamethrower 12,1 · Dragon Claw 18,2 · Aerial Ace 18,2 · → Swampert 3,0 · → Venusaur 12,1 |
| Charizard × Água/Pedra/Elétrico | Baseline heurística | Heurístico | 34 | 14,7 | Earthquake 41,2 · Flamethrower 5,9 · Dragon Claw 20,6 · Aerial Ace 17,6 · → Swampert 2,9 · → Venusaur 11,8 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | PPO smoke | Aleatório | 179 | 0,0 | Giga Drain 56,4 · Sludge Bomb 40,2 · Sleep Powder 3,4 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | PPO smoke | Max BP | 113 | 0,0 | Giga Drain 82,3 · Sludge Bomb 17,7 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | PPO smoke | Heurístico | 106 | 0,0 | Giga Drain 83,0 · Sludge Bomb 17,0 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline random | Aleatório | 404 | 21,8 | Giga Drain 15,1 · Sludge Bomb 18,1 · Sleep Powder 21,5 · Synthesis 21,8 · → Swampert 11,9 · → Charizard 9,9 · Outra 1,7 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline random | Max BP | 242 | 22,7 | Giga Drain 20,2 · Sludge Bomb 17,4 · Sleep Powder 17,4 · Synthesis 22,3 · → Swampert 12,4 · → Charizard 10,3 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline random | Heurístico | 169 | 17,2 | Giga Drain 21,3 · Sludge Bomb 24,9 · Sleep Powder 17,2 · Synthesis 19,5 · → Swampert 10,1 · → Charizard 7,1 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline Max BP | Aleatório | 191 | 0,0 | Giga Drain 1,6 · Sludge Bomb 98,4 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline Max BP | Max BP | 214 | 0,0 | Giga Drain 3,7 · Sludge Bomb 57,5 · Sleep Powder 11,2 · Synthesis 3,7 · Outra 23,8 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline Max BP | Heurístico | 262 | 0,0 | Giga Drain 3,8 · Sludge Bomb 54,6 · Sleep Powder 11,5 · Synthesis 3,4 · Outra 26,7 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline heurística | Aleatório | 25 | 0,0 | Giga Drain 16,0 · Sludge Bomb 84,0 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline heurística | Max BP | 26 | 0,0 | Giga Drain 19,2 · Sludge Bomb 80,8 |
| Venusaur × Fogo/Voador/Gelo/Psíquico | Baseline heurística | Heurístico | 185 | 0,0 | Giga Drain 15,1 · Sludge Bomb 29,2 · Sleep Powder 18,4 · Synthesis 6,5 · Outra 30,8 |

## Primeiro contato (%)

O primeiro contato é a primeira decisão não forçada com cada espécie adversária ativa no episódio. Exposição a Earthquake imune exige Swampert ou Charizard ativo e oponente Voador ou com Levitate como única habilidade possível. A medida é **aproximada** pela ordem enviada e pela imunidade do alvo no momento da decisão. Toxic e Sleep Powder usam todas as decisões não forçadas daquele grupo com oponente identificado. A classificação usa `env.groups.opponent_group`. A tabela mostra até três ações mais frequentes por grupo. A distribuição completa está em [primeiro_contato.csv](primeiro_contato.csv).

| Configuração | Oponente | Grupo | Contatos | Expostos | EQ imune por contato | EQ imune por exposição | Toxic | Sleep Powder | Ações mais frequentes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PPO smoke | Aleatório | geral | 292 | 64 | 7,5 | 34,4 | 0,1 | 1,9 | Earthquake 80,5 · Surf 14,4 · Giga Drain 4,5 |
| PPO smoke | Aleatório | normal | 222 | 0 | 0,0 | — | 0,0 | 2,5 | Earthquake 95,9 · Giga Drain 3,6 · Flamethrower 0,5 |
| PPO smoke | Aleatório | voador | 52 | 47 | 17,3 | 19,1 | 0,4 | 1,3 | Surf 73,1 · Earthquake 17,3 · Giga Drain 7,7 |
| PPO smoke | Aleatório | levitate | 18 | 17 | 72,2 | 76,5 | 0,0 | 0,0 | Earthquake 72,2 · Surf 22,2 · Giga Drain 5,6 |
| PPO smoke | Max BP | geral | 292 | 60 | 6,5 | 31,7 | 0,0 | 0,0 | Earthquake 63,7 · Giga Drain 14,4 · Surf 12,7 |
| PPO smoke | Max BP | normal | 223 | 0 | 0,0 | — | 0,0 | 0,0 | Earthquake 74,9 · Giga Drain 15,7 · Flamethrower 8,1 |
| PPO smoke | Max BP | voador | 51 | 43 | 13,7 | 16,3 | 0,0 | 0,0 | Surf 64,7 · Earthquake 13,7 · Giga Drain 11,8 |
| PPO smoke | Max BP | levitate | 18 | 17 | 66,7 | 70,6 | 0,0 | 0,0 | Earthquake 66,7 · Flamethrower 16,7 · Surf 11,1 |
| PPO smoke | Heurístico | geral | 282 | 54 | 6,0 | 31,5 | 0,0 | 0,0 | Earthquake 56,7 · Giga Drain 16,3 · Flamethrower 14,9 |
| PPO smoke | Heurístico | normal | 215 | 0 | 0,0 | — | 0,0 | 0,0 | Earthquake 66,5 · Flamethrower 16,3 · Giga Drain 16,3 |
| PPO smoke | Heurístico | voador | 51 | 40 | 15,7 | 20,0 | 0,0 | 0,0 | Surf 54,9 · Giga Drain 17,6 · Earthquake 15,7 |
| PPO smoke | Heurístico | levitate | 16 | 14 | 56,2 | 64,3 | 0,0 | 0,0 | Earthquake 56,2 · Flamethrower 18,8 · Surf 12,5 |
| Baseline random | Aleatório | geral | 296 | 56 | 4,4 | 23,2 | 6,4 | 8,1 | Earthquake 15,9 · → Venusaur 14,2 · → Charizard 11,5 |
| Baseline random | Aleatório | normal | 227 | 0 | 0,0 | — | 6,3 | 7,7 | Earthquake 15,0 · → Venusaur 13,2 · Ice Beam 10,6 |
| Baseline random | Aleatório | voador | 51 | 41 | 19,6 | 24,4 | 6,5 | 7,7 | Earthquake 19,6 · → Venusaur 15,7 · → Charizard 13,7 |
| Baseline random | Aleatório | levitate | 18 | 15 | 16,7 | 20,0 | 7,0 | 13,4 | → Venusaur 22,2 · Earthquake 16,7 · → Charizard 16,7 |
| Baseline random | Max BP | geral | 280 | 53 | 3,9 | 20,8 | 7,0 | 6,6 | Earthquake 15,4 · Ice Beam 14,6 · Toxic 10,7 |
| Baseline random | Max BP | normal | 213 | 0 | 0,0 | — | 6,8 | 7,4 | Earthquake 15,0 · Ice Beam 13,6 · Toxic 11,7 |
| Baseline random | Max BP | voador | 50 | 39 | 18,0 | 23,1 | 7,1 | 4,8 | Earthquake 18,0 · Ice Beam 18,0 · → Charizard 16,0 |
| Baseline random | Max BP | levitate | 17 | 14 | 11,8 | 14,3 | 9,7 | 3,5 | Ice Beam 17,6 · Earthquake 11,8 · Flamethrower 11,8 |
| Baseline random | Heurístico | geral | 256 | 47 | 2,7 | 14,9 | 8,0 | 8,7 | Surf 12,5 · Earthquake 11,7 · Toxic 11,7 |
| Baseline random | Heurístico | normal | 197 | 0 | 0,0 | — | 6,7 | 9,5 | Surf 13,7 · → Charizard 12,7 · Earthquake 11,7 |
| Baseline random | Heurístico | voador | 45 | 33 | 11,1 | 15,2 | 14,0 | 6,5 | Ice Beam 13,3 · Toxic 13,3 · Earthquake 11,1 |
| Baseline random | Heurístico | levitate | 14 | 14 | 14,3 | 14,3 | 7,8 | 4,4 | Ice Beam 28,6 · Toxic 21,4 · Earthquake 14,3 |
| Baseline Max BP | Aleatório | geral | 286 | 69 | 23,8 | 98,6 | 0,4 | 0,0 | Earthquake 95,8 · Sludge Bomb 3,1 · Surf 1,0 |
| Baseline Max BP | Aleatório | normal | 215 | 0 | 0,0 | — | 0,8 | 0,0 | Earthquake 95,8 · Sludge Bomb 3,3 · Surf 0,9 |
| Baseline Max BP | Aleatório | voador | 53 | 52 | 96,2 | 98,1 | 0,0 | 0,0 | Earthquake 96,2 · Surf 1,9 · Sludge Bomb 1,9 |
| Baseline Max BP | Aleatório | levitate | 18 | 17 | 94,4 | 100,0 | 0,0 | 0,0 | Earthquake 94,4 · Sludge Bomb 5,6 |
| Baseline Max BP | Max BP | geral | 265 | 56 | 20,0 | 94,6 | 0,0 | 1,5 | Earthquake 80,8 · Sludge Bomb 13,2 · Surf 3,0 |
| Baseline Max BP | Max BP | normal | 197 | 0 | 0,0 | — | 0,0 | 0,0 | Earthquake 81,7 · Sludge Bomb 12,2 · Surf 3,6 |
| Baseline Max BP | Max BP | voador | 51 | 44 | 82,4 | 95,5 | 0,0 | 3,4 | Earthquake 82,4 · Sludge Bomb 11,8 · Surf 2,0 |
| Baseline Max BP | Max BP | levitate | 17 | 12 | 64,7 | 91,7 | 0,0 | 0,0 | Earthquake 64,7 · Sludge Bomb 29,4 · Flamethrower 5,9 |
| Baseline Max BP | Heurístico | geral | 231 | 47 | 20,3 | 100,0 | 0,0 | 2,2 | Earthquake 81,4 · Sludge Bomb 15,6 · Flamethrower 1,7 |
| Baseline Max BP | Heurístico | normal | 174 | 0 | 0,0 | — | 0,0 | 0,0 | Earthquake 81,0 · Sludge Bomb 14,9 · Flamethrower 2,3 |
| Baseline Max BP | Heurístico | voador | 44 | 35 | 79,5 | 100,0 | 0,0 | 5,6 | Earthquake 79,5 · Sludge Bomb 20,5 |
| Baseline Max BP | Heurístico | levitate | 13 | 12 | 92,3 | 100,0 | 0,0 | 0,0 | Earthquake 92,3 · Sludge Bomb 7,7 |
| Baseline heurística | Aleatório | geral | 291 | 69 | 4,1 | 17,4 | 0,0 | 2,1 | Earthquake 51,2 · Surf 18,6 · Ice Beam 13,7 |
| Baseline heurística | Aleatório | normal | 220 | 0 | 0,0 | — | 0,0 | 2,9 | Earthquake 62,3 · Surf 20,0 · → Charizard 6,8 |
| Baseline heurística | Aleatório | voador | 53 | 51 | 0,0 | 0,0 | 0,0 | 0,0 | Ice Beam 67,9 · Surf 17,0 · Flamethrower 5,7 |
| Baseline heurística | Aleatório | levitate | 18 | 18 | 66,7 | 66,7 | 0,0 | 0,0 | Earthquake 66,7 · Ice Beam 22,2 · Surf 5,6 |
| Baseline heurística | Max BP | geral | 298 | 65 | 4,0 | 18,5 | 0,0 | 0,0 | Earthquake 47,7 · Surf 16,8 · Ice Beam 12,1 |
| Baseline heurística | Max BP | normal | 229 | 0 | 0,0 | — | 0,0 | 0,0 | Earthquake 56,8 · Surf 18,3 · Flamethrower 7,4 |
| Baseline heurística | Max BP | voador | 52 | 48 | 0,0 | 0,0 | 0,0 | 0,0 | Ice Beam 61,5 · Surf 15,4 · Flamethrower 9,6 |
| Baseline heurística | Max BP | levitate | 17 | 17 | 70,6 | 70,6 | 0,0 | 0,0 | Earthquake 70,6 · Ice Beam 23,5 · Flamethrower 5,9 |
| Baseline heurística | Heurístico | geral | 290 | 59 | 3,1 | 15,3 | 0,0 | 3,4 | Earthquake 45,9 · Surf 14,5 · Ice Beam 12,1 |
| Baseline heurística | Heurístico | normal | 222 | 0 | 0,0 | — | 0,0 | 0,0 | Earthquake 55,9 · Surf 16,7 · Flamethrower 9,5 |
| Baseline heurística | Heurístico | voador | 51 | 43 | 0,0 | 0,0 | 0,0 | 11,8 | Ice Beam 60,8 · Sludge Bomb 11,8 · Surf 9,8 |
| Baseline heurística | Heurístico | levitate | 17 | 16 | 52,9 | 56,2 | 0,0 | 0,0 | Earthquake 52,9 · Ice Beam 23,5 · Flamethrower 11,8 |

## Duração e Pokémon restantes

| Configuração | Oponente | Turnos | Restantes do agente | Restantes do oponente | Truncadas |
| --- | --- | --- | --- | --- | --- |
| PPO smoke | Aleatório | 15,97 | 2,14 | 0,01 | 0 |
| PPO smoke | Max BP | 11,46 | 1,63 | 0,18 | 0 |
| PPO smoke | Heurístico | 10,15 | 1,16 | 0,50 | 0 |
| Baseline random | Aleatório | 28,53 | 1,51 | 0,23 | 0 |
| Baseline random | Max BP | 19,28 | 0,83 | 0,66 | 0 |
| Baseline random | Heurístico | 15,78 | 0,46 | 1,17 | 0 |
| Baseline Max BP | Aleatório | 19,86 | 1,40 | 0,56 | 0 |
| Baseline Max BP | Max BP | 15,67 | 1,25 | 0,76 | 0 |
| Baseline Max BP | Heurístico | 13,47 | 0,55 | 1,40 | 0 |
| Baseline heurística | Aleatório | 11,39 | 2,49 | 0,02 | 0 |
| Baseline heurística | Max BP | 8,81 | 2,21 | 0,09 | 0 |
| Baseline heurística | Heurístico | 10,10 | 1,65 | 0,30 | 0 |

## Espécies difíceis (%)

Até 12 espécies de menor vitória na configuração com maior média contra cada oponente. A espécie entra na conta se esteve no time adversário, inclusive quando não foi revelada. O corte de 30 batalhas se aplica à soma das seeds para cada configuração e oponente. As seeds repetem a amostra de times. As demais espécies elegíveis e o recorte com os três tipos de oponente juntos estão em [especies.csv](especies.csv).

| Oponente | Espécie | Smoke |
| --- | --- | --- |

## Treinos concluídos

| Run | Passos | Episódios | Tempo | Passos/s |
| --- | --- | --- | --- | --- |
| 3v3-smoke-shaped | 20.480 | 949 | 0:00:43 | 479,5 |

## Comparação com o 1v1

A comparação de smoke usa o PPO 3v3 com identidade e as três seeds do PPO 1v1.

| Formato | Oponente | Baseline random (%) | PPO (%) | Ganho (pp) |
| --- | --- | --- | --- | --- |
| 1v1 | Aleatório | 75,6 | 91,8 ± 0,2 | 16,2 ± 0,2 |
| 1v1 | Max BP | 71,9 | 90,4 ± 0,5 | 18,5 ± 0,5 |
| 1v1 | Heurístico | 59,2 | 82,8 ± 0,5 | 23,6 ± 0,5 |
| 3v3 | Aleatório | 82,0 | 99,0 | 17,0 |
| 3v3 | Max BP | 54,0 | 88,0 | 34,0 |
| 3v3 | Heurístico | 31,0 | 67,0 | 36,0 |

## Verificações dos dados

- A maior taxa de troca foi de 25,5% em `baseline-random` contra random.
- A avaliação final registrou 0 truncamentos em 1.200 batalhas.
