"""Assiste a bots 3v3 ou aceita um desafio no Showdown local."""

import argparse
import asyncio
from pathlib import Path
import sys
from uuid import uuid4

from poke_env import AccountConfiguration
from poke_env.player import Player

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from env.actions_3v3 import action_mask, available_actions, describe_order, order_for_action  # noqa: E402
from env.observation import hp_fraction  # noqa: E402
from env.observation_3v3 import ObservationState3v3, embed  # noqa: E402
from env.pokemon_env import OPPONENT_POLICIES  # noqa: E402
from env.pokemon_env_3v3 import server_configuration  # noqa: E402
from env.teams import BATTLE_FORMAT  # noqa: E402
from env.teams_3v3 import AGENT_TEAM, PoolTeamBuilder3v3  # noqa: E402
from evaluate_3v3 import baseline_action, load_policy  # noqa: E402
from env.teams import pool_for_species  # noqa: E402


class LeadTeamBuilder(PoolTeamBuilder3v3):
    """Fixa a espécie que abre a batalha do oponente; os outros dois seguem sorteados."""

    def __init__(self, species):
        super().__init__()
        self.lead_sets = pool_for_species(species)

    def yield_team(self):
        lead = self.rng.choice(self.lead_sets)
        lead_species = self.base_species[lead]
        rest = []
        while len(rest) < 2:
            packed = PoolTeamBuilder3v3.__mro__[1].yield_team(self)
            base = self.base_species[packed]
            if base != lead_species and base not in {self.base_species[p] for p in rest}:
                rest.append(packed)
        team = [lead, *rest]
        self.last_species = tuple(self.species[p] for p in team)
        return "]".join(team)


def team_with_lead(species):
    """Reordena o time fixo para que `species` abra a batalha.

    Ações e observação são indexadas pela espécie (SLOT_INDEX), não pela posição no time,
    então a ordem enviada ao Showdown não muda o que o modelo vê nem o que ele escolhe.
    """
    blocks = [b for b in AGENT_TEAM.strip().split("\n\n") if b.strip()]
    lead = [b for b in blocks if b.split()[0].lower() == species.lower()]
    if not lead:
        raise ValueError(f"'{species}' não está no time do agente")
    return "\n\n".join(lead + [b for b in blocks if b not in lead]) + "\n"


def describe_mon(mon):
    return f"{mon.species} ({hp_fraction(mon):.0%})" if mon else "sem ativo"


class DemoPlayer(Player):
    """Mostra as decisões do time fixo e compartilha a observação do treino."""

    def __init__(self, account, *, policy, run_dir, port, delay, **kwargs):
        self.port = port
        self.delay = delay
        self.states = {}
        self.model = None
        if policy == "ppo":
            config, self.model = load_policy(run_dir)
            self.identity = config["opponent_identity"]
        else:
            self.baseline = OPPONENT_POLICIES[policy](
                battle_format=BATTLE_FORMAT, start_listening=False,
            )
        super().__init__(account, infer_abilities=False, **kwargs)

    async def choose_move(self, battle):
        tag = battle.battle_tag
        if tag not in self.states:
            print(f"\nAssista em http://localhost:{self.port}/{tag}\n", flush=True)
            self.states[tag] = ObservationState3v3(self.identity) if self.model else None
        state = self.states[tag]
        await asyncio.sleep(self.delay)
        actions = available_actions(battle)
        mask = action_mask(actions)
        if self.model is not None:
            state.update(battle)
            action, _ = self.model(embed(battle, state), mask, battle)
        else:
            action, _ = baseline_action(self.baseline, mask, battle)
        order = order_for_action(battle, actions, action)
        label = describe_order(order)
        switch = ""
        if label.startswith("troca:"):
            switch = " (forçada)" if battle.force_switch else " (voluntária)"
        print(
            f"  Turno {battle.turn} | {describe_mon(battle.active_pokemon)} × "
            f"{describe_mon(battle.opponent_active_pokemon)} | {label}{switch}",
            flush=True,
        )
        return order

    def _battle_finished_callback(self, battle):
        self.states.pop(battle.battle_tag, None)


async def run(args):
    suffix = uuid4().hex[:6]
    bot_name = f"SwampertTeam{suffix}"
    options = dict(server_configuration=server_configuration(args.porta), battle_format=BATTLE_FORMAT)
    bot = DemoPlayer(
        AccountConfiguration(bot_name, None), team=team_with_lead(args.meu_lider) if args.meu_lider else AGENT_TEAM, policy=args.politica,
        run_dir=args.run_dir, port=args.porta, delay=args.delay, **options,
    )
    if args.modo == "jogar":
        print(
            f"Abra http://localhost:{args.porta}, escolha um nome, monte um time de três Pokémon no formato "
            f"'[Gen 3] Custom Game' e desafie '{bot_name}'.",
            flush=True,
        )
        await bot.accept_challenges(None, args.partidas)
    else:
        opponent = OPPONENT_POLICIES["random"](
            AccountConfiguration(f"Oponente{suffix}", None), team=LeadTeamBuilder(args.lider) if args.lider else PoolTeamBuilder3v3(), **options,
        )
        print(
            f"Abra http://localhost:{args.porta} e escolha um nome para assistir às batalhas.",
            flush=True,
        )
        await asyncio.sleep(args.espera)
        await bot.battle_against(opponent, n_battles=args.partidas)
    print(f"Fim: SwampertTeam venceu {bot.n_won_battles}/{bot.n_finished_battles}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modo", choices=("assistir", "jogar"))
    parser.add_argument("--politica", choices=(*OPPONENT_POLICIES, "ppo"), default="heuristic")
    parser.add_argument("--run-dir", type=Path, help="Diretório do run quando a política é PPO.")
    parser.add_argument("--partidas", type=int, default=3)
    parser.add_argument("--delay", type=float, default=2.5, help="Segundos antes de cada decisão.")
    parser.add_argument("--espera", type=float, default=15, help="Segundos antes de começar a assistir.")
    parser.add_argument("--porta", type=int, default=8000)
    parser.add_argument("--lider", help="Espécie que abre o time do oponente (ex.: sceptile).")
    parser.add_argument("--meu-lider", help="Espécie do time do agente que abre a batalha (ex.: charizard).")
    args = parser.parse_args()
    if args.politica == "ppo" and args.run_dir is None:
        parser.error("Informe --run-dir para usar PPO.")
    if args.partidas < 1 or args.delay < 0 or args.espera < 0 or not 1 <= args.porta <= 65535:
        parser.error("Use partidas positivas, tempos não negativos e uma porta válida.")
    if args.lider:
        try:
            pool_for_species(args.lider)
        except ValueError as error:
            parser.error(str(error))
    if args.meu_lider:
        try:
            team_with_lead(args.meu_lider)
        except ValueError as error:
            parser.error(str(error))
    if args.politica == "ppo":
        import torch

        torch.set_num_threads(1)
    asyncio.run(run(args))


if __name__ == "__main__":
    main()
