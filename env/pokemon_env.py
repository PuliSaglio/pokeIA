"""Integra as decisões síncronas do Gymnasium aos jogadores do poke-env."""

import asyncio
from os import environ
from queue import Empty, Queue
from random import Random
from uuid import uuid4

import gymnasium as gym
import numpy as np
from poke_env import AccountConfiguration, LocalhostServerConfiguration
from poke_env.battle import Battle
from poke_env.player import MaxBasePowerPlayer, Player, RandomPlayer, SimpleHeuristicsPlayer
from poke_env.player.battle_order import BattleOrder, ForfeitBattleOrder

from .move_events import event_cursor, own_move_events
from .observation import (
    MEMORY_SIGNALS, ObservationState, combatants, embed, hp_fraction, observation_space,
)
from .reward import REWARDS, reward_for_step
from .teams import BATTLE_FORMAT, MOVE_IDS, POOL, SWAMPERT, PoolTeamBuilder


class _LocalBattleRooms:
    async def _handle_battle_message(self, split_messages):
        # Após reset_battles, uma notificação de saída ainda pode chegar.
        # O poke-env aguardaria indefinidamente a criação dessa sala antiga.
        tag = split_messages[0][0].removeprefix(">")
        starts_battle = len(split_messages) > 1 and split_messages[1][1:2] == ["init"]
        if starts_battle or tag in self.battles:
            await super()._handle_battle_message(split_messages)


class _GymPlayer(_LocalBattleRooms, Player):
    """Publica uma batalha a cada pedido de ação ou ao fim do episódio."""

    def __init__(self, *args, **kwargs):
        self.states: Queue[Battle] = Queue()
        self.order: asyncio.Future[BattleOrder] | None = None
        super().__init__(*args, **kwargs)

    async def choose_move(self, battle: Battle) -> BattleOrder:
        order = asyncio.get_running_loop().create_future()
        self.order = order
        self.states.put_nowait(battle)
        return await order

    def _battle_finished_callback(self, battle: Battle):
        self.states.put_nowait(battle)

    def submit(self, order: BattleOrder):
        pending = self.order
        assert pending is not None
        self.ps_client.loop.call_soon_threadsafe(pending.set_result, order)


class _SeededRandomPlayer(_LocalBattleRooms, RandomPlayer):
    def __init__(self, *args, **kwargs):
        self.rng = Random()
        super().__init__(*args, **kwargs)

    def choose_move(self, battle: Battle) -> BattleOrder:
        orders = battle.valid_orders
        return self.rng.choice(orders) if orders else self.choose_default_move()


class _MaxBasePowerPlayer(_LocalBattleRooms, MaxBasePowerPlayer):
    pass


class _SimpleHeuristicsPlayer(_LocalBattleRooms, SimpleHeuristicsPlayer):
    pass


OPPONENT_POLICIES = {
    "random": _SeededRandomPlayer,
    "maxbp": _MaxBasePowerPlayer,
    "heuristic": _SimpleHeuristicsPlayer,
}


