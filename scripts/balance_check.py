"""Mede o equilíbrio do 1v1: Swampert fixo (nv. 100) vs. pool aleatório (nv. 100)."""
import asyncio, json, random

from poke_env import AccountConfiguration, LocalhostServerConfiguration
from poke_env.player import RandomPlayer, MaxBasePowerPlayer, SimpleHeuristicsPlayer
from poke_env.teambuilder import Teambuilder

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
POOL = [d["packed"] for d in json.load(open("data/opponent_pool_gen3.json"))]


class Pool(Teambuilder):
    def yield_team(self): return random.choice(POOL)


async def run(agent_cls, opp_cls, n=200):
    tag = f"{agent_cls.__name__[:6]}{opp_cls.__name__[:6]}"
    kw = dict(server_configuration=LocalhostServerConfiguration, battle_format="gen3customgame",
              max_concurrent_battles=20)
    a = agent_cls(AccountConfiguration("A" + tag, None), team=SWAMPERT, **kw)
    o = opp_cls(AccountConfiguration("O" + tag, None), team=Pool(), **kw)
    await a.battle_against(o, n_battles=n)
    return a.n_won_battles / a.n_finished_battles


async def main():
    players = [RandomPlayer, MaxBasePowerPlayer, SimpleHeuristicsPlayer]
    print("Swampert (linha) vs oponente aleatório (coluna), 200 partidas cada")
    print("".ljust(24) + "".join(p.__name__[:14].ljust(16) for p in players))
    for a in players:
        row = [await run(a, o) for o in players]
        print(a.__name__.ljust(24) + "".join(f"{w:.2f}".ljust(16) for w in row))


if __name__ == "__main__":
    asyncio.run(main())
