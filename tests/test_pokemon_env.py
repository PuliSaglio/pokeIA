import numpy as np
import pytest
from stable_baselines3.common.env_checker import check_env

from env import PokemonEnv
from env.observation import MEMORY_SLICE, OBS_SIZE, embed
from env.groups import opponent_group
from env.teams import PoolTeamBuilder, packed_species, pool_for_species


@pytest.fixture
def battle_env():
    env = PokemonEnv()
    try:
        yield env
    finally:
        env.close()


def test_sb3_contract(battle_env):
    check_env(battle_env)


def test_random_policy_completes_five_episodes(battle_env):
    rng = np.random.default_rng(11)
    for episode in range(5):
        battle_env.reset(seed=11 if episode == 0 else None)
        for _ in range(200):
            action = rng.choice(np.flatnonzero(battle_env.action_masks()))
            _, _, terminated, truncated, info = battle_env.step(action)
            if terminated or truncated:
                assert info["especie_oponente"]
                assert info["turnos"] > 0
                assert info["n_acoes_invalidas"] == 0
                break
        else:
            pytest.fail("A batalha aleatória não terminou em 200 passos.")


@pytest.mark.parametrize("include_types", [False, True])
def test_embed_real_battle(include_types):
    env = PokemonEnv(include_type_multipliers=include_types)
    try:
        observation, _ = env.reset(seed=23)
        for _ in range(5):
            assert observation.shape == (OBS_SIZE + 4 * include_types,)
            assert observation.dtype == np.float32
            assert env.observation_space.contains(observation)
            np.testing.assert_array_equal(observation, embed(env.battle, env.state))
            action = np.flatnonzero(env.action_masks())[0]
            observation, _, terminated, truncated, _ = env.step(action)
            assert env.observation_space.contains(observation)
            if terminated or truncated:
                break
    finally:
        env.close()


@pytest.mark.parametrize("packed, type_multiplier", [
    ("Misdreavus|||Levitate|splash|||||||", 0.25),
    ("Pidgeot|||KeenEye|splash|||||||", 0.0),
])
def test_move_memory_clears_on_reset(packed, type_multiplier):
    env = PokemonEnv(include_type_multipliers=True, opponent_pool=[packed])
    try:
        initial, _ = env.reset(seed=2)
        assert env.action_masks()[0]
        np.testing.assert_array_equal(initial[MEMORY_SLICE], [-1, -1, -1, -1])
        assert initial[OBS_SIZE] == type_multiplier
        assert not env.state.earthquake_no_hp_loss
        after, _, _, _, _ = env.step(0)
        np.testing.assert_array_equal(after[MEMORY_SLICE], [0, -1, -1, -1])
        assert env.state.earthquake_no_hp_loss
        reset, _ = env.reset()
        np.testing.assert_array_equal(reset[MEMORY_SLICE], [-1, -1, -1, -1])
        assert not env.state.earthquake_no_hp_loss
    finally:
        env.close()


def test_unavailable_move_is_replaced_and_counted():
    env = PokemonEnv(opponent_pool=["Misdreavus|||Levitate|splash|||||||"])
    try:
        env.reset(seed=2)
        for _ in range(16):
            _, _, terminated, _, info = env.step(0)
            assert not terminated
            assert info["n_acoes_invalidas"] == 0
        assert not env.action_masks()[0]
        assert env.action_masks()[1:].all()
        observation, reward, terminated, _, info = env.step(0)
        assert info["n_acoes_invalidas"] == 1
        assert not terminated
        assert reward == 0
        assert np.count_nonzero(observation[MEMORY_SLICE][1:] >= 0) == 1
    finally:
        env.close()


@pytest.mark.parametrize(
    "species, immune",
    [("chimecho", True), ("latios", True), ("skarmory", True), ("tauros", False)],
)
def test_immune_memory_uses_showdown_event(species, immune):
    env = PokemonEnv(memory_signal="immune", opponent_pool=pool_for_species(species))
    try:
        obs, _ = env.reset(seed=42)
        np.testing.assert_array_equal(obs[-4:], [0, 0, 0, 0])
        obs, _, _, _, info = env.step(0)
        assert info["golpes_usados"] == [0]
        assert info["golpes_imunes"] == ([0] if immune else [])
        np.testing.assert_array_equal(obs[-4:], [immune, 0, 0, 0])
        assert env.observation_space.contains(obs)
        obs, _ = env.reset(seed=42)
        np.testing.assert_array_equal(obs[-4:], [0, 0, 0, 0])
    finally:
        env.close()


def test_levitate_share_oversamples_sets():
    natural = PoolTeamBuilder()
    boosted = PoolTeamBuilder(levitate_share=0.30)
    forced = PoolTeamBuilder(levitate_share=1)
    for builder in (natural, boosted, forced):
        builder.rng.seed(42)

    def fraction(builder):
        return sum(
            opponent_group(packed_species(builder.yield_team())) == "levitate"
            for _ in range(5_000)
        ) / 5_000

    assert 0 < fraction(natural) < 0.10
    assert 0.30 < fraction(boosted) < 0.40
    assert fraction(forced) == 1
