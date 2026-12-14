"""Integra o Showdown local ao Gymnasium no formato 3v3."""

import asyncio
from os import environ
from queue import Empty
from uuid import uuid4

import gymnasium as gym
import numpy as np
from poke_env import AccountConfiguration, LocalhostServerConfiguration
from poke_env.player.battle_order import ForfeitBattleOrder

from .actions_3v3 import N_ACTIONS, action_mask, available_actions, describe_order, order_for_action
from .observation_3v3 import ObservationState3v3, embed, observation_space
from .pokemon_env import OPPONENT_POLICIES, _GymPlayer, _SeededRandomPlayer
from .reward import REWARDS
from .reward_3v3 import reward_for_step, team_state
from .teams import BATTLE_FORMAT, POOL
from .teams_3v3 import AGENT_TEAM, TEAM_SIZE, PoolTeamBuilder3v3

MAX_DECISIONS = 300


def server_configuration(port):
    return LocalhostServerConfiguration._replace(
        websocket_url=f"ws://localhost:{port}/showdown/websocket"
    )


class PokemonEnv3v3(gym.Env):
    """Expõe um passo para cada pedido de decisão em singles."""

    def __init__(self, reward="sparse", *, opponent_identity=True, opponent_policy="random",
                 opponent_pool=POOL):
        super().__init__()
        if reward not in REWARDS:
            raise ValueError(f"Recompensa desconhecida: {reward}")
        port = int(environ.get("POKEIA_SHOWDOWN_PORT", "8001"))
        if port == 8000:
            raise ValueError("A porta 8000 está reservada para a demo.")
        self.reward_mode = reward
        self.action_space = gym.spaces.Discrete(N_ACTIONS)
        self.observation_space = observation_space(opponent_identity)
        self.state = ObservationState3v3(opponent_identity)
        self.pool = PoolTeamBuilder3v3(opponent_pool)
        suffix = uuid4().hex[:10]
        options = dict(
            battle_format=BATTLE_FORMAT,
            server_configuration=server_configuration(port),
            max_concurrent_battles=1,
            start_listening=False,
        )
        self._agent = _GymPlayer(
            AccountConfiguration(f"sw{suffix}", None), team=AGENT_TEAM,
            infer_abilities=False, **options,
        )
        self._opponent = OPPONENT_POLICIES[opponent_policy](
            AccountConfiguration(f"op{suffix}", None), team=self.pool, **options,
        )
        self._listeners = {}
        self._challenge = None
        self._closed = False
        self._failed = False
        self.battle = None

    def _receive(self):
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
        self.decisions = 0
        self.invalid_actions = 0
        self.automatic_actions = 0
        self.voluntary_switches = 0
        self.forced_switches = 0
        self.battle = None
        if not self._listeners:
            for player in (self._agent, self._opponent):
                client = player.ps_client
                self._listeners[client] = asyncio.run_coroutine_threadsafe(
                    client.listen(), client.loop,
                )
        self._challenge = asyncio.run_coroutine_threadsafe(
            self._agent.battle_against(self._opponent, n_battles=1), self._agent.ps_client.loop,
        )
        self.battle = self._receive()
        self.state.update(self.battle)
        return embed(self.battle, self.state), self._info(team_state(self.battle))

    def action_masks(self):
        return action_mask(available_actions(self.battle))

    def step(self, action, *, automatic=False):
        battle = self.battle
        if self._closed or self._failed or battle is None or battle.finished:
            raise gym.error.ResetNeeded("Reinicie a batalha antes de chamar step.")
        if not self.action_space.contains(action):
            raise ValueError(f"Ação fora de Discrete({N_ACTIONS}): {action}")

        actions = available_actions(battle)
        if not actions or automatic:
            self.automatic_actions += 1
        if actions and action not in actions:
            self.invalid_actions += 1
            action = self.np_random.choice(np.flatnonzero(action_mask(actions)))
        order = order_for_action(battle, actions, action)
        label = describe_order(order)
        is_switch = label.startswith("troca:")
        voluntary = is_switch and not battle.force_switch
        self.voluntary_switches += int(voluntary)
        self.forced_switches += int(is_switch and battle.force_switch)
        self.decisions += 1

        before = team_state(battle)
        self._agent.submit(order)
        self.battle = self._receive()
        used = self.state.update(self.battle)
        after = team_state(self.battle)
        terminated = self.battle.finished
        truncated = not terminated and self.decisions >= MAX_DECISIONS
        reward = reward_for_step(self.reward_mode, self.battle.won, before, after)
        observation = embed(self.battle, self.state)
        info = self._info(after, truncated) | {
            "acao": label, "voluntaria": int(voluntary), "golpes_usados": used,
        }
        if truncated:
            self._finish_episode()
        return observation, reward, terminated, truncated, info

    def _info(self, totals, truncated=False):
        return {
            "vitoria": int(bool(self.battle.won)),
            "turnos": self.battle.turn,
            "truncada": int(truncated),
            "restantes_agente": TEAM_SIZE - totals[0][1],
            "restantes_oponente": TEAM_SIZE - totals[1][1],
            "trocas_voluntarias": self.voluntary_switches,
            "trocas_forcadas": self.forced_switches,
            "especies_oponente": ";".join(self.pool.last_species),
            "decisoes": self.decisions,
            "n_acoes_invalidas": self.invalid_actions,
            "n_acoes_automaticas": self.automatic_actions,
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
