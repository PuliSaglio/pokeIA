"""Passo 2: valida que a Gen 3 roda via poke-env num servidor Showdown local."""
import asyncio
import sys

from poke_env import AccountConfiguration, LocalhostServerConfiguration
from poke_env.player import RandomPlayer

FORMAT = sys.argv[1] if len(sys.argv) > 1 else "gen3randombattle"
N = int(sys.argv[2]) if len(sys.argv) > 2 else 20


async def main():
    p1 = RandomPlayer(account_configuration=AccountConfiguration("rand_a", None),
                      server_configuration=LocalhostServerConfiguration,
                      battle_format=FORMAT, max_concurrent_battles=10)
    p2 = RandomPlayer(account_configuration=AccountConfiguration("rand_b", None),
                      server_configuration=LocalhostServerConfiguration,
                      battle_format=FORMAT, max_concurrent_battles=10)
    await p1.battle_against(p2, n_battles=N)
    b = next(iter(p1.battles.values()))
    print(f"formato={FORMAT} partidas={p1.n_finished_battles} vitorias_p1={p1.n_won_battles}")
    print(f"gen detectada={b.gen} turnos(ex.)={b.turn} time(ex.)={[m.species for m in b.team.values()]}")


asyncio.run(main())
