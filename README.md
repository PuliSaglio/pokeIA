# pokeIA

Agentes de aprendizado por reforço para batalhas Pokémon 1v1 da terceira geração. O agente joga com Swampert fixo no formato `gen3customgame` contra um `RandomPlayer` com um set sorteado por partida.

## Setup

Use Python 3.11. Se precisar recriar a `.venv` a partir da raiz do projeto:

```bash
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python 'poke-env==0.17.*' gymnasium 'stable-baselines3==2.9.*' 'sb3-contrib==2.9.*' tensorboard pytest
```

Em outro terminal, suba a cópia local do Pokémon Showdown:

```bash
cd ~/orca/pokemon-showdown
node pokemon-showdown start --no-security 8000
```

## Treino e testes

```bash
.venv/bin/python train.py --algo qlearning --reward sparse --seed 42 --timesteps 3000
.venv/bin/python train.py --algo dqn --reward sparse --seed 42 --timesteps 3000
.venv/bin/python train.py --algo ppo --reward shaped --seed 42 --timesteps 50000 --name ppo-shaped
.venv/bin/python -m pytest -q tests/
```

Cada execução cria um diretório em `results/runs/` com `config.json`, `episodes.csv`, checkpoints e o modelo final. O Q-Learning salva a tabela em `model.npy` e os metadados em `model.json`. DQN e PPO escrevem o modelo em `model.zip` e os eventos em `tensorboard/`. PPO coleta blocos de 500 passos, então pode ultrapassar o total solicitado até completar o último bloco. A seed controla o sorteio dos sets e as decisões em Python. A aleatoriedade da batalha no Showdown é independente.

## Ambiente

O wrapper usa jogadores do poke-env diretamente. `SinglesEnv` e `SingleAgentWrapper` usam um espaço que inclui trocas, indexam golpes pela ordem interna do poke-env e compartilham a configuração de time entre os dois jogadores internos. A interface deste projeto usa `Discrete(4)`, na ordem Earthquake, Surf, Ice Beam e Toxic. O PPO e o Q-Learning consultam a máscara de ações. Para o DQN, o ambiente substitui uma escolha indisponível por um golpe válido aleatório e conta essas substituições no CSV. Quando só há uma ação forçada fora da lista, o próprio poke-env escolhe a ordem e a máscara aceita os quatro índices.

A observação tem 52 valores. Os quatro slots de memória registram a perda líquida de HP do oponente no turno da última escolha de cada golpe, com piso zero e sentinela −1. Cura, veneno e outros efeitos também influenciam essa medida. No estado tabular, uma escolha de Earthquake sem perda de HP ativa um indicador até o fim do episódio. `--type-multipliers` acrescenta quatro entradas para a ablação no DQN e no PPO, com os multiplicadores de tipo divididos por quatro. A tabela de tipos ignora habilidades como Levitate.

## Avaliação

```bash
.venv/bin/python evaluate.py results/runs/ppo-shaped-50k-final --opponents random maxbp heuristic --episodes 1000
.venv/bin/python evaluate.py results/runs/ppo-shaped-50k-final --force-species chimecho --episodes 200
.venv/bin/python evaluate.py --baseline random maxbp heuristic --episodes 1000
```

A avaliação grava as batalhas em `results/eval/<run>/<oponente>.csv` e atualiza `results/eval/summary.csv` com taxa de vitória, intervalo de Wilson de 95% e uso dos golpes por grupo. Uma espécie forçada recebe seu próprio CSV e suas próprias linhas no resumo. Para a taxa de repetição, o denominador conta golpes executados quando a memória anterior indicava perda zero de HP com Earthquake. O resumo também mede a repetição depois de um evento confirmado de imunidade a Earthquake. Células vazias indicam ausência de amostras.

No treino, `--levitate-share 0.3` sorteia 30% dos episódios do subconjunto Levitate e os demais do pool geral. A avaliação usa o pool geral ou a espécie forçada. `--memory-signal immune` preserva o delta de HP e acrescenta quatro flags de imunidade acumuladas no episódio, a partir dos eventos `-immune` do Showdown. O probe e o demo leem essas opções do run. No demo, selecione o modelo PPO com `--politica ppo --run-dir <run>`.

Treino, avaliação e probe usam por padrão a porta 8000. Defina `POKEIA_SHOWDOWN_PORT` para apontar esses comandos para outra instância local.