class PokemonEnv(gym.Env):
    """Batalha 1v1 com quatro ações em ordem fixa pelos IDs dos golpes."""

    def __init__(
        self, reward="sparse", include_type_multipliers=False, *,
        opponent_pool=POOL, opponent_policy="random", levitate_share=0,
        memory_signal="hp_delta", track_move_events=False,
    ):
        super().__init__()
        if reward not in REWARDS:
            raise ValueError(f"Recompensa desconhecida: {reward}")
        if memory_signal not in MEMORY_SIGNALS:
            raise ValueError(f"Sinal de memória desconhecido: {memory_signal}")
        if opponent_policy not in OPPONENT_POLICIES:
            raise ValueError(f"Política de oponente desconhecida: {opponent_policy}")
        self.reward_mode = reward
        self.track_move_events = track_move_events or memory_signal == "immune"
        self.action_space = gym.spaces.Discrete(len(MOVE_IDS))
        self.observation_space = observation_space(include_type_multipliers, memory_signal)
        self.state = ObservationState(
            include_type_multipliers=include_type_multipliers, memory_signal=memory_signal,
        )
        self.pool = PoolTeamBuilder(opponent_pool, levitate_share)
        suffix = uuid4().hex[:10]
        showdown_port = int(environ.get("POKEIA_SHOWDOWN_PORT", "8000"))
        server = LocalhostServerConfiguration._replace(
            websocket_url=f"ws://localhost:{showdown_port}/showdown/websocket"
        )
        options = dict(
            battle_format=BATTLE_FORMAT,
            server_configuration=server,
            max_concurrent_battles=1,
            start_listening=False,
        )
        self._agent = _GymPlayer(
            AccountConfiguration(f"sw{suffix}", None), team=SWAMPERT, **options
        )
        self._opponent = OPPONENT_POLICIES[opponent_policy](
            AccountConfiguration(f"op{suffix}", None), team=self.pool, **options
        )
        self._listeners = {}
        self._challenge = None
        self._closed = False
        self._failed = False
        self.battle: Battle | None = None
        self.invalid_actions = 0

    def _receive(self) -> Battle:
        try:
            return self._agent.states.get(timeout=15)
        except Empty as error:
            self._failed = True
            if self._challenge is not None and self._challenge.done():
                self._challenge.result()
            raise TimeoutError("O Showdown local não enviou o próximo estado em 15 s.") from error

    def _finish_episode(self):
        if self._challenge is None:
            return
        if self.battle is not None and not self.battle.finished:
            self._agent.submit(ForfeitBattleOrder())
            self.battle = self._receive()
        self._challenge.result(timeout=15)
        self._challenge = None

    def reset(self, *, seed=None, options=None):
        if self._closed or self._failed:
            raise RuntimeError("Crie outro ambiente após o fechamento ou a falha da conexão.")
        super().reset(seed=seed)
        self._finish_episode()
        if seed is not None:
            self.pool.rng.seed(seed)
            if isinstance(self._opponent, _SeededRandomPlayer):
                self._opponent.rng.seed(seed + 1)
        self._agent.reset_battles()
        self._opponent.reset_battles()
        self.state.reset()
        self.invalid_actions = 0
        self.battle = None
        if not self._listeners:
            for player in (self._agent, self._opponent):
                client = player.ps_client
                self._listeners[client] = asyncio.run_coroutine_threadsafe(
                    client.listen(), client.loop
                )
        self._challenge = asyncio.run_coroutine_threadsafe(
            self._agent.battle_against(self._opponent, n_battles=1),
            self._agent.ps_client.loop,
        )
        self.battle = self._receive()
        return embed(self.battle, self.state), self._info()

    def action_masks(self) -> np.ndarray:
        available = {move.id for move in self.battle.available_moves} if self.battle else set()
        mask = np.array([move_id in available for move_id in MOVE_IDS], dtype=bool)
        return mask if mask.any() else np.ones_like(mask)

    def step(self, action):
        battle = self.battle
        if self._closed or self._failed or battle is None or battle.finished:
            raise gym.error.ResetNeeded("Reinicie a batalha antes de chamar step.")
        if not self.action_space.contains(action):
            raise ValueError(f"Ação fora de Discrete(4): {action}")

        moves = {move.id: move for move in battle.available_moves}
        valid = [index for index, move_id in enumerate(MOVE_IDS) if move_id in moves]
        move_used = None
        if valid:
            if action not in valid:
                self.invalid_actions += 1
                action = self.np_random.choice(valid)
            move_used = action
            order = Player.create_order(moves[MOVE_IDS[action]])
        else:
            order = Player.choose_random_singles_move(battle)

        before = tuple(hp_fraction(mon) for mon in combatants(battle))
        cursor = event_cursor(battle) if self.track_move_events else None
        self._agent.submit(order)
        self.battle = self._receive()
        after = tuple(hp_fraction(mon) for mon in combatants(self.battle))
        if move_used is not None:
            self.state.record_effect(move_used, before[1] - after[1])
        reward = reward_for_step(self.reward_mode, self.battle.won, before, after)
        info = self._info()
        if cursor is not None:
            used, immune = own_move_events(self.battle, cursor)
            self.state.move_immunities[immune] = True
            info["golpes_usados"] = used
            info["golpes_imunes"] = immune
        return embed(self.battle, self.state), reward, self.battle.finished, False, info

    def _info(self):
        _, opponent = combatants(self.battle)
        return {
            "vitoria": int(bool(self.battle.won)),
            "turnos": self.battle.turn,
            "especie_oponente": opponent.species if opponent is not None else "",
            "n_acoes_invalidas": self.invalid_actions,
        }

    def close(self):
        if self._closed:
            return
        self._closed = True
        try:
            if self.battle is not None and not self._failed:
                self._finish_episode()
        finally:
            if self._challenge is not None:
                self._challenge.cancel()
            for client, listener in self._listeners.items():
                if hasattr(client, "websocket"):
                    asyncio.run_coroutine_threadsafe(client.stop_listening(), client.loop).result(5)
                    listener.result(timeout=5)
                else:
                    listener.cancel()
