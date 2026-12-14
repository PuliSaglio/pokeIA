# Fase 1 do experimento 3v3

## Arquivos criados

| Arquivo | Entrega |
| --- | --- |
| `data/team_3v3.txt` | Time fixo exportado do Showdown, na ordem Swampert, Charizard e Venusaur. |
| `env/teams_3v3.py` | Parser dos slots e golpes e extensão do `PoolTeamBuilder` para sortear três sets. |
| `env/actions_3v3.py` | Máscara, índices estáveis e conversão de ordens. |
| `env/move_events_3v3.py` | Parser do replay para identificar quem usou cada golpe e qual oponente foi imune. |
| `env/observation_3v3.py` | Layout de 84 valores sem identidade, 102 com identidade, e memória por espécie. |
| `env/reward_3v3.py` | Recompensa e totais de HP e desmaios dos times. |
| `env/pokemon_env_3v3.py` | Ambiente Gymnasium com a ponte `_GymPlayer`, controle de truncamento e métricas. |
| `train_3v3.py` | Treino MaskablePPO, configuração, métricas por episódio e checkpoints. |
| `evaluate_3v3.py` | Avaliação de runs e baselines, CSVs por batalha e decisão e resumo com lock. |
| `scripts/eval_checkpoints_3v3.py` | Avaliação determinística do checkpoint, com até quatro processos. |
| `scripts/demo_3v3.py` | Demo em modo assistir ou jogar, com link e log das decisões. |
| `tests/test_3v3.py` | 14 casos sem servidor, incluindo fallback da máscara e desistência no limite. |
| `results/runs/3v3-smoke-shaped/` | Configuração, episódios, checkpoints de 10.000 e 20.000 passos e modelo de 20.480 passos. |
| `results/runs/3v3-smoke-shaped-noid/` | Configuração, episódios e modelo de 6.144 passos. |
| `results/eval/3v3/_smoke/` | CSVs de batalhas e decisões das 12 combinações, resumo, lock, checkpoints e este relatório. |

## Decisões de implementação

- O sorteio mantém a frequência relativa dos sets do pool e considera as formas de uma mesma espécie como duplicatas. O CSV salva as três espécies sorteadas e a observação usa apenas os Pokémon revelados.
- A habilidade inferida automaticamente pelo poke-env foi desativada no agente e na demo. Os bits usam as possibilidades da Pokédex até o protocolo revelar a habilidade.
- No limite de 300 decisões, o ambiente registra a última transição e envia a desistência se a batalha continuar. A recompensa e a observação dessa transição são calculadas antes da desistência. Empates valem zero na parte de resultado.
- As contagens de golpes por espécie nos CSVs vêm dos eventos `move`. O CSV de decisões registra a ordem enviada.
- O avaliador de checkpoints inclui todos os pontos gravados e o modelo final por padrão. `--steps` permite selecionar os pontos mais próximos.
- A demo usa `SwampertTeam` com sufixo UUID no login e pede explicitamente `--run-dir` para PPO, já que o experimento ainda não tem um run padrão.

## Testes e escopo

```text
$ .venv/bin/python -m pytest -q
................................                                         [100%]
32 passed in 1.36s

$ git status --porcelain
?? data/team_3v3.txt
?? env/actions_3v3.py
?? env/move_events_3v3.py
?? env/observation_3v3.py
?? env/pokemon_env_3v3.py
?? env/reward_3v3.py
?? env/teams_3v3.py
?? evaluate_3v3.py
?? results/eval/3v3/
?? scripts/demo_3v3.py
?? scripts/eval_checkpoints_3v3.py
?? tests/test_3v3.py
?? train_3v3.py
```

Os diffs dos arquivos rastreados e do índice estão vazios. Os diretórios de treino aparecem no `git check-ignore`, pois o repositório ignora `runs/`. A instância de Showdown já estava escutando na porta 8001 e todos os smokes usaram essa porta.

## Smoke de treino

