"""Mede a vitória de políticas determinísticas em checkpoints de treino."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import multiprocessing
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import torch  # noqa: E402

from agents.policy import load_policy  # noqa: E402
from env import PokemonEnv  # noqa: E402
from env.observation import observation_options  # noqa: E402
from evaluate import play, wilson, write_csv  # noqa: E402

POINTS = (10_000, 20_000, 30_000, 50_000, 75_000, 100_000, 150_000, 200_000, 250_000, 300_000)
FIELDS = (
    "run", "algo", "seed_treino", "passos", "episodios", "vitorias", "taxa_vitoria",
    "ic95_inferior", "ic95_superior",
)


def select_checkpoints(run_dir, config, points):
    extension = "npy" if config["algo"] == "qlearning" else "zip"
    pattern = re.compile(rf"model_(\d+)_steps\.{extension}")
    candidates = {
        int(match[1]): path
        for path in (run_dir / "checkpoints").glob(f"model_*_steps.{extension}")
        if (match := pattern.fullmatch(path.name))
    }
    final_step = config.get("timesteps_completed", config["timesteps"])
    final_model = run_dir / f"model.{extension}"
    if final_model.is_file():
        candidates[final_step] = final_model
    if not candidates:
        raise ValueError(f"Nenhum modelo disponível em {run_dir}.")
    selected = {}
    for target in points:
        step = min(candidates, key=lambda value: (abs(value - target), value))
        if step != target:
            print(f"{run_dir.name}  {target} → {step} passos", flush=True)
        selected[step] = candidates[step]
    return sorted(selected.items())


def evaluate_run(run_dir, steps, episodes, seed):
    torch.set_num_threads(1)
    config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    checkpoints = select_checkpoints(run_dir, config, steps)
    env = PokemonEnv(track_move_events=True, **observation_options(config))
    try:
        results = []
        for step, path in checkpoints:
            _, choose = load_policy(run_dir, checkpoint=path)
            wins = sum(row["vitoria"] for row in play(env, choose, episodes, seed))
            lower, upper = wilson(wins, episodes)
            results.append(dict(
                run=run_dir.name, algo=config["algo"], seed_treino=config["seed"], passos=step,
                episodios=episodes, vitorias=wins, taxa_vitoria=wins / episodes,
                ic95_inferior=lower, ic95_superior=upper,
            ))
            print(f"{run_dir.name}  {step} passos  {wins}/{episodes} vitórias", flush=True)
        return results
    finally:
        env.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dirs", nargs="+", type=Path)
    parser.add_argument("--steps", nargs="+", type=int, default=POINTS)
    parser.add_argument("--episodes", type=int, default=500)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    parser.add_argument("--out", type=Path, default=Path("results/eval/checkpoints.csv"))
    args = parser.parse_args()
    if min(args.steps) < 1 or args.episodes < 1 or not 0 <= args.seed < 2**32:
        parser.error("Use passos e episódios positivos e uma seed entre 0 e 2³² − 1.")
    run_dirs = [path.resolve() for path in args.run_dirs]
    if len({path.name for path in run_dirs}) != len(run_dirs):
        parser.error("Os diretórios de run precisam ter nomes distintos.")
    if args.jobs == 1:
        batches = [evaluate_run(path, args.steps, args.episodes, args.seed) for path in run_dirs]
    else:
        with ProcessPoolExecutor(
            max_workers=args.jobs, mp_context=multiprocessing.get_context("spawn"),
        ) as executor:
            futures = [executor.submit(
                evaluate_run, path, args.steps, args.episodes, args.seed,
            ) for path in run_dirs]
            batches = [future.result() for future in futures]
    write_csv(args.out, FIELDS, (row for batch in batches for row in batch))


if __name__ == "__main__":
    main()
