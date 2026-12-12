"""Q-Learning tabular com exploração e atualização mascaradas."""

import json
from pathlib import Path

import numpy as np

from env.observation import TYPE_INDEX, TYPES, combatants, hp_fraction
from env.teams import MOVE_IDS

TABLE_SHAPE = (len(TYPES), len(TYPES) + 1, 3, 3, 2, len(MOVE_IDS))
NO_SECOND_TYPE = len(TYPES)
EARTHQUAKE = MOVE_IDS.index("earthquake")
MEMORY_BITS = {
    "hp_delta": "earthquake_used_without_hp_loss",
    "immune": "earthquake_blocked_by_immunity",
}


def _hp_bin(hp):
    if hp > 0.66:
        return 2
    return int(hp > 0.33)


def discretize(battle, state, memory_signal=None):
    own, opponent = combatants(battle)
    if memory_signal is None:
        memory_signal = getattr(state, "memory_signal", "hp_delta")
    if memory_signal == "immune":
        memory_bit = state.move_immunities[EARTHQUAKE]
    elif memory_signal == "hp_delta":
        memory_bit = state.earthquake_no_hp_loss
    else:
        raise ValueError(f"Sinal de memória desconhecido: {memory_signal}")
    return (
        TYPE_INDEX[opponent.type_1],
        NO_SECOND_TYPE if opponent.type_2 is None else TYPE_INDEX[opponent.type_2],
        _hp_bin(hp_fraction(own)),
        _hp_bin(hp_fraction(opponent)),
        int(memory_bit),
    )


class QLearning:
    def __init__(
        self, *, seed, alpha, gamma, epsilon_start, epsilon_end, exploration_fraction,
        timesteps, memory_signal="hp_delta",
    ):
        self.table = np.zeros(TABLE_SHAPE, dtype=np.float32)
        self.visited_states = np.zeros(TABLE_SHAPE[:-1], dtype=bool)
        self.memory_signal = memory_signal
        self.rng = np.random.default_rng(seed)
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon_start = epsilon_start
        self.epsilon_end = epsilon_end
        self.decay_steps = max(1, exploration_fraction * timesteps)

    def select(self, state, mask, timestep, *, explore=True):
        valid = np.flatnonzero(mask)
        progress = min(timestep / self.decay_steps, 1.0)
        epsilon = self.epsilon_start + progress * (self.epsilon_end - self.epsilon_start)
        if explore and self.rng.random() < epsilon:
            return int(self.rng.choice(valid))
        values = self.table[state][valid]
        return int(self.rng.choice(valid[values == values.max()]))

    def update(self, state, action, reward, next_state, next_mask):
        self.visited_states[state] = True
        target = reward
        if next_state is not None:
            target += self.gamma * self.table[next_state][next_mask].max()
        index = (*state, action)
        self.table[index] += self.alpha * (target - self.table[index])

    def save(self, path: Path):
        np.save(path, self.table)
        metadata = {
            "axes": ["opponent_type_1", "opponent_type_2", "own_hp", "opponent_hp",
                     MEMORY_BITS[self.memory_signal], "action"],
            "memory_signal": self.memory_signal,
            "visited_state_indices": np.flatnonzero(self.visited_states).tolist(),
            "types": [kind.name for kind in TYPES],
            "no_second_type": NO_SECOND_TYPE,
            "hp_bin_upper_bounds": [0.33, 0.66, 1.0],
            "actions": list(MOVE_IDS),
            "dtype": str(self.table.dtype),
            "shape": list(self.table.shape),
            "alpha": self.alpha,
            "gamma": self.gamma,
            "epsilon_start": self.epsilon_start,
            "epsilon_end": self.epsilon_end,
            "decay_steps": self.decay_steps,
        }
        path.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n")
