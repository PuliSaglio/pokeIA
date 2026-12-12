"""Lê golpes e imunidades do protocolo Showdown em singles."""

from poke_env.data import to_id_str

from .teams import MOVE_IDS

MOVE_INDEX = {move: index for index, move in enumerate(MOVE_IDS)}


def event_cursor(battle):
    # No poke-env 0.17 instalado, parse_message guarda o protocolo no replay.
    return len(battle._replay_data)


def own_move_events(battle, cursor):
    """Retorna os índices dos golpes usados e dos bloqueados por imunidade."""
    used, immune = [], []
    own_move = None
    for event in battle._replay_data[cursor:]:
        if len(event) < 3:
            continue
        if event[1] == "move":
            own_move = None
            if event[2][:2] == battle.player_role:
                own_move = MOVE_INDEX.get(to_id_str(event[3]))
                if own_move is not None:
                    used.append(own_move)
        elif event[1] == "-immune" and own_move is not None and event[2][:2] != battle.player_role:
            immune.append(own_move)
    return used, immune
