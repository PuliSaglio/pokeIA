"""Mede a vitória determinística de checkpoints 3v3 por oponente."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch  # noqa: E402

from env.pokemon_env_3v3 import PokemonEnv3v3  # noqa: E402
from env.pokemon_env import OPPONENT_POLICIES  # noqa: E402
from evaluate import wilson, write_csv  # noqa: E402
from evaluate_3v3 import load_policy, play, read_config  # noqa: E402

FIELDS = (
    "run", "oponente", "algo", "seed_treino", "seed_avaliacao", "opponent_identity", "passos",
    "episodios", "vitorias", "taxa_vitoria", "ic95_inferior", "ic95_superior",
)
CHECKPOINT_NAME = re.compile(r"model_(\d+)_steps\.zip")


def select_checkpoints(run_dir, points):
    config = read_config(run_dir)
    candidates = {
        int(match[1]): path
        for path in (run_dir / "checkpoints").glob("model_*_steps.zip")
        if (match := CHECKPOINT_NAME.fullmatch(path.name))
    }
    final_model = run_dir / "model.zip"
    if final_model.is_file():
        candidates[config.get("timesteps_completed", config["timesteps"])] = final_model
    if not candidates:
        raise ValueError(f"Nenhum modelo disponível em {run_dir}.")
    if points:
        selected = {}
        for target in points:
            step = min(candidates, key=lambda value: (abs(value - target), value))
            if step != target:
                print(f"{run_dir.name}  {target} → {step} passos", flush=True)
            selected[step] = candidates[step]
        candidates = selected
    return sorted(candidates.items())


def evaluate_checkpoint(run_dir, step, path, episodes, seed, opponent="random"):
    torch.set_num_threads(1)
    config, choose = load_policy(run_dir, checkpoint=path)
    env = PokemonEnv3v3(opponent_policy=opponent, opponent_identity=config["opponent_identity"])
    try:
        wins = sum(row["vitoria"] for row, _ in play(env, choose, episodes, seed))
    finally:
        env.close()
    lower, upper = wilson(wins, episodes)
    print(f"{run_dir.name} × {opponent}  {step} passos  {wins}/{episodes} vitórias", flush=True)
    return dict(
        run=run_dir.name, oponente=opponent, algo=config["algo"],
        seed_treino=config["seed"], seed_avaliacao=seed,
        opponent_identity=config["opponent_identity"], passos=step, episodios=episodes,
        vitorias=wins, taxa_vitoria=wins / episodes, ic95_inferior=lower, ic95_superior=upper,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dirs", nargs="+", type=Path)
    parser.add_argument("--steps", nargs="+", type=int, help="Avalia os checkpoints mais próximos.")
    parser.add_argument("--opponents", nargs="+", choices=OPPONENT_POLICIES, default=["random"])
    parser.add_argument("--episodes", type=int, default=500)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--out", type=Path, default=Path("results/eval/3v3/checkpoints.csv"))
    args = parser.parse_args()
    if (args.steps and min(args.steps) < 1) or args.episodes < 1 or not 0 <= args.seed < 2**32:
        parser.error("Use passos e episódios positivos e uma seed entre 0 e 2³² − 1.")
    run_dirs = [path.resolve() for path in args.run_dirs]
    if len({path.name for path in run_dirs}) != len(run_dirs):
        parser.error("Os diretórios de run precisam ter nomes distintos.")
    tasks = [
        (run_dir, step, path, args.episodes, args.seed, opponent)
        for run_dir in run_dirs
        for step, path in select_checkpoints(run_dir, args.steps)
        for opponent in dict.fromkeys(args.opponents)
    ]
    if args.jobs == 1:
        rows = [evaluate_checkpoint(*task) for task in tasks]
    else:
        with ProcessPoolExecutor(
            max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn"),
        ) as executor:
            futures = [executor.submit(evaluate_checkpoint, *task) for task in tasks]
            rows = [future.result() for future in futures]
    write_csv(args.out, FIELDS, rows)


if __name__ == "__main__":
    main()
