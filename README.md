# pokeIA

Agentes de aprendizado por reforço para batalhas Pokémon da 3ª geração, jogadas no simulador
Pokémon Showdown. Projeto da disciplina Inteligência Artificial para Jogos I.

- **1v1 (experimento principal):** o agente controla um Swampert fixo (Earthquake, Surf, Ice Beam,
  Toxic) contra um oponente sorteado de um pool de 2.243 sets da Gen 3, todos no nível 100.
  Compara **Q-Learning tabular, DQN e PPO**, com 3 seeds cada.
- **3v3 (experimento estendido):** o PPO controla o time Swampert + Charizard + Venusaur
  (`data/team_3v3.txt`) e também precisa decidir quando trocar de Pokémon.

Resultado em uma frase: os três algoritmos aprendem o 1v1 sem receber a tabela de tipos e alcançam
ou passam uma heurística escrita à mão (PPO 91,8%, DQN 91,0%, Q-Learning 88,8% e heurística 88,4%
contra o oponente aleatório). No 3v3, o PPO empata com a heurística (81,0% contra 80,5% contra o
oponente heurístico). A discussão completa está no relatório (`report/relatorio/`).

## Estrutura

| Caminho | Conteúdo |
|---|---|
| `env/` | Ambientes Gymnasium 1v1 e 3v3: observação, recompensa, máscara de ações, memória de imunidade e times. |
| `agents/` | Q-Learning tabular e carregamento das políticas treinadas. |
| `train.py`, `train_3v3.py` | Treino (Q-Learning, DQN e PPO no 1v1; PPO no 3v3). |
| `evaluate.py`, `evaluate_3v3.py` | Avaliação sem exploração contra os oponentes aleatório, maior dano e heurístico. |
| `scripts/` | Avaliação de checkpoints, análises, geração de figuras (`make_figs_*.py`) e demos no navegador (`demo.py`, `demo_3v3.py`). |
| `data/` | Pool de sets dos oponentes e time do agente no 3v3. |
| `results/eval/` | Avaliações batalha a batalha e resumos (`summary.csv`); comandos de cada bateria de treino em `fase*.md` e `3v3/_execucoes/`. |
| `report/relatorio/` | Relatório final (`.docx`) e suas figuras. |
| `report/diario.md`, `report/3v3/diario-3v3.md` | Diários de experimento: cada descoberta, a figura e o comando que a reproduz. |
| `report/lacunas.md`, `report/3v3/lacunas-3v3.md` | Análises de comportamento além da taxa de vitória. |
| `tests/` | Testes do ambiente, da máscara, da memória e do Q-Learning. |

De cada execução de treino, `results/runs/<nome>/` guarda a configuração (`config.json`) e o log
por batalha (`episodes.csv`). Os modelos e checkpoints não estão no repositório, por tamanho; para
recriá-los, rode os comandos de treino abaixo.

## Instalação

Use Python 3.11 e Node.js. Na raiz do projeto:

```bash
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python 'poke-env==0.17.*' gymnasium 'stable-baselines3==2.9.*' 'sb3-contrib==2.9.*' tensorboard pandas matplotlib pytest
```