```text
$ POKEIA_SHOWDOWN_PORT=8001 .venv/bin/python train_3v3.py --reward shaped --seed 1 --timesteps 20000 --name 3v3-smoke-shaped
/home/pulisaglio/orca/pokeIA/results/runs/3v3-smoke-shaped
20480 passos e 949 episódios em 42.71 s (479.52 passos/s, 22.22 episódios/s)

$ POKEIA_SHOWDOWN_PORT=8001 .venv/bin/python train_3v3.py --reward shaped --seed 1 --no-identity --name 3v3-smoke-shaped-noid --timesteps 5000
/home/pulisaglio/orca/pokeIA/results/runs/3v3-smoke-shaped-noid
6144 passos e 216 episódios em 12.26 s (501.13 passos/s, 17.62 episódios/s)
```

| Identidade | Decisões por batalha | Turnos médios | Trocas voluntárias por decisão | Automáticas | Estimativa para 300 mil passos |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ligada | 21,57 | 20,61 | 13,95% | 147 | 10,43 min |
| Desligada | 28,38 | 27,00 | 21,09% | 9 | 9,98 min |

As médias usam episódios concluídos. Ambos os treinos terminaram com zero truncamentos e zero ações inválidas. O SB3 conclui o rollout inteiro de 2.048 passos, chegando a 20.480 e 6.144 passos.

## Smoke de avaliação

Comando `POKEIA_SHOWDOWN_PORT=8001 .venv/bin/python evaluate_3v3.py results/runs/3v3-smoke-shaped --baseline random maxbp heuristic --episodes 100 --out results/eval/3v3/_smoke`.

| Política | Random | Max BP | Heurística |
| --- | ---: | ---: | ---: |
| PPO shaped, 20.480 passos | 99/100 | 88/100 | 67/100 |
| Baseline random | 82/100 | 54/100 | 31/100 |
| Baseline Max BP | 61/100 | 59/100 | 33/100 |
| Baseline heurística | 98/100 | 93/100 | 81/100 |

As 12 combinações tiveram a mesma sequência de 100 times. A soma de decisões por batalha bateu com a contagem de linhas dos 12 CSVs de decisões. As diferenças frente aos valores de referência foram de até cinco pontos percentuais para as baselines comparáveis.

```text
$ POKEIA_SHOWDOWN_PORT=8001 .venv/bin/python scripts/eval_checkpoints_3v3.py results/runs/3v3-smoke-shaped --episodes 100 --out results/eval/3v3/_smoke/checkpoints.csv
3v3-smoke-shaped  10000 passos  95/100 vitórias
3v3-smoke-shaped  20000 passos  92/100 vitórias
3v3-smoke-shaped  20480 passos  92/100 vitórias
```

A inferência do PPO é determinística. A seed de avaliação controla o pool de times e o oponente random, e o Showdown mantém seu sorteio de eventos em batalha. O mesmo modelo final marcou 99/100 na avaliação principal e 92/100 na rodada independente de checkpoints. Em verificações adicionais, `--jobs 2` concluiu dois checkpoints com 3/3 vitórias cada, e o modelo sem identidade concluiu uma avaliação separada com 3/3 contra random.

## Smoke da demo

```text
$ .venv/bin/python scripts/demo_3v3.py --help
usage: demo_3v3.py [-h] [--politica {random,maxbp,heuristic,ppo}]
                   [--run-dir RUN_DIR] [--partidas PARTIDAS] [--delay DELAY]
                   [--espera ESPERA] [--porta PORTA]
                   {assistir,jogar}

$ .venv/bin/python scripts/demo_3v3.py assistir --politica ppo --run-dir results/runs/3v3-smoke-shaped --porta 8001 --partidas 1 --espera 0 --delay 0
Assista em http://localhost:8001/battle-gen3customgame-4885068
  Turno 1 | swampert (100%) × raikou (100%) | earthquake
  Turno 23 | swampert (0%) × bellossom (73%) | troca:venusaur (forçada)
  Turno 38 | venusaur (90%) × bellossom (49%) | sludgebomb
Fim: SwampertTeam venceu 1/1
```

O modo `jogar` também completou uma partida na porta 8001 com um desafiante automatizado. A demonstração pelo navegador ficou fora do smoke. O treino de 300 mil passos foi estimado a partir das duas medições.
