"""Avalia políticas e baselines no mesmo pool de batalhas 1v1."""

import argparse
import csv
import fcntl
import math
import os
from collections import Counter
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import torch
from poke_env.battle import Move
from poke_env.data import to_id_str

from agents.policy import TabularPolicy, load_policy
from agents.q_learning import TABLE_SHAPE
from env import PokemonEnv
from env.groups import GROUPS, opponent_group
from env.move_events import MOVE_INDEX
from env.observation import combatants, observation_options
from env.pokemon_env import OPPONENT_POLICIES
from env.teams import BATTLE_FORMAT, MOVE_IDS, POOL, pool_for_species

EQ = MOVE_INDEX["earthquake"]
REPEAT_FIELDS = (
    "golpes_apos_falha_eq", "eq_apos_falha",
    "golpes_apos_imunidade_eq", "eq_apos_imunidade",
)
IMMUNITY_FIELDS = ("imunidade_observada", "imunidade_eq_observada")
BATTLE_FIELDS = (
    "episodio", "especie_oponente", "grupo", "vitoria", "turnos",
    *MOVE_IDS, *REPEAT_FIELDS, *IMMUNITY_FIELDS,
)
TABULAR_COUNTS = (
    "decisoes", "decisoes_q_zero", "eq_q_zero", "eq_q_zero_apos_imunidade",
)
TABULAR_FIELDS = (*TABULAR_COUNTS, "estados_tabulares")
SUMMARY_KEYS = ("run", "oponente", "amostra", "grupo")
SUMMARY_FIELDS = (
    *SUMMARY_KEYS, "algo", "reward", "seed_treino", "seed_avaliacao", "timesteps",
    "levitate_share", "memory_signal", "episodios", "vitorias", "taxa_vitoria",
    "ic95_inferior", "ic95_superior", "golpes",
    *(f"uso_{move}" for move in MOVE_IDS),
    "golpes_apos_falha_eq", "eq_apos_falha", "taxa_eq_apos_falha",
    "golpes_apos_imunidade_eq", "eq_apos_imunidade", "taxa_eq_apos_imunidade",
    "episodios_com_imunidade", "episodios_com_imunidade_eq",
    "episodios_chimecho", "vitorias_chimecho", "taxa_vitoria_chimecho",
)


def baseline_policy(name, seed):
    player = OPPONENT_POLICIES[name](battle_format=BATTLE_FORMAT, start_listening=False)
    if name == "random":
        player.rng.seed(seed + 2)

    def choose(observation, mask, battle, state):
        order = player.choose_move(battle)
        move = getattr(order, "order", None)
        if isinstance(move, Move) and move.id in MOVE_INDEX and mask[MOVE_INDEX[move.id]]:
            return MOVE_INDEX[move.id]
        # Ordens forçadas do Showdown são delegadas ao ambiente.
        return int(np.flatnonzero(mask)[0])

    return {"algo": f"baseline-{name}"}, choose


def play(env, choose, episodes, seed):
    tabular = isinstance(choose, TabularPolicy)
    for episode in range(1, episodes + 1):
        obs, initial = env.reset(seed=seed if episode == 1 else None)
        _, opponent = combatants(env.battle)
        group = opponent_group(initial["especie_oponente"], opponent.types)
        counts = Counter()
        states = set()
        done = False
        while not done:
            mask = env.action_masks()
            hp_failure = env.state.move_effects[EQ] == 0
            confirmed_immunity = env.state.move_immunities[EQ]
            if tabular:
                action, index, values = choose.decision(mask, env.battle, env.state)
                states.add(int(np.ravel_multi_index(index, TABLE_SHAPE[:-1])))
                counts["decisoes"] += 1
                if not values.any():
                    counts["decisoes_q_zero"] += 1
                    counts["eq_q_zero"] += int(action == EQ)
                    counts["eq_q_zero_apos_imunidade"] += int(action == EQ and confirmed_immunity)
            else:
                action = choose(obs, mask, env.battle, env.state)
            obs, _, terminated, truncated, info = env.step(action)
            done = terminated or truncated
            used = info["golpes_usados"]
            counts.update(MOVE_IDS[index] for index in used)
            if hp_failure:
                counts["golpes_apos_falha_eq"] += len(used)
                counts["eq_apos_falha"] += used.count(EQ)
            if confirmed_immunity:
                counts["golpes_apos_imunidade_eq"] += len(used)
                counts["eq_apos_imunidade"] += used.count(EQ)
        row = {
            "episodio": episode,
            "grupo": group,
            "especie_oponente": initial["especie_oponente"],
            "vitoria": info["vitoria"],
            "turnos": info["turnos"],
            **{key: counts[key] for key in (*MOVE_IDS, *REPEAT_FIELDS)},
            "imunidade_observada": int(env.state.move_immunities.any()),
            "imunidade_eq_observada": int(env.state.move_immunities[EQ]),
        }
        if tabular:
            row.update({key: counts[key] for key in TABULAR_COUNTS})
            row["estados_tabulares"] = " ".join(map(str, sorted(states)))
        yield row


def ratio(numerator, denominator):
    return numerator / denominator if denominator else ""


