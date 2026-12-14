"""Avalia políticas determinísticas e baselines no mesmo pool 3v3."""

import argparse
import csv
import fcntl
import json
from collections import Counter
from pathlib import Path

import numpy as np
import torch
from poke_env.player import SimpleHeuristicsPlayer
from sb3_contrib import MaskablePPO

from env.actions_3v3 import order_to_action
from env.observation import hp_fraction
from env.pokemon_env import OPPONENT_POLICIES
from env.pokemon_env_3v3 import PokemonEnv3v3
from env.teams import BATTLE_FORMAT
from env.teams_3v3 import SLOTS
from evaluate import wilson, write_csv

MOVE_FIELDS = {(slot, index): f"{species}_{move}"
               for slot, (species, moves) in enumerate(SLOTS)
               for index, move in enumerate(moves)}
BATTLE_INFO_FIELDS = (
    "especies_oponente", "vitoria", "turnos", "truncada", "restantes_agente",
    "restantes_oponente", "trocas_voluntarias", "trocas_forcadas", "decisoes",
    "n_acoes_automaticas",
)
BATTLE_FIELDS = ("episodio", *BATTLE_INFO_FIELDS[:-1], *MOVE_FIELDS.values(), BATTLE_INFO_FIELDS[-1])
DECISION_FIELDS = (
    "episodio", "turno", "force_switch", "ativo", "hp_ativo", "especie_oponente",
    "tipos_oponente", "hp_oponente", "acao", "voluntaria", "matchup_ativo",
    "melhor_matchup_reserva", "maior_multiplicador_tipo",
)
SUMMARY_KEYS = ("run", "oponente")
SUMMARY_FIELDS = (
    *SUMMARY_KEYS, "algo", "reward", "opponent_identity", "seed_treino", "seed_avaliacao",
    "timesteps", "episodios", "vitorias", "taxa_vitoria", "ic95_inferior", "ic95_superior",
    "turnos_medios", "restantes_agente_medio", "restantes_oponente_medio",
    "trocas_voluntarias_por_decisao", "truncadas",
)


def read_config(run_dir):
    config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    if config.get("format") != "3v3" or config.get("algo") != "ppo":
        raise ValueError(f"{run_dir} precisa ser um run de PPO 3v3.")
    return config


def load_policy(run_dir, *, checkpoint=None):
    config = read_config(run_dir)
    model = MaskablePPO.load(checkpoint or run_dir / "model.zip", device="cpu")

    def choose(observation, mask, battle):
        action, _ = model.predict(observation, action_masks=mask, deterministic=True)
        return int(action.item()), False

    return config, choose


def baseline_policy(name, seed):
    player = OPPONENT_POLICIES[name](battle_format=BATTLE_FORMAT, start_listening=False)
    if name == "random":
        player.rng.seed(seed + 2)

    def choose(observation, mask, battle):
        return baseline_action(player, mask, battle)

    return {"algo": f"baseline-{name}"}, choose


def baseline_action(player, mask, battle):
    action = order_to_action(player.choose_move(battle), battle.active_pokemon)
    if action is not None and mask[action]:
        return action, False
    return int(np.flatnonzero(mask)[0]), True


def decision_context(battle, episode):
    active, opponent = battle.active_pokemon, battle.opponent_active_pokemon
    matchup = SimpleHeuristicsPlayer._estimate_matchup
    reserves = (mon for mon in battle.team.values() if mon is not active and not mon.fainted)
    types = opponent.types if opponent else ()
    return {
        "episodio": episode,
        "turno": battle.turn,
        "force_switch": int(battle.force_switch),
        "ativo": active.species if active else "",
        "hp_ativo": hp_fraction(active) if active else "",
        "especie_oponente": opponent.species if opponent else "",
        "tipos_oponente": ";".join(kind.name.lower() for kind in types if kind is not None),
        "hp_oponente": hp_fraction(opponent) if opponent else "",
        "matchup_ativo": matchup(active, opponent) if active and opponent else "",
        "melhor_matchup_reserva": max((matchup(mon, opponent) for mon in reserves), default="")
        if opponent else "",
        "maior_multiplicador_tipo": max(
            (opponent.damage_multiplier(move) for move in active.moves.values() if move.base_power > 0),
            default="",
        ) if active and opponent else "",
    }


