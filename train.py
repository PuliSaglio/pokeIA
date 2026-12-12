"""Treina um agente 1v1 e registra cada batalha concluída."""

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

import torch
from sb3_contrib import MaskablePPO
from stable_baselines3 import DQN
from stable_baselines3.common.callbacks import BaseCallback, CheckpointCallback
from stable_baselines3.common.monitor import Monitor

from agents.q_learning import MEMORY_BITS, QLearning, discretize
from env import PokemonEnv
from env.observation import MEMORY_SIGNALS, observation_options
from env.reward import REWARDS
from env.teams import BATTLE_FORMAT, MOVE_IDS

HYPERPARAMETERS = {
    "qlearning": dict(
        alpha=0.15, gamma=0.98, epsilon_start=1.0, epsilon_end=0.05,
        exploration_fraction=0.65,
    ),
    "dqn": dict(
        learning_rate=3e-4, buffer_size=50_000, learning_starts=500, batch_size=64,
        gamma=0.98, train_freq=4, gradient_steps=1, target_update_interval=1_000,
        exploration_fraction=0.65, exploration_final_eps=0.05,
        policy_kwargs={"net_arch": [64, 64]}, device="cpu",
    ),
    "ppo": dict(
        learning_rate=3e-4, n_steps=500, batch_size=100, n_epochs=5, gamma=0.98,
        gae_lambda=0.95, ent_coef=0.015,
        policy_kwargs={"net_arch": [64, 64]}, device="cpu",
    ),
}
EPISODE_FIELDS = (
    "episodio", "timestep", "recompensa", "vitoria", "turnos", "especie_oponente",
    "n_acoes_invalidas",
)
INFO_FIELDS = EPISODE_FIELDS[3:]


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
            | {key: info[key] for key in INFO_FIELDS}
        )
        self.file.flush()


class EpisodeCallback(BaseCallback):
    def __init__(self, log):
        super().__init__()
        self.episode_log = log

    def _on_step(self):
        for info in self.locals["infos"]:
            if "episode" in info:
                self.episode_log.write(self.num_timesteps, info["episode"]["r"], info)
        return True


def train_qlearning(env, args, output, log, checkpoint_every):
    agent = QLearning(
        seed=args.seed, timesteps=args.timesteps, memory_signal=args.memory_signal,
        **HYPERPARAMETERS["qlearning"],
    )
    env.reset(seed=args.seed)
    state = discretize(env.battle, env.state)
    episode_reward = 0.0
    for timestep in range(1, args.timesteps + 1):
        action = agent.select(state, env.action_masks(), timestep - 1)
        _, reward, terminated, truncated, info = env.step(action)
        done = terminated or truncated
        episode_reward += reward
        next_state = None if terminated else discretize(env.battle, env.state)
        agent.update(state, action, reward, next_state, env.action_masks())
        state = next_state
        if done:
            log.write(timestep, episode_reward, info)
            episode_reward = 0.0
            if timestep < args.timesteps:
                env.reset()
                state = discretize(env.battle, env.state)
        if timestep % checkpoint_every == 0:
            agent.save(output / "checkpoints" / f"model_{timestep}_steps.npy")
    agent.save(output / "model.npy")
    return args.timesteps


def train_sb3(env, args, output, log, checkpoint_every):
    torch.set_num_threads(1)
    monitored = Monitor(env)
    algo_cls = {"dqn": DQN, "ppo": MaskablePPO}[args.algo]
    model = algo_cls(
        "MlpPolicy", monitored, seed=args.seed, tensorboard_log=str(output / "tensorboard"),
        **HYPERPARAMETERS[args.algo],
    )
    model.learn(
        total_timesteps=args.timesteps,
        callback=[
            EpisodeCallback(log),
            CheckpointCallback(save_freq=checkpoint_every, save_path=str(output / "checkpoints"),
                               name_prefix="model", save_replay_buffer=args.algo == "dqn"),
        ],
    )
    model.save(output / "model")
    return model.num_timesteps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--algo", choices=HYPERPARAMETERS, required=True)
    parser.add_argument("--reward", choices=REWARDS, default="sparse")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--timesteps", type=int, default=50_000)
    parser.add_argument("--type-multipliers", action="store_true")
    parser.add_argument("--levitate-share", type=float, default=0)
    parser.add_argument("--memory-signal", choices=MEMORY_SIGNALS, default="hp_delta")
    parser.add_argument("--name", help="Nome único da execução em results/runs/")
    args = parser.parse_args()
    if args.timesteps < 1 or not 0 <= args.seed < 2**32:
        parser.error("Use timesteps positivo e uma seed entre 0 e 2³² − 1.")
    if not 0 <= args.levitate_share <= 1:
        parser.error("--levitate-share deve estar entre 0 e 1.")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    name = args.name or f"{args.algo}-{args.reward}-{args.seed}-{timestamp}"
    if name in (".", "..") or Path(name).name != name:
        parser.error("--name deve ser um nome de diretório simples.")
    output = Path(__file__).resolve().parent / "results" / "runs" / name
    try:
        output.mkdir(parents=True)
    except FileExistsError:
        parser.error(f"Já existe uma execução com o nome {name}.")
    (output / "checkpoints").mkdir()

    checkpoint_every = min(10_000, args.timesteps)
    config = {
        "name": name,
        "algo": args.algo,
        "reward": args.reward,
        "seed": args.seed,
        "timesteps": args.timesteps,
        "battle_format": BATTLE_FORMAT,
        "include_type_multipliers": args.type_multipliers,
        "levitate_share": args.levitate_share,
        "memory_signal": args.memory_signal,
        "actions": list(MOVE_IDS),
        "checkpoint_every": checkpoint_every,
        "hyperparameters": HYPERPARAMETERS[args.algo],
    }
    if args.algo == "qlearning":
        config["state_memory_bit"] = MEMORY_BITS[args.memory_signal]
    (output / "config.json").write_text(json.dumps(config, indent=2) + "\n")
    env = PokemonEnv(args.reward, levitate_share=args.levitate_share, **observation_options(config))
    try:
        with (output / "episodes.csv").open("w", newline="", encoding="utf-8") as file:
            log = EpisodeLog(file)
            start = perf_counter()
            train = train_qlearning if args.algo == "qlearning" else train_sb3
            timesteps = train(env, args, output, log, checkpoint_every)
            elapsed = perf_counter() - start
    finally:
        env.close()
    config.update(timesteps_completed=timesteps, episodes_completed=log.episodes, elapsed_seconds=elapsed)
    (output / "config.json").write_text(json.dumps(config, indent=2) + "\n")
    print(
        f"{output}\n{timesteps} passos e {log.episodes} episódios em {elapsed:.2f} s "
        f"({timesteps / elapsed:.2f} passos/s, {log.episodes / elapsed:.2f} episódios/s)",
        flush=True,
    )


if __name__ == "__main__":
    main()
