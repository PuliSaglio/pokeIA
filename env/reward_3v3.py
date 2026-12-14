"""Recompensa por resultado, variação de HP e desmaios."""

from .observation import hp_fraction
from .teams_3v3 import TEAM_SIZE


def team_state(battle):
    """Retorna HP somado e desmaios do agente e do oponente."""
    def totals(team):
        mons = team.values()
        hp = TEAM_SIZE - len(mons) + sum(hp_fraction(mon) for mon in mons)
        return hp, sum(mon.fainted for mon in mons)

    return totals(battle.team), totals(battle.opponent_team)


def reward_for_step(mode, won, before, after):
    outcome = 0.0 if won is None else (1.0 if won else -1.0)
    if mode == "sparse":
        return outcome
    if mode == "shaped":
        (own_hp, own_faints), (opp_hp, opp_faints) = before
        (new_own_hp, new_own_faints), (new_opp_hp, new_opp_faints) = after
        hp_delta = (opp_hp - new_opp_hp) - (own_hp - new_own_hp)
        faint_delta = (new_opp_faints - opp_faints) - (new_own_faints - own_faints)
        return outcome + 0.5 * hp_delta / TEAM_SIZE + 0.1 * faint_delta
    raise ValueError(f"Recompensa desconhecida: {mode}")