def wilson(wins, episodes):
    """Calcula o intervalo bilateral de Wilson para 95%."""
    if not episodes:
        return "", ""
    p = wins / episodes
    z = 1.959963984540054
    scale = 1 + z**2 / episodes
    center = (p + z**2 / (2 * episodes)) / scale
    radius = z * math.sqrt((p * (1 - p) + z**2 / (4 * episodes)) / episodes) / scale
    return max(0.0, center - radius), min(1.0, center + radius)


def summarize(rows, details):
    for group in ("geral", *GROUPS):
        battles = rows if group == "geral" else [row for row in rows if row["grupo"] == group]
        totals = Counter()
        chimecho = []
        for row in battles:
            totals.update({
                key: row[key] for key in ("vitoria", *MOVE_IDS, *REPEAT_FIELDS, *IMMUNITY_FIELDS)
            })
            if row["especie_oponente"] == "chimecho":
                chimecho.append(row["vitoria"])
        lower, upper = wilson(totals["vitoria"], len(battles))
        moves = sum(totals[move] for move in MOVE_IDS)
        yield {
            **details, "grupo": group, "episodios": len(battles), "vitorias": totals["vitoria"],
            "taxa_vitoria": ratio(totals["vitoria"], len(battles)),
            "ic95_inferior": lower, "ic95_superior": upper,
            "golpes": moves, **{f"uso_{move}": ratio(totals[move], moves) for move in MOVE_IDS},
            "golpes_apos_falha_eq": totals["golpes_apos_falha_eq"],
            "eq_apos_falha": totals["eq_apos_falha"],
            "taxa_eq_apos_falha": ratio(totals["eq_apos_falha"], totals["golpes_apos_falha_eq"]),
            "golpes_apos_imunidade_eq": totals["golpes_apos_imunidade_eq"],
            "eq_apos_imunidade": totals["eq_apos_imunidade"],
            "taxa_eq_apos_imunidade": ratio(
                totals["eq_apos_imunidade"], totals["golpes_apos_imunidade_eq"]
            ),
            "episodios_com_imunidade": totals["imunidade_observada"],
            "episodios_com_imunidade_eq": totals["imunidade_eq_observada"],
            "episodios_chimecho": len(chimecho),
            "vitorias_chimecho": sum(chimecho),
            "taxa_vitoria_chimecho": ratio(sum(chimecho), len(chimecho)),
        }


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(
        mode="w", newline="", encoding="utf-8", dir=path.parent, delete=False,
    ) as file:
        temporary = Path(file.name)
        try:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
            file.flush()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def upsert_summary(path, summary):
    def key(row):
        return tuple(row[field] for field in SUMMARY_KEYS)

    with path.with_suffix(".lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        existing = {}
        if path.exists():
            with path.open(newline="", encoding="utf-8") as file:
                existing.update((key(row), row) for row in csv.DictReader(file))
        existing.update((key(row), row) for row in summary)
        write_csv(path, SUMMARY_FIELDS, (existing[name] for name in sorted(existing)))


def evaluate(name, config, choose, args):
    pool = pool_for_species(args.force_species) if args.force_species else POOL
    sample = to_id_str(args.force_species) if args.force_species else "pool"
    for opponent in args.opponents:
        env = PokemonEnv(
            opponent_policy=opponent, opponent_pool=pool,
            track_move_events=True, **observation_options(config),
        )
        try:
            battles = list(play(env, choose, args.episodes, args.seed))
        finally:
            env.close()
        suffix = "" if sample == "pool" else f"-{sample}"
        fields = BATTLE_FIELDS
        if isinstance(choose, TabularPolicy):
            fields += TABULAR_FIELDS
        write_csv(args.out / name / f"{opponent}{suffix}.csv", fields, battles)
        details = dict(
            run=name, oponente=opponent, amostra=sample, algo=config["algo"],
            reward=config.get("reward", ""), seed_treino=config.get("seed", ""),
            seed_avaliacao=args.seed, timesteps=config.get("timesteps", ""),
            levitate_share=config.get("levitate_share", ""),
            memory_signal=config.get("memory_signal", "hp_delta"),
        )
        summary = list(summarize(battles, details))
        upsert_summary(args.out / "summary.csv", summary)
        print(
            f"{name} × {opponent} ({sample})  "
            f"{summary[0]['vitorias']}/{args.episodes} vitórias",
            flush=True,
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dirs", nargs="*", type=Path)
    parser.add_argument("--baseline", nargs="+", choices=OPPONENT_POLICIES, default=[])
    parser.add_argument("--opponents", nargs="+", choices=OPPONENT_POLICIES,
                        default=list(OPPONENT_POLICIES))
    parser.add_argument("--episodes", type=int, default=1_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("results/eval"))
    parser.add_argument("--force-species")
    args = parser.parse_args()
    if not args.run_dirs and not args.baseline:
        parser.error("Informe um diretório de run ou --baseline.")
    if args.episodes < 1 or not 0 <= args.seed < 2**32:
        parser.error("Use episodes positivo e uma seed entre 0 e 2³² − 1.")
    if args.force_species:
        try:
            pool_for_species(args.force_species)
        except ValueError as error:
            parser.error(str(error))
    torch.set_num_threads(1)
    for run_dir in args.run_dirs:
        evaluate(run_dir.resolve().name, *load_policy(run_dir), args)
    for name in args.baseline:
        evaluate(f"baseline-{name}", *baseline_policy(name, args.seed), args)


if __name__ == "__main__":
    main()
