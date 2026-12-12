# Fase 3 do PPO

Cada política foi avaliada com a seed 42, 1.000 episódios do pool e 200 contra Chimecho por oponente. As tabelas mostram médias em porcentagem e desvio-padrão amostral em pontos percentuais entre seeds de treino. Uma única seed aparece sem desvio. O CSV contém os denominadores e os intervalos de Wilson de cada run.

## Vitória no pool (%)

| Configuração | Oponente | Seeds | Geral | Normal | Voador | Levitate |
| :-- | :-- | --: | --: | --: | --: | --: |
| PPO sparse 300k | random | 3 | 91.1 ± 0.6 | 91.5 ± 0.6 | 92.6 ± 1.6 | 80.9 ± 5.6 |
| PPO sparse 300k | maxbp | 3 | 88.5 ± 0.2 | 88.0 ± 0.3 | 93.7 ± 1.6 | 80.9 ± 2.1 |
| PPO sparse 300k | heuristic | 3 | 81.3 ± 2.0 | 80.2 ± 2.2 | 88.2 ± 2.0 | 78.7 ± 3.7 |
| PPO shaped 300k | random | 3 | 91.4 ± 1.0 | 91.3 ± 0.6 | 94.6 ± 1.5 | 82.3 ± 6.8 |
| PPO shaped 300k | maxbp | 3 | 90.1 ± 0.5 | 90.3 ± 0.3 | 93.5 ± 0.7 | 76.6 ± 4.3 |
| PPO shaped 300k | heuristic | 3 | 82.7 ± 0.7 | 82.0 ± 0.8 | 89.5 ± 1.1 | 70.9 ± 2.5 |
| PPO shaped 300k · H3 (immune) | random | 3 | 91.8 ± 0.2 | 92.0 ± 0.1 | 93.7 ± 1.0 | 83.7 ± 2.5 |
| PPO shaped 300k · H3 (immune) | maxbp | 3 | 90.4 ± 0.5 | 90.1 ± 0.9 | 95.0 ± 0.4 | 80.1 ± 3.3 |
| PPO shaped 300k · H3 (immune) | heuristic | 3 | 82.8 ± 0.5 | 82.1 ± 0.4 | 87.6 ± 0.7 | 80.1 ± 3.3 |
| PPO shaped 300k · H2 (lev30) | random | 3 | 91.8 ± 1.0 | 91.3 ± 1.3 | 95.0 ± 1.4 | 90.1 ± 1.2 |
| PPO shaped 300k · H2 (lev30) | maxbp | 3 | 88.6 ± 0.3 | 88.0 ± 0.3 | 93.9 ± 1.9 | 80.9 ± 2.1 |
| PPO shaped 300k · H2 (lev30) | heuristic | 3 | 80.7 ± 1.6 | 79.3 ± 1.9 | 88.7 ± 1.0 | 78.7 ± 2.1 |
| PPO shaped 1M · H1 | random | 3 | 92.0 ± 0.3 | 92.0 ± 0.2 | 94.6 ± 0.4 | 84.4 ± 3.3 |
| PPO shaped 1M · H1 | maxbp | 3 | 91.0 ± 0.5 | 90.8 ± 0.3 | 95.0 ± 1.9 | 81.6 ± 2.5 |
| PPO shaped 1M · H1 | heuristic | 3 | 83.4 ± 0.3 | 82.9 ± 0.2 | 88.2 ± 0.7 | 75.2 ± 1.2 |
| PPO shaped 50k (referência) | random | 1 | 91.0 | 92.4 | 90.8 | 68.1 |
| PPO shaped 50k (referência) | maxbp | 1 | 89.2 | 89.6 | 93.5 | 68.1 |
| PPO shaped 50k (referência) | heuristic | 1 | 81.3 | 81.0 | 88.9 | 61.7 |
| baseline-random | random | 1 | 75.6 | 77.2 | 69.9 | 66.0 |
| baseline-random | maxbp | 1 | 71.9 | 73.4 | 68.0 | 59.6 |
| baseline-random | heuristic | 1 | 59.2 | 59.9 | 56.9 | 55.3 |
| baseline-maxbp | random | 1 | 71.9 | 86.1 | 13.1 | 21.3 |
| baseline-maxbp | maxbp | 1 | 71.4 | 85.4 | 11.1 | 29.8 |
| baseline-maxbp | heuristic | 1 | 64.5 | 78.5 | 6.5 | 14.9 |
| baseline-heuristic | random | 1 | 88.4 | 90.9 | 90.2 | 40.4 |
| baseline-heuristic | maxbp | 1 | 87.8 | 89.2 | 92.8 | 46.8 |
| baseline-heuristic | heuristic | 1 | 81.1 | 82.4 | 88.2 | 36.2 |

