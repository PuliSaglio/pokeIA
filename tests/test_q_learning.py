import json
from types import SimpleNamespace

import numpy as np
from poke_env.battle import PokemonType
import pytest

from agents.policy import load_policy
from agents.q_learning import EARTHQUAKE, TABLE_SHAPE, discretize
from env.observation import ObservationState
from scripts.eval_checkpoints import select_checkpoints


@pytest.fixture
def battle():
    opponent = SimpleNamespace(
        type_1=PokemonType.PSYCHIC, type_2=None, fainted=False, current_hp_fraction=1.0,
    )
    return SimpleNamespace(active_pokemon=opponent, opponent_active_pokemon=opponent)


@pytest.mark.parametrize("hp_zero, immune", [(True, False), (False, True)])
def test_discretize_usa_bit_do_modo(battle, hp_zero, immune):
    state = ObservationState(earthquake_no_hp_loss=hp_zero)
    state.move_immunities[EARTHQUAKE] = immune
    noisy = discretize(battle, state)
    state.memory_signal = "immune"
    exact = discretize(battle, state)
    assert noisy[:-1] == exact[:-1]
    assert noisy[-1] == hp_zero
    assert exact[-1] == immune


@pytest.mark.parametrize("config_signal, expected_action", [(None, 2), ("immune", 1)])
def test_politica_tabular_usa_config_e_checkpoint(tmp_path, battle, config_signal, expected_action):
    config = {"algo": "qlearning"}
    if config_signal:
        config["memory_signal"] = config_signal
    (tmp_path / "config.json").write_text(json.dumps(config))
    state = ObservationState(earthquake_no_hp_loss=True)
    table = np.zeros(TABLE_SHAPE, dtype=np.float32)
    index = discretize(battle, state)
    table[(*index[:-1], 0, 1)] = 1
    table[(*index[:-1], 1, 2)] = 1
    checkpoint = tmp_path / "model_10000_steps.npy"
    np.save(checkpoint, table)
    _, choose = load_policy(tmp_path, checkpoint=checkpoint)
    assert choose(None, np.ones(4, dtype=bool), battle, state) == expected_action
    assert choose(None, np.array([False, False, False, True]), battle, state) == 3
    battle.opponent_active_pokemon.current_hp_fraction = 0.5
    assert choose(None, np.ones(4, dtype=bool), battle, state) == EARTHQUAKE
    assert choose(None, np.array([False, True, True, True]), battle, state) == 1


def test_checkpoints_escolhe_menor_no_empate_e_prefere_modelo_final(tmp_path):
    checkpoints = tmp_path / "checkpoints"
    checkpoints.mkdir()
    for step in (70_000, 80_000, 300_000):
        (checkpoints / f"model_{step}_steps.zip").touch()
    final = tmp_path / "model.zip"
    final.touch()
    assert select_checkpoints(tmp_path, {"algo": "dqn", "timesteps": 300_000}, (75_000, 300_000)) == [
        (70_000, checkpoints / "model_70000_steps.zip"), (300_000, final),
    ]
