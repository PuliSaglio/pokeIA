"""Mede trocas, primeiros contatos e dificuldade por espécie no 3v3."""

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from math import prod
from pathlib import Path
from statistics import mean, stdev
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from poke_env.battle import PokemonType  # noqa: E402
from poke_env.data import GenData, to_id_str  # noqa: E402
from poke_env.player import SimpleHeuristicsPlayer  # noqa: E402

from env.groups import GROUPS, opponent_group  # noqa: E402
from env.teams_3v3 import POKEDEX, SLOTS, SPECIES  # noqa: E402
from evaluate import write_csv  # noqa: E402

EVAL_DIR = Path("results/eval/3v3")
OPPONENTS = ("random", "maxbp", "heuristic")
CONFIG_PREFIX = {
    "A": "3v3-ppo-shaped-id-300k",
    "B": "3v3-ppo-sparse-id-300k",
    "C": "3v3-ppo-shaped-noid-300k",
}
# Extra treinado contra o heurístico: fica fora das figuras 01–09 e do relatório principal.
EXTRA_PREFIX = {"D": "3v3-ppo-shaped-noid-vsheur-300k"}
BASELINES = ("baseline-random", "baseline-maxbp", "baseline-heuristic")
TYPE_CHART = GenData.from_gen(3).type_chart
THRESHOLD = SimpleHeuristicsPlayer.SWITCH_OUT_MATCHUP_THRESHOLD
NAMED_CASES = {
    "swampert": frozenset(("grass",)),
    "charizard": frozenset(("water", "rock", "electric")),
    "venusaur": frozenset(("fire", "flying", "ice", "psychic")),
}
ACTIONS = (
    *dict.fromkeys(move for _, moves in SLOTS for move in moves),
    *(f"troca:{species}" for species in SPECIES), "outra",
)
ACTION_FIELDS = tuple(f"acao_{action}" for action in ACTIONS)
MIN_SPECIES_BATTLES = 30
KEYS = ("run", "configuracao", "oponente")
SWITCH_FIELDS = (
    *KEYS, "recorte", "decisoes", "trocas", "taxa_troca", "decisoes_desvantagem",
    "trocas_desvantagem", "taxa_troca_desvantagem", "decisoes_sem_desvantagem",
    "trocas_sem_desvantagem", "taxa_troca_sem_desvantagem", "fracao_trocas_em_desvantagem",
    "trocas_com_reserva_avaliavel", "trocas_reserva_melhor", "fracao_reserva_melhor",
    "episodios", "turnos_medios", "restantes_agente_medio", "restantes_oponente_medio",
    "truncadas", *ACTION_FIELDS,
)
CONTACT_FIELDS = (
    *KEYS, "grupo", "primeiros_contatos", "contatos_com_imunidade_e_earthquake",
    "earthquake_sem_efeito", "taxa_sem_efeito_por_contato",
    "taxa_sem_efeito_quando_exposto", "decisoes", "toxic", "taxa_toxic",
    "sleep_powder", "taxa_sleep_powder", *ACTION_FIELDS,
)
SPECIES_FIELDS = (
    *KEYS, "nivel", "especie", "seeds", "batalhas", "batalhas_min_por_seed",
    "vitorias", "taxa_vitoria", "desvio_entre_seeds",
)


def configuration(run):
    for config, prefix in (CONFIG_PREFIX | EXTRA_PREFIX).items():
        if re.fullmatch(rf"{prefix}-s\d+", run):
            return config
    return "Smoke" if run == "3v3-smoke-shaped" else run


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as file:
        yield from csv.DictReader(file)


def fraction(numerator, denominator):
    return numerator / denominator if denominator else ""


@lru_cache(maxsize=None)
def species_types(species):
    return tuple(PokemonType.from_name(kind) for kind in POKEDEX[species]["types"])


@lru_cache(maxsize=None)
def logged_types(names):
    return tuple(PokemonType.from_name(kind) for kind in names.split(";") if kind)


def damage_multiplier(attacking, defending):
    return prod(attacking.damage_multiplier(kind, type_chart=TYPE_CHART) for kind in defending)


@lru_cache(maxsize=None)
def type_disadvantage(active, opponent_types):
    own_types = species_types(active)
    return any(damage_multiplier(kind, own_types) >= 2 for kind in logged_types(opponent_types))


@lru_cache(maxsize=None)
def contact_group(species, opponent_types):
    types = logged_types(opponent_types)
    abilities = {to_id_str(value) for value in POKEDEX[species]["abilities"].values()}
    immune = PokemonType.FLYING in types or abilities == {"levitate"}
    return opponent_group(species, types), immune


def matchup_mon(species, types, hp):
    return SimpleNamespace(
        types=types, base_stats=POKEDEX[species]["baseStats"], current_hp_fraction=hp,
        damage_multiplier=lambda attacking: damage_multiplier(attacking, types),
    )


