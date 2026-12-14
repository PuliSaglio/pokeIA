"""Slots do agente e sorteio de times 3v3."""

from pathlib import Path

from poke_env.data import GenData, to_id_str

from .teams import POOL, PoolTeamBuilder, packed_species

TEAM_SIZE = 3
MOVES_PER_SLOT = 4
TEAM_PATH = Path(__file__).resolve().parents[1] / "data/team_3v3.txt"
AGENT_TEAM = TEAM_PATH.read_text(encoding="utf-8")
POKEDEX = GenData.from_gen(3).pokedex


def parse_team(export):
    """Lê a espécie e os IDs dos golpes de cada set."""
    slots = []
    for block in export.strip().split("\n\n"):
        header, *lines = block.splitlines()
        species = to_id_str(header.split(" @ ", 1)[0])
        moves = tuple(to_id_str(line[2:]) for line in lines if line.startswith("- "))
        if len(moves) != MOVES_PER_SLOT:
            raise ValueError(f"{species} precisa ter {MOVES_PER_SLOT} golpes.")
        slots.append((species, moves))
    if len(slots) != TEAM_SIZE or len({species for species, _ in slots}) != TEAM_SIZE:
        raise ValueError(f"O time precisa ter {TEAM_SIZE} espécies distintas.")
    return tuple(slots)


SLOTS = parse_team(AGENT_TEAM)
SPECIES = tuple(species for species, _ in SLOTS)
SLOT_INDEX = {species: index for index, species in enumerate(SPECIES)}
MOVE_INDEX = {
    (species, move): (slot, index)
    for slot, (species, moves) in enumerate(SLOTS)
    for index, move in enumerate(moves)
}


class PoolTeamBuilder3v3(PoolTeamBuilder):
    """Sorteia sets do pool sem repetir a espécie, incluindo formas."""

    def __init__(self, sets=POOL):
        super().__init__(sets)
        self.species = {packed: packed_species(packed) for packed in self.sets}
        self.base_species = {
            packed: to_id_str(POKEDEX.get(species, {}).get("baseSpecies", species))
            for packed, species in self.species.items()
        }
        if len(set(self.base_species.values())) < TEAM_SIZE:
            raise ValueError(f"O pool precisa conter pelo menos {TEAM_SIZE} espécies.")
        self.last_species = ()

    def yield_team(self):
        selected = {}
        while len(selected) < TEAM_SIZE:
            packed = super().yield_team()
            selected.setdefault(self.base_species[packed], packed)
        self.last_species = tuple(self.species[packed] for packed in selected.values())
        return "]".join(selected.values())
