"""Mostra a vitória e os golpes de uma política treinada por grupo."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch  # noqa: E402

from agents.policy import load_policy  # noqa: E402
from env import PokemonEnv  # noqa: E402
from env.groups import GROUPS, opponent_group  # noqa: E402
from env.observation import combatants, observation_options  # noqa: E402
from env.teams import MOVE_IDS  # noqa: E402


def format_uses(counts):
    total = counts.total()
    return " ".join(f"{move}={counts[index]/total:.1%}" for index, move in enumerate(MOVE_IDS))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("episodios", type=int, nargs="?", default=2_000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.episodios < 1:
        parser.error("Informe um número positivo de episódios.")
    torch.set_num_threads(1)
    config, policy = load_policy(args.run_dir)
    env = PokemonEnv(track_move_events=True, **observation_options(config))
    acts, first, after_fail, after_immune = (defaultdict(Counter) for _ in range(4))
    wins, episodes = Counter(), Counter()
    try:
        for episode in range(args.episodios):
            obs, info = env.reset(seed=args.seed if episode == 0 else None)
            _, opponent = combatants(env.battle)
            group = opponent_group(info["especie_oponente"], opponent.types)
            done = False
            first_turn = True
            while not done:
                action = policy(obs, env.action_masks(), env.battle, env.state)
                acts[group][action] += 1
                if first_turn:
                    first[group][action] += 1
                    first_turn = False
                if env.state.move_effects[0] == 0:
                    after_fail[group][action] += 1
                if env.state.move_immunities[0]:
                    after_immune[group][action] += 1
                obs, _, terminated, truncated, info = env.step(action)
                done = terminated or truncated
            episodes[group] += 1
            wins[group] += info["vitoria"]
    finally:
        env.close()
    for group in GROUPS:
        if not episodes[group]:
            continue
        print(
            f"{group:9s} n={episodes[group]:4d} vit={wins[group]/episodes[group]:.1%} | "
            f"todos os turnos {format_uses(acts[group])} | 1º turno {format_uses(first[group])}"
        )
        for description, counts in (
            ("Após perda zero de HP com Earthquake", after_fail[group]),
            ("Após imunidade a Earthquake", after_immune[group]),
        ):
            if counts:
                print(f"  {description} (n={counts.total()})  {format_uses(counts)}")


if __name__ == "__main__":
    main()
