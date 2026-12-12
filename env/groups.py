"""Grupos de confronto usados no treino e na avaliação."""

from poke_env.battle import PokemonType
from poke_env.data import to_id_str

GROUPS = ("normal", "voador", "levitate")
LEVITATE_SPECIES = frozenset({
    "gastly", "haunter", "gengar", "koffing", "weezing", "misdreavus",
    "vibrava", "flygon", "lunatone", "solrock", "baltoy", "claydol",
    "duskull", "chimecho", "latias", "latios",
})


def opponent_group(species, types=()):
    species = to_id_str(species)
    if PokemonType.FLYING in types:
        return "voador"
    if species in LEVITATE_SPECIES or species.startswith("unown"):
        return "levitate"
    return "normal"
