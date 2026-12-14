"""Ações estáveis para golpes e trocas do time fixo."""

import numpy as np
from poke_env.battle import Move, Pokemon
from poke_env.player import Player

from .teams_3v3 import MOVE_INDEX, MOVES_PER_SLOT, SLOT_INDEX, SLOTS, TEAM_SIZE

SWITCH_START = MOVES_PER_SLOT
N_ACTIONS = SWITCH_START + TEAM_SIZE


def available_actions(battle):
    """Devolve o objeto do poke-env de cada ação permitida."""
    actions = {}
    if battle is None:
        return actions
    active = battle.active_pokemon
    if active is not None and not battle.force_switch:
        for move in battle.available_moves:
            position = MOVE_INDEX.get((active.species, move.id))
            if position is not None:
                actions[position[1]] = move
    for mon in battle.available_switches:
        slot = SLOT_INDEX.get(mon.species)
        if slot is not None:
            actions[SWITCH_START + slot] = mon
    return actions


def action_mask(actions):
    if not actions:
        return np.ones(N_ACTIONS, dtype=bool)
    return np.array([index in actions for index in range(N_ACTIONS)], dtype=bool)


def order_to_action(order, active):
    choice = getattr(order, "order", None)
    if isinstance(choice, Move) and active is not None:
        position = MOVE_INDEX.get((active.species, choice.id))
        if position is not None:
            return position[1]
    if isinstance(choice, Pokemon):
        slot = SLOT_INDEX.get(choice.species)
        if slot is not None:
            return SWITCH_START + slot
    return None


def order_for_action(battle, actions, action):
    if actions:
        return Player.create_order(actions[action])
    return Player.choose_random_singles_move(battle)


def describe_order(order):
    choice = getattr(order, "order", None)
    if isinstance(choice, Move):
        return choice.id
    if isinstance(choice, Pokemon):
        return f"troca:{choice.species}"
    return "automatica"


def action_layout():
    return [
        {"acao": index, "golpes": {species: moves[index] for species, moves in SLOTS}}
        for index in range(SWITCH_START)
    ] + [
        {"acao": SWITCH_START + slot, "troca": species}
        for species, slot in SLOT_INDEX.items()
    ]
