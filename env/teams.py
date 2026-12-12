"""Times da batalha 1v1 de terceira geração."""

import json
import random
from pathlib import Path

from poke_env.teambuilder import Teambuilder
from poke_env.data import to_id_str

from .groups import opponent_group

SWAMPERT = """Swampert @ Leftovers
Ability: Torrent
Level: 100
EVs: 252 HP / 4 Atk / 252 SpD
Relaxed Nature
- Earthquake
- Surf
- Ice Beam
- Toxic
"""

MOVE_IDS = ("earthquake", "surf", "icebeam", "toxic")
BATTLE_FORMAT = "gen3customgame"

with (Path(__file__).resolve().parents[1] / "data/opponent_pool_gen3.json").open() as file:
    POOL = tuple(row["packed"] for row in json.load(file))


def packed_species(packed):
    name, species, *_ = packed.split("|", 2)
    return to_id_str(species or name)


def pool_for_species(species):
    target = to_id_str(species)
    matches = tuple(packed for packed in POOL if packed_species(packed) == target)
    if not matches:
        raise ValueError(f"Espécie fora do pool: {species}")
    return matches


class PoolTeamBuilder(Teambuilder):
    def __init__(self, sets=POOL, levitate_share=0):
        self.sets = tuple(sets)
        if not self.sets:
            raise ValueError("O pool precisa conter pelo menos um set.")
        if not 0 <= levitate_share <= 1:
            raise ValueError("levitate_share deve estar entre 0 e 1.")
        levitate_sets = tuple(
            packed for packed in self.sets if opponent_group(packed_species(packed)) == "levitate"
        )
        if levitate_share and not levitate_sets:
            raise ValueError("O pool não contém sets do grupo levitate.")
        self.levitate_sets = levitate_sets
        self.levitate_share = levitate_share
        self.rng = random.Random()

    def yield_team(self):
        sets = self.sets
        if self.levitate_share and self.rng.random() < self.levitate_share:
            sets = self.levitate_sets
        return self.rng.choice(sets)
