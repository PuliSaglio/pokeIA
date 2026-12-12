"""Valida 1v1 em gen3customgame: time fixo vs. set aleatório do gerador do Showdown."""
import asyncio, random, subprocess

from poke_env import AccountConfiguration, LocalhostServerConfiguration
from poke_env.player import RandomPlayer, MaxBasePowerPlayer
from poke_env.teambuilder import Teambuilder

SD = "/home/pulisaglio/orca/pokemon-showdown/pokemon-showdown"
FIXED = """Metagross @ Leftovers
Ability: Clear Body
Level: 100
EVs: 252 HP / 252 Atk / 4 SpD
Adamant Nature
- Meteor Mash
- Earthquake
- Rock Slide
- Agility
"""


def gen_pool(n):
    pool = []
    for _ in range(n):
        packed = subprocess.run([SD, "generate-team", "gen3randombattle"], capture_output=True, text=True).stdout.strip()
        pool += packed.split("]")  # cada membro do time empacotado
    return [p for p in pool if p]


class RandomMonTeam(Teambuilder):
    def __init__(self, pool): self.pool = pool
    def yield_team(self): return random.choice(self.pool)


async def main():
    pool = gen_pool(3)
    fmt = "gen3customgame"
    srv = LocalhostServerConfiguration
    agent = MaxBasePowerPlayer(AccountConfiguration("fixo", None), server_configuration=srv,
                               battle_format=fmt, team=FIXED, max_concurrent_battles=10)
    opp = RandomPlayer(AccountConfiguration("aleat", None), server_configuration=srv,
                       battle_format=fmt, team=RandomMonTeam(pool), max_concurrent_battles=10)
    await agent.battle_against(opp, n_battles=30)
    print(f"pool={len(pool)} sets | partidas={agent.n_finished_battles} vitorias_fixo={agent.n_won_battles}")
    b = list(agent.battles.values())[0]
    print("gen", b.gen, "meu time", list(b.team), "oponente", [m.species for m in b.opponent_team.values()])


asyncio.run(main())