def better_reserve(row, hp_seen):
    """Estima a reserva com o último HP ativo observado, ou HP cheio."""
    value = row["matchup_ativo"]
    reserve = row["acao"].removeprefix("troca:")
    if not value or reserve not in SPECIES or not row["tipos_oponente"] or not row["hp_oponente"]:
        return None
    mon = matchup_mon(reserve, species_types(reserve), hp_seen.get(reserve, 1.0))
    opp = matchup_mon(
        row["especie_oponente"], logged_types(row["tipos_oponente"]), float(row["hp_oponente"]),
    )
    score = SimpleHeuristicsPlayer._estimate_matchup(mon, opp)
    return score > float(value) + 1e-12


def decision_count(counts, voluntary, better):
    counts["decisoes"] += 1
    counts["trocas"] += voluntary
    if better is not None:
        counts["reserva_avaliavel"] += 1
        counts["reserva_melhor"] += better


def context_count(counts, disadvantage, voluntary):
    key = "desvantagem" if disadvantage else "sem_desvantagem"
    counts[f"decisoes_{key}"] += 1
    counts[f"trocas_{key}"] += voluntary


def action_columns(counts):
    return {f"acao_{action}": counts[action] for action in ACTIONS}


def analyze_decisions(path):
    contexts = defaultdict(Counter)
    contacts = defaultdict(Counter)
    decisions_by_episode = Counter()
    last_episode = None
    for row in read_csv(path):
        episode = int(row["episodio"])
        if episode != last_episode:
            if last_episode is not None and episode <= last_episode:
                raise ValueError(f"Episódios fora de ordem em {path}: {episode}")
            hp_seen, seen = {}, set()
            last_episode = episode
        decisions_by_episode[episode] += 1
        active, species, types = row["ativo"], row["especie_oponente"], row["tipos_oponente"]
        if active and row["hp_ativo"]:
            hp_seen[active] = float(row["hp_ativo"])
        if int(row["force_switch"]):
            continue

        voluntary = int(row["voluntaria"])
        action = row["acao"] if row["acao"] in ACTIONS else "outra"
        better = better_reserve(row, hp_seen) if voluntary else None
        decision_count(contexts["geral"], voluntary, better)
        if row["matchup_ativo"]:
            decision_count(contexts["heuristica"], voluntary, better)
            context_count(contexts["heuristica"], float(row["matchup_ativo"]) < THRESHOLD, voluntary)
        if active in SPECIES and types:
            decision_count(contexts["tipo"], voluntary, better)
            context_count(contexts["tipo"], type_disadvantage(active, types), voluntary)
            if NAMED_CASES[active].intersection(types.split(";")):
                case = contexts[active]
                decision_count(case, voluntary, better)
                case[action] += 1

        if not species:
            continue
        group, immune = contact_group(species, types)
        first = species not in seen
        seen.add(species)
        for key in ("geral", group):
            counts = contacts[key]
            counts["decisoes"] += 1
            counts["toxic"] += action == "toxic"
            counts["sleep_powder"] += action == "sleeppowder"
            if first:
                exposed = immune and active in ("swampert", "charizard")
                counts["primeiros_contatos"] += 1
                counts["expostos"] += exposed
                counts["sem_efeito"] += exposed and action == "earthquake"
                counts[f"primeira_{action}"] += 1
    return contexts, contacts, decisions_by_episode


def switch_rows(details, contexts, battles):
    for section in ("geral", "heuristica", "tipo", *SPECIES):
        counts = contexts[section]
        row = details | dict(
            recorte=section, decisoes=counts["decisoes"], trocas=counts["trocas"],
            taxa_troca=fraction(counts["trocas"], counts["decisoes"]),
            trocas_com_reserva_avaliavel=counts["reserva_avaliavel"],
            trocas_reserva_melhor=counts["reserva_melhor"],
            fracao_reserva_melhor=fraction(counts["reserva_melhor"], counts["reserva_avaliavel"]),
        )
        if section in ("heuristica", "tipo"):
            for key in ("desvantagem", "sem_desvantagem"):
                decisions, switches = counts[f"decisoes_{key}"], counts[f"trocas_{key}"]
                row.update({
                    f"decisoes_{key}": decisions, f"trocas_{key}": switches,
                    f"taxa_troca_{key}": fraction(switches, decisions),
                })
            row["fracao_trocas_em_desvantagem"] = fraction(counts["trocas_desvantagem"], counts["trocas"])
        elif section == "geral":
            row.update(
                episodios=len(battles), turnos_medios=mean(int(row["turnos"]) for row in battles),
                restantes_agente_medio=mean(int(row["restantes_agente"]) for row in battles),
                restantes_oponente_medio=mean(int(row["restantes_oponente"]) for row in battles),
                truncadas=sum(int(row["truncada"]) for row in battles),
            )
        else:
            row.update(action_columns(counts))
        yield row