Em outro terminal, suba uma cópia local do [Pokémon Showdown](https://github.com/smogon/pokemon-showdown):

```bash
cd pokemon-showdown
node pokemon-showdown start --no-security 8000
```

O 1v1 e as demos usam a porta 8000. O treino e a avaliação do 3v3 usam a 8001 (a 8000 fica
reservada para a demo), então suba uma segunda instância para eles:

```bash
node pokemon-showdown start --no-security 8001
```

Para mudar a porta do treino e da avaliação, defina `POKEIA_SHOWDOWN_PORT`.

## Treino

```bash
# 1v1, configuração final (shaped + sinal de imunidade, 300 mil passos)
.venv/bin/python train.py --algo ppo --reward shaped --memory-signal immune --seed 1 --timesteps 300000 --name ppo-shaped-300k-immune-s1
.venv/bin/python train.py --algo dqn --reward shaped --memory-signal immune --seed 1 --timesteps 300000 --name dqn-shaped-300k-immune-s1
.venv/bin/python train.py --algo qlearning --reward shaped --memory-signal immune --seed 1 --timesteps 300000 --name qlearning-shaped-300k-immune-s1

# 3v3 (configuração A; --no-identity gera a configuração C)
.venv/bin/python train_3v3.py --reward shaped --seed 1 --timesteps 300000 --name 3v3-ppo-shaped-id-300k-s1
```

Opções do 1v1:

- `--reward sparse|shaped`: só ±1 no fim da batalha, ou também um bônus por turno pelo saldo de HP.
- `--memory-signal hp_delta|immune`: `immune` acrescenta à observação avisos de imunidade lidos da mensagem `-immune` do Showdown.
- `--levitate-share 0.3`: 30% das batalhas de treino contra Pokémon com Levitate (hipótese H2).
- `--type-multipliers`: acrescenta os multiplicadores de tipo à observação (ablação).

Cada execução cria `results/runs/<nome>/` com `config.json`, `episodes.csv` (uma linha por batalha),
checkpoints a cada 10 mil passos e o modelo final (`model.zip` para DQN e PPO; `model.npy` e
`model.json` para o Q-Learning). A seed controla o sorteio dos oponentes e as decisões em Python;
a aleatoriedade dentro do Showdown não é controlada.

## Avaliação

```bash
# 1.000 batalhas contra cada oponente, sem exploração
.venv/bin/python evaluate.py results/runs/ppo-shaped-300k-immune-s1 --opponents random maxbp heuristic --episodes 1000
.venv/bin/python evaluate.py results/runs/ppo-shaped-300k-immune-s1 --force-species chimecho --episodes 200
.venv/bin/python evaluate.py --baseline random maxbp heuristic --episodes 1000
.venv/bin/python evaluate_3v3.py results/runs/3v3-ppo-shaped-id-300k-s1 --opponents random maxbp heuristic --episodes 1000

# Checkpoints sem exploração (curva de aprendizado real)
.venv/bin/python scripts/eval_checkpoints.py results/runs/ppo-shaped-300k-immune-s1
.venv/bin/python scripts/eval_checkpoints_3v3.py results/runs/3v3-ppo-shaped-id-300k-s1 --opponents random heuristic
```

Os oponentes são sorteados com a mesma seed (42) para todas as políticas, então todas enfrentam os
mesmos adversários na mesma ordem. Os resultados vão para `results/eval/<run>/<oponente>.csv`, e o
resumo (vitória, intervalo de Wilson de 95% e uso dos golpes por grupo de oponente) para
`results/eval/summary.csv` ou `results/eval/3v3/summary.csv`.

As figuras são geradas a partir desses CSVs pelos scripts `scripts/make_figs_*.py`, rodados da raiz.

## Assistir no navegador

```bash
# Dois bots batalham devagar; abra o link impresso no terminal
.venv/bin/python scripts/demo.py assistir --politica ppo --run-dir results/runs/ppo-shaped-300k-immune-s1 --oponente chimecho
.venv/bin/python scripts/demo_3v3.py assistir --politica ppo --run-dir results/runs/3v3-ppo-shaped-id-300k-s1 --lider sceptile

# Você desafia o bot pelo navegador
.venv/bin/python scripts/demo.py jogar --politica ppo --run-dir results/runs/ppo-shaped-300k-immune-s1
```

`--politica` aceita `random`, `maxbp`, `heuristic` e, com `--run-dir`, `ppo` (no 1v1 também `dqn` e `qlearning`).
`scripts/sortear_time.py` sorteia um time do pool no formato de importação do Showdown, para jogar
contra o bot em condições iguais.

## Testes

```bash
.venv/bin/python -m pytest -q tests/
```
