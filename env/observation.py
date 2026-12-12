"""Codificação dos dados visíveis no turno da batalha."""

from dataclasses import dataclass, field

import numpy as np
from gymnasium.spaces import Box
from poke_env.battle import Battle, Pokemon, PokemonType, Status

from .teams import MOVE_IDS

TYPES = (
    PokemonType.NORMAL, PokemonType.FIRE, PokemonType.WATER, PokemonType.ELECTRIC,
    PokemonType.GRASS, PokemonType.ICE, PokemonType.FIGHTING, PokemonType.POISON,
    PokemonType.GROUND, PokemonType.FLYING, PokemonType.PSYCHIC, PokemonType.BUG,
    PokemonType.ROCK, PokemonType.GHOST, PokemonType.DRAGON, PokemonType.DARK,
    PokemonType.STEEL,
)
TYPE_INDEX = {kind: index for index, kind in enumerate(TYPES)}
STATUSES = (None, Status.BRN, Status.FRZ, Status.PAR, Status.PSN, Status.TOX, Status.SLP)
BOOSTS = ("atk", "def", "spa", "spd", "spe")
MOVE_TYPES = (PokemonType.GROUND, PokemonType.WATER, PokemonType.ICE, PokemonType.POISON)
BOOST_START = len(TYPES) + 2 + 2 * len(STATUSES)
MEMORY_START = BOOST_START + 2 * len(BOOSTS) + len(MOVE_IDS)
MEMORY_SLICE = slice(MEMORY_START, MEMORY_START + len(MOVE_IDS))
OBS_SIZE = MEMORY_SLICE.stop + 1
MEMORY_SIGNALS = ("hp_delta", "immune")


@dataclass
class ObservationState:
    include_type_multipliers: bool = False
    move_effects: np.ndarray = field(
        default_factory=lambda: np.full(len(MOVE_IDS), -1, dtype=np.float32)
    )
    earthquake_no_hp_loss: bool = False
    memory_signal: str = "hp_delta"
    move_immunities: np.ndarray = field(
        default_factory=lambda: np.zeros(len(MOVE_IDS), dtype=bool)
    )

    def reset(self):
        self.move_effects.fill(-1)
        self.earthquake_no_hp_loss = False
        self.move_immunities.fill(False)

    def record_effect(self, move_index: int, hp_loss: float):
        # O delta líquido do turno inclui efeitos residuais e cura.
        effect = np.clip(hp_loss, 0, 1)
        self.move_effects[move_index] = effect
        if MOVE_IDS[move_index] == "earthquake" and effect == 0:
            self.earthquake_no_hp_loss = True


def combatants(battle: Battle) -> tuple[Pokemon | None, Pokemon | None]:
    return (
        battle.active_pokemon or next(iter(battle.team.values()), None),
        battle.opponent_active_pokemon or next(iter(battle.opponent_team.values()), None),
    )


def hp_fraction(pokemon: Pokemon | None) -> float:
    if pokemon is None:
        return 1.0
    return 0.0 if pokemon.fainted else pokemon.current_hp_fraction


def observation_space(include_type_multipliers: bool, memory_signal="hp_delta") -> Box:
    size = OBS_SIZE + len(MOVE_IDS) * (include_type_multipliers + (memory_signal == "immune"))
    low = np.zeros(size, dtype=np.float32)
    low[BOOST_START:BOOST_START + 2 * len(BOOSTS)] = -1
    low[MEMORY_SLICE] = -1
    return Box(low=low, high=np.ones_like(low))


def embed(battle: Battle, state: ObservationState) -> np.ndarray:
    """Codifica a batalha e a memória, sem alterar nenhum dos dois."""
    own, opponent = combatants(battle)
    types = opponent.types if opponent is not None else ()
    values = [kind in types for kind in TYPES]
    values.extend((hp_fraction(own), hp_fraction(opponent)))
    for pokemon in (own, opponent):
        status = None if pokemon is None or pokemon.fainted else pokemon.status
        values.extend(status == kind for kind in STATUSES)
    for pokemon in (own, opponent):
        values.extend(pokemon.boosts[stat] / 6 if pokemon else 0 for stat in BOOSTS)

    moves = own.moves if own else {}
    for move_id in MOVE_IDS:
        move = moves.get(move_id)
        values.append(move.current_pp / move.max_pp if move and move.max_pp else 0)
    values.extend(state.move_effects)
    values.append(min(battle.turn, 30) / 30)

    if state.include_type_multipliers:
        values.extend(
            opponent.damage_multiplier(kind) / 4 if opponent is not None else 0.25
            for kind in MOVE_TYPES
        )
    if state.memory_signal == "immune":
        values.extend(state.move_immunities)
    return np.asarray(values, dtype=np.float32)


def observation_options(config):
    """Lê as opções necessárias para reproduzir observações de um run."""
    return {
        "include_type_multipliers": config.get("include_type_multipliers", False),
        "memory_signal": config.get("memory_signal", "hp_delta"),
    }
