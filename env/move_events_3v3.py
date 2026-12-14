"""Lê golpes próprios e imunidades por espécie no replay do Showdown."""

from poke_env.data import to_id_str

from .teams_3v3 import MOVE_INDEX


def own_move_events(battle, cursor):
    """Retorna golpes (slot, índice) e imunidades (espécie, slot, índice)."""
    species_by_ident = {
        ident: mon.species
        for team in (battle.team, battle.opponent_team)
        for ident, mon in team.items()
    }

    def species(ident):
        role, name = ident.split(":", 1)
        return species_by_ident.get(f"{role[:2]}:{name}", to_id_str(name))

    used, immune = [], []
    own_move = None
    for event in battle._replay_data[cursor:]:
        if len(event) < 2:
            continue
        kind = event[1]
        if kind in ("turn", "switch", "drag", "upkeep", "cant"):
            own_move = None
        elif kind == "move" and len(event) >= 4:
            own_move = None
            if event[2][:2] == battle.player_role:
                own_move = MOVE_INDEX.get((species(event[2]), to_id_str(event[3])))
                if own_move is not None:
                    used.append(own_move)
        elif kind == "-immune" and len(event) >= 3 and own_move is not None:
            if event[2][:2] != battle.player_role:
                immune.append((species(event[2]), *own_move))
    return used, immune
