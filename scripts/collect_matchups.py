"""Coleta partida a partida: Swampert (política X) vs. set aleatório do pool.

Uso: python scripts/collect_matchups.py <politica> <n_partidas> <saida.csv>
politica: random | maxbp | heuristic
"""
import asyncio, csv, json, random, sys

from poke_env import AccountConfiguration, LocalhostServerConfiguration
from poke_env.player import RandomPlayer, MaxBasePowerPlayer, SimpleHeuristicsPlayer
from poke_env.teambuilder import Teambuilder

sys.path.insert(0, "scripts")
from balance_check import SWAMPERT, POOL  # noqa: E402

POLICIES = {"random": RandomPlayer, "maxbp": MaxBasePowerPlayer, "heuristic": SimpleHeuristicsPlayer}


class Pool(Teambuilder):
    def yield_team(self): return random.choice(POOL)


async def main(policy, n, out):
    kw = dict(server_configuration=LocalhostServerConfiguration, battle_format="gen3customgame",
              max_concurrent_battles=20)
    a = POLICIES[policy](AccountConfiguration(f"col_{policy}", None), team=SWAMPERT, **kw)
    o = RandomPlayer(AccountConfiguration(f"opp_{policy}", None), team=Pool(), **kw)
    await a.battle_against(o, n_battles=n)
    rows = []
    for b in a.battles.values():
        opp = next(iter(b.opponent_team.values()))
        me = next(iter(b.team.values()))
        rows.append(dict(policy=policy, opp_species=opp.species,
                         opp_type1=opp.type_1.name, opp_type2=opp.type_2.name if opp.type_2 else "",
                         won=int(bool(b.won)), turns=b.turn,
                         my_hp=round(me.current_hp_fraction, 3), opp_hp=round(opp.current_hp_fraction, 3)))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(policy, "partidas", len(rows), "vitorias", sum(r["won"] for r in rows))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1], int(sys.argv[2]), sys.argv[3]))
