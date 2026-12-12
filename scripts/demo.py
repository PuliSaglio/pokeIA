"""Demo para gravar a tela no navegador (servidor local em http://localhost:8000).

Modos:
  assistir  -> dois bots batalham devagar; abra o link impresso para assistir.
  jogar     -> o bot "SwampertBot" aceita o seu desafio (você desafia pelo navegador).

Ex.: python scripts/demo.py assistir --politica maxbp --oponente gyarados --partidas 3
     python scripts/demo.py jogar --politica heuristic --partidas 3
"""
import argparse, asyncio, json, random
from pathlib import Path

from poke_env import AccountConfiguration, LocalhostServerConfiguration
import numpy as np
from poke_env.player import Player, RandomPlayer, MaxBasePowerPlayer, SimpleHeuristicsPlayer
from poke_env.teambuilder import Teambuilder

import sys; sys.path.insert(0, "scripts"); sys.path.insert(0, ".")
from agents.policy import load_policy  # noqa: E402
from env.move_events import event_cursor, own_move_events  # noqa: E402
from env.observation import ObservationState, combatants, embed, hp_fraction, observation_options  # noqa: E402
from env.teams import MOVE_IDS  # noqa: E402
from balance_check import SWAMPERT  # noqa: E402



class PPOPlayer(Player):
    """Joga com um modelo treinado (PPO, DQN ou Q-Learning), reproduzindo a observação e a memória do wrapper."""
    DEFAULT_RUN_DIR = Path("results/runs/ppo-shaped-50k-final")

    def __init__(self, *args, run_dir=DEFAULT_RUN_DIR, **kwargs):
        config, self.policy = load_policy(run_dir)
        if config["algo"] not in ("ppo", "dqn", "qlearning"):
            raise ValueError("--run-dir precisa identificar um run treinado (ppo, dqn ou qlearning).")
        self.observation_options = observation_options(config)
        self.mem = {}
        super().__init__(*args, **kwargs)

    def choose_move(self, battle):
        state, last, hp_before, cursor = self.mem.get(
            battle.battle_tag, (None, None, None, None)
        )
        if state is None:
            state = ObservationState(**self.observation_options)
        _, opp = combatants(battle)
        if last is not None:
            state.record_effect(last, hp_before - hp_fraction(opp))
        if state.memory_signal == "immune" and cursor is not None:
            _, immune = own_move_events(battle, cursor)
            state.move_immunities[immune] = True
        cursor = event_cursor(battle)
        moves = {m.id: m for m in battle.available_moves}
        mask = np.array([mid in moves for mid in MOVE_IDS])
        if not mask.any():
            self.mem[battle.battle_tag] = (state, None, None, cursor)
            return self.choose_random_move(battle)
        action = self.policy(embed(battle, state), mask, battle, state)
        print(f"  turno {battle.turn}: memória={np.round(state.move_effects, 2).tolist()} -> {MOVE_IDS[action]}", flush=True)
        self.mem[battle.battle_tag] = (state, action, hp_fraction(opp), cursor)
        return self.create_order(moves[MOVE_IDS[action]])

    def _battle_finished_callback(self, battle):
        self.mem.pop(battle.battle_tag, None)


POL = {"random": RandomPlayer, "maxbp": MaxBasePowerPlayer, "heuristic": SimpleHeuristicsPlayer, "ppo": PPOPlayer, "dqn": PPOPlayer, "qlearning": PPOPlayer}
POOL = json.load(open("data/opponent_pool_gen3.json"))


class Pool(Teambuilder):
    def __init__(self, species=None):
        self.sets = [d["packed"] for d in POOL if species is None or d["species"].lower() == species.lower()]
        if not self.sets: raise SystemExit(f"espécie '{species}' não está no pool")
    def yield_team(self): return random.choice(self.sets)


SEEN = set()


def slow(cls, delay):
    class Slow(cls):
        async def _handle_battle_request(self, battle, *a, **k):
            if battle.battle_tag not in SEEN:
                SEEN.add(battle.battle_tag)
                print(f"\n>>> Assista: http://localhost:8000/{battle.battle_tag}\n", flush=True)
            await asyncio.sleep(delay)
            return await super()._handle_battle_request(battle, *a, **k)
    Slow.__name__ = cls.__name__
    return Slow


async def main(a):
    kw = dict(server_configuration=LocalhostServerConfiguration, battle_format="gen3customgame",
              max_concurrent_battles=1)
    model_options = {"run_dir": a.run_dir} if a.politica in ("ppo", "dqn", "qlearning") else {}
    bot = slow(POL[a.politica], a.delay)(
        AccountConfiguration("SwampertBot", None), team=SWAMPERT, **kw, **model_options
    )
    if a.modo == "jogar":
        print("Abra http://localhost:8000, escolha um nome, monte um time no formato "
              "'[Gen 3] Custom Game' e desafie 'SwampertBot'.", flush=True)
        await bot.accept_challenges(None, a.partidas)
    else:
        opp = slow(RandomPlayer, a.delay)(AccountConfiguration("Oponente", None), team=Pool(a.oponente), **kw)
        print("Abra http://localhost:8000 e escolha um nome antes; o link de cada batalha aparece abaixo.", flush=True)
        await asyncio.sleep(a.espera)
        await bot.battle_against(opp, n_battles=a.partidas)
    print(f"Fim: SwampertBot venceu {bot.n_won_battles}/{bot.n_finished_battles}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("modo", choices=["assistir", "jogar"])
    p.add_argument("--politica", choices=list(POL), default="heuristic")
    p.add_argument("--run-dir", type=Path, default=PPOPlayer.DEFAULT_RUN_DIR)
    p.add_argument("--oponente", default=None, help="espécie fixa do oponente (ex.: gyarados)")
    p.add_argument("--partidas", type=int, default=3)
    p.add_argument("--delay", type=float, default=2.5, help="segundos antes de cada jogada")
    p.add_argument("--espera", type=float, default=15, help="segundos antes de começar (abrir o navegador)")
    asyncio.run(main(p.parse_args()))