## Memória de Earthquake e Chimecho (%)

A taxa após HP zero usa o último delta de HP visto para Earthquake. A taxa após imunidade começa após o primeiro evento de imunidade confirmado naquela batalha. Ambas têm como denominador os golpes executados nessas situações. Um travessão indica ausência de exposição.

| Configuração | Oponente | EQ após HP zero · Levitate | EQ após imunidade · Levitate | EQ após imunidade · Chimecho | Vitória · Chimecho |
| :-- | :-- | --: | --: | --: | --: |
| PPO sparse 300k | random | 55.7 ± 30.8 | 53.6 ± 32.2 | 51.0 ± 27.4 | 70.0 ± 19.4 |
| PPO sparse 300k | maxbp | 52.8 ± 27.8 | 44.1 ± 29.0 | 0.8 ± 1.1 | 85.5 ± 9.8 |
| PPO sparse 300k | heuristic | 72.5 ± 36.0 | 58.8 ± 36.3 | 1.8 ± 2.5 | 84.8 ± 8.5 |
| PPO shaped 300k | random | 36.4 ± 12.7 | 38.1 ± 9.7 | 42.9 ± 10.9 | 72.7 ± 7.9 |
| PPO shaped 300k | maxbp | 48.7 ± 3.6 | 48.3 ± 4.0 | 28.8 ± 28.3 | 46.2 ± 38.0 |
| PPO shaped 300k | heuristic | 35.5 ± 13.6 | 35.5 ± 13.6 | 29.6 ± 29.6 | 49.5 ± 38.6 |
| PPO shaped 300k · H3 (immune) | random | 0.6 ± 1.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 90.7 ± 3.2 |
| PPO shaped 300k · H3 (immune) | maxbp | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 83.0 ± 4.6 |
| PPO shaped 300k · H3 (immune) | heuristic | 2.7 ± 4.7 | 1.0 ± 1.6 | 0.0 ± 0.0 | 83.2 ± 1.8 |
| PPO shaped 300k · H2 (lev30) | random | — | — | — | 98.5 ± 1.3 |
| PPO shaped 300k · H2 (lev30) | maxbp | — | — | — | 93.2 ± 3.6 |
| PPO shaped 300k · H2 (lev30) | heuristic | — | — | — | 93.2 ± 0.8 |
| PPO shaped 1M · H1 | random | 26.9 ± 16.1 | 30.2 ± 17.8 | 30.5 ± 11.5 | 80.0 ± 8.5 |
| PPO shaped 1M · H1 | maxbp | 35.0 ± 10.9 | 36.4 ± 12.1 | 13.6 ± 19.4 | 64.2 ± 17.0 |
| PPO shaped 1M · H1 | heuristic | 25.6 ± 12.4 | 25.3 ± 12.0 | 12.4 ± 18.9 | 68.5 ± 18.2 |
| PPO shaped 50k (referência) | random | 94.6 | 91.7 | 96.5 | 2.5 |
| PPO shaped 50k (referência) | maxbp | 87.3 | 87.3 | 100.0 | 0.0 |
| PPO shaped 50k (referência) | heuristic | 96.6 | 96.6 | 100.0 | 0.0 |
| baseline-random | random | 23.8 | 24.2 | 27.1 | 67.5 |
| baseline-random | maxbp | 23.0 | 23.2 | 25.6 | 40.0 |
| baseline-random | heuristic | 31.1 | 32.1 | 27.9 | 25.0 |
| baseline-maxbp | random | 91.1 | 90.6 | 96.2 | 3.5 |
| baseline-maxbp | maxbp | 90.6 | 90.6 | 100.0 | 0.0 |
| baseline-maxbp | heuristic | 97.5 | 97.5 | 100.0 | 0.0 |
| baseline-heuristic | random | 87.6 | 87.8 | 95.3 | 2.5 |
| baseline-heuristic | maxbp | 90.9 | 90.9 | 100.0 | 0.0 |
| baseline-heuristic | heuristic | 97.3 | 97.3 | 100.0 | 0.0 |

## Treinos concluídos

