"""Treina MaskablePPO em batalhas 3v3 e registra cada episódio."""

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

import torch
from sb3_contrib import MaskablePPO
from stable_baselines3.common.callbacks import CheckpointCallback
from stable_baselines3.common.monitor import Monitor

from env.actions_3v3 import action_layout
from env.pokemon_env_3v3 import PokemonEnv3v3
from env.reward import REWARDS
from env.teams import BATTLE_FORMAT
from env.teams_3v3 import AGENT_TEAM
from train import EpisodeCallback

CHECKPOINT_EVERY = 10_000
HYPERPARAMETERS = dict(
    learning_rate=3e-4, n_steps=2048, batch_size=256, n_epochs=5, gamma=0.99,
    gae_lambda=0.95, ent_coef=0.01, policy_kwargs={"net_arch": [128, 128]}, device="cpu",
)
EPISODE_FIELDS = (
    "episodio", "timestep", "recompensa", "vitoria", "turnos", "truncada",
    "restantes_agente", "restantes_oponente", "trocas_voluntarias", "trocas_forcadas",
    "especies_oponente", "n_acoes_invalidas", "n_acoes_automaticas",
)


class EpisodeLog:
    def __init__(self, file):
        self.file = file
        self.writer = csv.DictWriter(file, fieldnames=EPISODE_FIELDS)
        self.writer.writeheader()
        self.episodes = 0

    def write(self, timestep, reward, info):
        self.episodes += 1
        self.writer.writerow(
            dict(episodio=self.episodes, timestep=timestep, recompensa=reward)
            | {key: info[key] for key in EPISODE_FIELDS[3:]}
        )
        self.file.flush()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reward", choices=REWARDS, default="sparse")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timesteps", type=int, default=50_000)
    parser.add_argument("--no-identity", action="store_true")
    parser.add_argument(
        "--opponent", choices=("random", "heuristic"), default="random",
        help="Política do oponente durante o treino.",
    )
    parser.add_argument("--name", help="Nome único com prefixo 3v3- em results/runs/")
    args = parser.parse_args()
    if args.timesteps < 1 or not 0 <= args.seed < 2**32:
        parser.error("Use timesteps positivo e uma seed entre 0 e 2³² − 1.")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    name = args.name or f"3v3-ppo-{args.reward}-{args.seed}-{timestamp}"
    if not name.startswith("3v3-") or Path(name).name != name:
        parser.error("--name deve ser um nome de diretório simples com prefixo 3v3-.")
    output = Path(__file__).resolve().parent / "results" / "runs" / name
    env = PokemonEnv3v3(
        args.reward, opponent_identity=not args.no_identity, opponent_policy=args.opponent,
    )
    try:
        try:
            output.mkdir(parents=True)
        except FileExistsError:
            parser.error(f"Já existe uma execução com o nome {name}.")
        (output / "checkpoints").mkdir()
        config_path = output / "config.json"
        config = dict(
            name=name, format="3v3", algo="ppo", reward=args.reward, seed=args.seed,
            timesteps=args.timesteps, battle_format=BATTLE_FORMAT,
            opponent_identity=not args.no_identity, opponent_policy=args.opponent, team=AGENT_TEAM,
            actions=action_layout(), checkpoint_every=CHECKPOINT_EVERY,
            hyperparameters=HYPERPARAMETERS,
        )
        config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        torch.set_num_threads(1)
        with (output / "episodes.csv").open("w", newline="", encoding="utf-8") as file:
            log = EpisodeLog(file)
            start = perf_counter()
            model = MaskablePPO(
                "MlpPolicy", Monitor(env), seed=args.seed, **HYPERPARAMETERS,
            )
            model.learn(
                total_timesteps=args.timesteps,
                callback=[
                    EpisodeCallback(log),
                    CheckpointCallback(
                        save_freq=CHECKPOINT_EVERY, save_path=str(output / "checkpoints"),
                        name_prefix="model",
                    ),
                ],
            )
            model.save(output / "model")
            elapsed = perf_counter() - start
    finally:
        env.close()
    timesteps = model.num_timesteps
    config.update(timesteps_completed=timesteps, episodes_completed=log.episodes, elapsed_seconds=elapsed)
    config_path.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
    print(
        f"{output}\n{timesteps} passos e {log.episodes} episódios em {elapsed:.2f} s "
        f"({timesteps / elapsed:.2f} passos/s, {log.episodes / elapsed:.2f} episódios/s)",
        flush=True,
    )


if __name__ == "__main__":
    main()