def contact_rows(details, contacts):
    for group in ("geral", *GROUPS):
        counts = contacts[group]
        yield details | dict(
            grupo=group, primeiros_contatos=counts["primeiros_contatos"],
            contatos_com_imunidade_e_earthquake=counts["expostos"],
            earthquake_sem_efeito=counts["sem_efeito"],
            taxa_sem_efeito_por_contato=fraction(counts["sem_efeito"], counts["primeiros_contatos"]),
            taxa_sem_efeito_quando_exposto=fraction(counts["sem_efeito"], counts["expostos"]),
            decisoes=counts["decisoes"], toxic=counts["toxic"],
            taxa_toxic=fraction(counts["toxic"], counts["decisoes"]),
            sleep_powder=counts["sleep_powder"],
            taxa_sleep_powder=fraction(counts["sleep_powder"], counts["decisoes"]),
        ) | {f"acao_{action}": counts[f"primeira_{action}"] for action in ACTIONS}


def species_rows(details, battles):
    episodes, wins = Counter(), Counter()
    for row in battles:
        for species in set(row["especies_oponente"].split(";")) - {""}:
            episodes[species] += 1
            wins[species] += int(row["vitoria"])
    for species, total in sorted(episodes.items()):
        yield details | dict(
            nivel="run", especie=species, seeds=1, batalhas=total, batalhas_min_por_seed=total,
            vitorias=wins[species], taxa_vitoria=wins[species] / total,
        )


def aggregate_species(rows):
    groups = defaultdict(list)
    runs = defaultdict(set)
    for row in rows:
        runs[row["configuracao"], row["oponente"]].add(row["run"])
        groups[row["configuracao"], row["oponente"], row["especie"]].append(row)
    for (config, opponent, species), subset in sorted(groups.items()):
        total = sum(row["batalhas"] for row in subset)
        if total < MIN_SPECIES_BATTLES or len(subset) != len(runs[config, opponent]):
            continue
        rates = [row["taxa_vitoria"] for row in subset]
        yield dict(
            run="", configuracao=config, oponente=opponent, nivel="configuracao",
            especie=species, seeds=len(subset), batalhas=total,
            batalhas_min_por_seed=min(row["batalhas"] for row in subset),
            vitorias=sum(row["vitorias"] for row in subset), taxa_vitoria=mean(rates),
            desvio_entre_seeds=stdev(rates) if len(rates) > 1 else "",
        )


def analyze(eval_dir, out):
    switches, contacts, species = [], [], []
    for directory in sorted(path for path in eval_dir.iterdir() if path.is_dir()):
        all_battles = []
        for opponent in OPPONENTS:
            battle_file = directory / f"{opponent}.csv"
            if not battle_file.is_file():
                continue
            run = directory.name
            details = dict(run=run, configuracao=configuration(run), oponente=opponent)
            battles = list(read_csv(battle_file))
            all_battles.extend(battles)
            contexts, first, counts = analyze_decisions(directory / f"{opponent}-decisoes.csv")
            expected = {int(row["episodio"]): int(row["decisoes"]) for row in battles}
            if counts != expected or sum(int(row["trocas_voluntarias"]) for row in battles) != contexts["geral"]["trocas"]:
                raise ValueError(f"Decisões ou trocas incompatíveis em {battle_file}.")
            switches.extend(switch_rows(details, contexts, battles))
            contacts.extend(contact_rows(details, first))
            species.extend(species_rows(details, battles))
        if all_battles:
            details = dict(run=directory.name, configuracao=configuration(directory.name), oponente="geral")
            species.extend(species_rows(details, all_battles))
    if not switches:
        raise ValueError(f"Nenhuma avaliação em {eval_dir}.")
    aggregates = list(aggregate_species(species))
    species = [row for row in species if row["batalhas"] >= MIN_SPECIES_BATTLES] + aggregates
    write_csv(out / "trocas.csv", SWITCH_FIELDS, switches)
    write_csv(out / "primeiro_contato.csv", CONTACT_FIELDS, contacts)
    write_csv(out / "especies.csv", SPECIES_FIELDS, species)
    print(f"{len(switches)} linhas de trocas, {len(contacts)} de primeiro contato e {len(species)} de espécies.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eval-dir", type=Path, default=EVAL_DIR)
    parser.add_argument("--out", type=Path, help="Diretório dos CSVs, por padrão o de avaliação.")
    args = parser.parse_args()
    analyze(args.eval_dir, args.out or args.eval_dir)


if __name__ == "__main__":
    main()