| Run | Passos | Episódios | Tempo | Passos/s |
| :-- | :-- | --: | --: | --: |
| ppo-shaped-1m-s1 | 1000000 | 308771 | 0:51:30 | 323.6 |
| ppo-shaped-1m-s2 | 1000000 | 309701 | 0:51:22 | 324.5 |
| ppo-shaped-1m-s3 | 1000000 | 310631 | 0:51:34 | 323.2 |
| ppo-shaped-300k-immune-s1 | 300000 | 91702 | 0:18:28 | 270.8 |
| ppo-shaped-300k-immune-s2 | 300000 | 91491 | 0:18:28 | 270.8 |
| ppo-shaped-300k-immune-s3 | 300000 | 91424 | 0:17:12 | 290.8 |
| ppo-shaped-300k-lev30-s1 | 300000 | 83158 | 0:16:47 | 298.0 |
| ppo-shaped-300k-lev30-s2 | 300000 | 83503 | 0:16:44 | 298.7 |
| ppo-shaped-300k-lev30-s3 | 300000 | 84269 | 0:16:48 | 297.6 |
| ppo-shaped-300k-s1 | 300000 | 89350 | 0:21:20 | 234.4 |
| ppo-shaped-300k-s2 | 300000 | 89513 | 0:21:25 | 233.4 |
| ppo-shaped-300k-s3 | 300000 | 90331 | 0:18:21 | 272.4 |
| ppo-sparse-300k-s1 | 300000 | 87732 | 0:21:25 | 233.4 |
| ppo-sparse-300k-s2 | 300000 | 86801 | 0:21:12 | 235.8 |
| ppo-sparse-300k-s3 | 300000 | 88764 | 0:18:23 | 271.9 |

O tempo total de máquina foi de 2h01min06s, incluindo a primeira tentativa e os 3min30s de avaliação. Foram 6,6 milhões de passos de treino e 68.400 batalhas de avaliação em 114 CSVs, com os 15 novos runs, a referência de 50 mil passos e os três baselines.

## Leitura dos resultados

- **H3, sinal explícito.** Nos confrontos do pool com Levitate, o PPO com a flag de imunidade usou Earthquake uma vez nos 439 golpes executados depois de confirmar a imunidade. Contra Chimecho, houve zero repetições em 5.807 golpes depois de confirmar imunidade. A base `shaped` repetiu Earthquake após imunidade em 28,8% a 42,9% dos golpes contra Chimecho, dependendo da política oponente. O sinal explícito mudou o que o agente fez depois de observar uma falha.
- **H2, mais Levitate.** A sobreamostragem elevou a incidência no treino de 5,40%–5,63% para 33,87%–33,91%. As três seeds evitaram Earthquake em todos os confrontos avaliados com Levitate, inclusive Chimecho. O denominador da taxa de repetição ficou zerado. A vitória contra Chimecho ficou entre 93,2% e 98,5% em média. No pool geral, houve melhora contra o oponente aleatório e queda contra `maxbp` e `heuristic` em relação à base `shaped`.
- **H1, treino mais longo.** Entre 300 mil e 1 milhão de passos, a repetição após imunidade no grupo Levitate caiu de 38,1% para 30,2% contra `random`, de 48,3% para 36,4% contra `maxbp` e de 35,5% para 25,3% contra `heuristic`. A vitória geral subiu em média 0,6–0,9 ponto percentual. O efeito sobre a repetição foi menor que o observado com H3.
- **`sparse` e `shaped`.** Com 300 mil passos, `shaped` ganhou 0,3–1,6 ponto percentual de vitória geral. Contra Chimecho, `sparse` teve vantagem ante `maxbp` (85,5% contra 46,2%) e `heuristic` (84,8% contra 49,5%). A dispersão entre seeds foi alta para `shaped` nesses dois confrontos.

As três seeds variam o treino. A avaliação usa a seed 42 para sortear o pool, e o Showdown tem aleatoriedade própria. A análise de repetição descreve o comportamento das políticas treinadas com cada configuração, condicionado à ocorrência de uma falha.

## Execução e verificações

A primeira tentativa com quatro treinos simultâneos terminou após a queda do processo de simulação da instância original, entre 75 mil e 77 mil passos por run. Reiniciei essas quatro seeds do zero em uma cópia isolada do Showdown na porta 8001, com dois simuladores e expiração de dois segundos para salas vazias de partidas encerradas. As baterias concluídas sustentaram cerca de 935–1.200 passos/s agregados com quatro treinos. O Showdown da porta padrão 8000 foi iniciado em um terminal persistente do Orca para os testes finais.

`pytest -q tests/` retornou `12 passed in 2.80s`. Os testes confirmaram o evento `-immune` para Earthquake contra Chimecho, Latios e Skarmory, e a ausência desse evento para Tauros. O poke-env 0.17 instalado guarda os dados do protocolo em `battle._replay_data`. Tanto a avaliação quanto o demo usam os eventos recebidos dessa fonte. Também verifiquei a leitura dos modelos de PPO, DQN e Q-Learning e a consistência entre os 114 CSVs e as 456 linhas do resumo.
