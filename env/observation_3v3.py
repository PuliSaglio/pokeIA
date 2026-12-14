"""Codifica o estado visível e a memória por espécie no 3v3."""

import numpy as np
from gymnasium.spaces import Box
from poke_env.data import to_id_str

from .move_events import event_cursor
from .move_events_3v3 import own_move_events
from .observation import BOOSTS, STATUSES, TYPES, hp_fraction
from .teams_3v3 import MOVES_PER_SLOT, POKEDEX, SLOTS, TEAM_SIZE

BASE_STATS = ("hp", "atk", "def", "spa", "spd", "spe")
ABILITIES = (
    "levitate", "wonderguard", "voltabsorb", "waterabsorb", "flashfire", "thickfat",
    "intimidate", "sturdy", "soundproof", "shadowtag", "arenatrap", "magnetpull",
)

# Slots próprios: HP, desmaiado, ativo e sete bits de status por slot.
OWN_SLOT_SIZE = 3 + len(STATUSES)
OWN_TEAM = slice(0, TEAM_SIZE * OWN_SLOT_SIZE)
OWN_BOOSTS = slice(OWN_TEAM.stop, OWN_TEAM.stop + len(BOOSTS))
OWN_PP = slice(OWN_BOOSTS.stop, OWN_BOOSTS.stop + MOVES_PER_SLOT)
OPP_TYPES = slice(OWN_PP.stop, OWN_PP.stop + len(TYPES))
OPP_HP = OPP_TYPES.stop
OPP_STATUS = slice(OPP_HP + 1, OPP_HP + 1 + len(STATUSES))
OPP_BOOSTS = slice(OPP_STATUS.stop, OPP_STATUS.stop + len(BOOSTS))
OPP_TEAM = slice(OPP_BOOSTS.stop, OPP_BOOSTS.stop + 2)  # Revelados, desmaiados.
TURN = OPP_TEAM.stop
MEMORY = slice(TURN + 1, TURN + 1 + TEAM_SIZE * MOVES_PER_SLOT)
OPP_BASE_STATS = slice(MEMORY.stop, MEMORY.stop + len(BASE_STATS))
OPP_ABILITIES = slice(OPP_BASE_STATS.stop, OPP_BASE_STATS.stop + len(ABILITIES))
OBS_SIZE = MEMORY.stop
OBS_SIZE_WITH_IDENTITY = OPP_ABILITIES.stop


class ObservationState3v3:
    def __init__(self, opponent_identity=True):
        self.opponent_identity = opponent_identity
        self.reset()

    def reset(self):
        self.cursor = 0
        self.immunities = {}

    def update(self, battle):
        """Aplica eventos novos e devolve os golpes próprios registrados."""
        used, immune = own_move_events(battle, self.cursor)
        for species, slot, move in immune:
            if species not in self.immunities:
                self.immunities[species] = np.zeros(MEMORY.stop - MEMORY.start, dtype=bool)
            self.immunities[species][slot * MOVES_PER_SLOT + move] = True
        self.cursor = event_cursor(battle)
        return used


def observation_space(opponent_identity=True):
    size = OBS_SIZE_WITH_IDENTITY if opponent_identity else OBS_SIZE
    low = np.zeros(size, dtype=np.float32)
    low[OWN_BOOSTS] = -1
    low[OPP_BOOSTS] = -1
    return Box(low=low, high=np.ones_like(low))


def status_bits(mon):
    status = None if mon is None or mon.fainted else mon.status
    return [status == kind for kind in STATUSES]


def boosts(mon):
    return [mon.boosts[stat] / 6 for stat in BOOSTS] if mon else [0] * len(BOOSTS)


def embed(battle, state):
    """Usa somente informações disponíveis ao jogador."""
    active, opponent = battle.active_pokemon, battle.opponent_active_pokemon
    own = {mon.species: mon for mon in battle.team.values()}
    revealed = battle.opponent_team.values()
    size = OBS_SIZE_WITH_IDENTITY if state.opponent_identity else OBS_SIZE
    obs = np.zeros(size, dtype=np.float32)
    for slot, (species, moves) in enumerate(SLOTS):
        mon = own.get(species)
        offset = OWN_TEAM.start + slot * OWN_SLOT_SIZE
        obs[offset:offset + OWN_SLOT_SIZE] = [
            hp_fraction(mon), bool(mon and mon.fainted), mon is not None and mon is active,
            *status_bits(mon),
        ]
        if mon is not None and mon is active:
            for index, move_id in enumerate(moves, OWN_PP.start):
                move = mon.moves.get(move_id)
                if move is not None and move.max_pp:
                    obs[index] = move.current_pp / move.max_pp

    obs[OWN_BOOSTS] = boosts(active)
    obs[OPP_HP] = hp_fraction(opponent)
    obs[OPP_STATUS] = status_bits(opponent)
    obs[OPP_BOOSTS] = boosts(opponent)
    obs[OPP_TEAM] = len(revealed) / TEAM_SIZE, sum(mon.fainted for mon in revealed) / TEAM_SIZE
    obs[TURN] = min(battle.turn, 100) / 100
    if opponent is not None:
        obs[OPP_TYPES] = [kind in opponent.types for kind in TYPES]
        memory = state.immunities.get(opponent.species)
        if memory is not None:
            obs[MEMORY] = memory
        if state.opponent_identity:
            entry = POKEDEX[opponent.species]
            obs[OPP_BASE_STATS] = [entry["baseStats"][stat] / 255 for stat in BASE_STATS]
            choices = (opponent.ability,) if opponent.ability else entry["abilities"].values()
            possible = {to_id_str(ability) for ability in choices}
            obs[OPP_ABILITIES] = [ability in possible for ability in ABILITIES]
    return obs