def play(env, choose, episodes, seed, *, record_decisions=False):
    """Gera as métricas de uma batalha e suas decisões."""
    for episode in range(1, episodes + 1):
        observation, _ = env.reset(seed=seed if episode == 1 else None)
        counts = Counter()
        decisions = []
        while True:
            mask = env.action_masks()
            action, automatic = choose(observation, mask, env.battle)
            if record_decisions:
                context = decision_context(env.battle, episode)
            observation, _, terminated, truncated, info = env.step(action, automatic=automatic)
            counts.update(info["golpes_usados"])
            if record_decisions:
                decisions.append(context | {"acao": info["acao"], "voluntaria": info["voluntaria"]})
            if terminated or truncated:
                break
        yield (
            dict(episodio=episode)
            | {key: info[key] for key in BATTLE_INFO_FIELDS}
            | {field: counts[position] for position, field in MOVE_FIELDS.items()},
            decisions,
        )


def summarize(rows, details):
    episodes = len(rows)
    wins = sum(row["vitoria"] for row in rows)
    lower, upper = wilson(wins, episodes)
    return details | dict(
        episodios=episodes, vitorias=wins, taxa_vitoria=wins / episodes,
        ic95_inferior=lower, ic95_superior=upper,
        turnos_medios=sum(row["turnos"] for row in rows) / episodes,
        restantes_agente_medio=sum(row["restantes_agente"] for row in rows) / episodes,
        restantes_oponente_medio=sum(row["restantes_oponente"] for row in rows) / episodes,
        trocas_voluntarias_por_decisao=(
            sum(row["trocas_voluntarias"] for row in rows) / sum(row["decisoes"] for row in rows)
        ),
        truncadas=sum(row["truncada"] for row in rows),
    )


def upsert_summary(path, summary):
    def key(row):
        return tuple(row[field] for field in SUMMARY_KEYS)

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(".lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        existing = {}
        if path.exists():
            with path.open(newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames != list(SUMMARY_FIELDS):
                    raise ValueError(f"Cabeçalho incompatível em {path}.")
                existing.update((key(row), row) for row in reader)
        existing[key(summary)] = summary
        write_csv(path, SUMMARY_FIELDS, (existing[name] for name in sorted(existing)))


def evaluate(name, config, choose, args):
    for opponent in args.opponents:
        env = PokemonEnv3v3(
            opponent_policy=opponent, opponent_identity=config.get("opponent_identity", True),
        )
        battles = []

        def decision_rows():
            for battle, decisions in play(env, choose, args.episodes, args.seed, record_decisions=True):
                battles.append(battle)
                yield from decisions

        output = args.out / name
        try:
            write_csv(output / f"{opponent}-decisoes.csv", DECISION_FIELDS, decision_rows())
        finally:
            env.close()
        write_csv(output / f"{opponent}.csv", BATTLE_FIELDS, battles)
        details = dict(
            run=name, oponente=opponent, algo=config["algo"], reward=config.get("reward", ""),
            opponent_identity=config.get("opponent_identity", ""), seed_treino=config.get("seed", ""),
            seed_avaliacao=args.seed, timesteps=config.get("timesteps_completed", config.get("timesteps", "")),
        )
        summary = summarize(battles, details)
        upsert_summary(args.out / "summary.csv", summary)
        print(f"{name} × {opponent}  {summary['vitorias']}/{args.episodes} vitórias", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dirs", nargs="*", type=Path)
    parser.add_argument("--baseline", nargs="+", choices=OPPONENT_POLICIES, default=[])
    parser.add_argument("--opponents", nargs="+", choices=OPPONENT_POLICIES,
                        default=list(OPPONENT_POLICIES))
    parser.add_argument("--episodes", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("results/eval/3v3"))
    args = parser.parse_args()
    if not args.run_dirs and not args.baseline:
        parser.error("Informe um diretório de run ou --baseline.")
    if args.episodes < 1 or not 0 <= args.seed < 2**32:
        parser.error("Use episodes positivo e uma seed entre 0 e 2³² − 1.")
    torch.set_num_threads(1)
    for run_dir in args.run_dirs:
        evaluate(run_dir.resolve().name, *load_policy(run_dir), args)
    for name in args.baseline:
        evaluate(f"baseline-{name}", *baseline_policy(name, args.seed), args)


if __name__ == "__main__":
    main()
