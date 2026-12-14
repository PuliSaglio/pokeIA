"""Verifica regras do 3v3 sem conectar ao Showdown."""

from types import SimpleNamespace

import gymnasium as gym
import numpy as np
import pytest
from poke_env.battle import Move, Pokemon
from poke_env.player.battle_order import ForfeitBattleOrder

from env.actions_3v3 import N_ACTIONS, action_mask, available_actions, order_to_action
from env.observation_3v3 import (
    ABILITIES, MEMORY, OBS_SIZE, OBS_SIZE_WITH_IDENTITY, OPP_ABILITIES, OPP_BASE_STATS,
    OPP_TEAM, OWN_BOOSTS, TURN, ObservationState3v3, embed, observation_space,
)
from env.pokemon_env_3v3 import MAX_DECISIONS, PokemonEnv3v3
from env.reward_3v3 import reward_for_step, team_state
from env.teams import POOL, packed_species
from env.teams_3v3 import AGENT_TEAM, POKEDEX, PoolTeamBuilder3v3, parse_team
from evaluate_3v3 import baseline_action


def pokemon(species):
    mon = Pokemon(gen=3, species=species, infer_abilities=False)
    mon.set_hp_status("100/100")
    return mon


@pytest.fixture
def battle():
    swampert, charizard, venusaur = map(pokemon, ("swampert", "charizard", "venusaur"))
    chimecho, skarmory = map(pokemon, ("chimecho", "skarmory"))
    return SimpleNamespace(
        team={"p1: Swampert": swampert, "p1: Brasa": charizard, "p1: Venusaur": venusaur},
        opponent_team={"p2: Sino": chimecho, "p2: Skarmory": skarmory},
        active_pokemon=swampert, opponent_active_pokemon=chimecho,
        available_moves=[Move("icebeam", gen=3), Move("earthquake", gen=3)],
        available_switches=[venusaur, charizard], force_switch=False,
        turn=160, player_role="p1", _replay_data=[], finished=False, won=None,
    )


def test_time_fixo():
    slots = parse_team(AGENT_TEAM)
    assert slots == (
        ("swampert", ("earthquake", "surf", "icebeam", "toxic")),
        ("charizard", ("flamethrower", "dragonclaw", "earthquake", "aerialace")),
        ("venusaur", ("gigadrain", "sludgebomb", "sleeppowder", "synthesis")),
    )
    suicidas = {"explosion", "selfdestruct", "memento", "destinybond", "healingwish"}
    assert all(suicidas.isdisjoint(moves) for _, moves in slots)


def test_mascara_preserva_slots_e_ordem_dos_golpes(battle):
    actions = available_actions(battle)
    assert action_mask(actions).tolist() == [True, False, True, False, False, True, True]
    assert actions[5].species == "charizard"
    assert actions[6].species == "venusaur"
    battle.available_switches.reverse()
    assert available_actions(battle) == actions


def test_mascara_de_troca_forcada(battle):
    battle.force_switch = True
    assert action_mask(available_actions(battle)).tolist() == [
        False, False, False, False, False, True, True,
    ]


def test_mascara_sem_trocas_e_sem_acoes(battle):
    battle.available_switches = []
    assert action_mask(available_actions(battle)).tolist() == [
        True, False, True, False, False, False, False,
    ]
    battle.available_moves = [Move("struggle", gen=3)]
    assert not available_actions(battle)
    assert action_mask(available_actions(battle)).all()


@pytest.mark.parametrize("identity, size", [(False, OBS_SIZE), (True, OBS_SIZE_WITH_IDENTITY)])
def test_observacao_limites_e_layout(battle, identity, size):
    battle.active_pokemon.boost("atk", -6)
    obs = embed(battle, ObservationState3v3(identity))
    assert obs.shape == (size,)
    assert obs.dtype == np.float32
    assert observation_space(identity).contains(obs)
    assert obs[OWN_BOOSTS.start] == -1
    np.testing.assert_allclose(obs[OPP_TEAM], [2 / 3, 0])
    assert obs[TURN] == 1


def test_identidade_com_habilidade_possivel_e_conhecida(battle):
    state = ObservationState3v3()
    opponent = battle.opponent_active_pokemon
    obs = embed(battle, state)
    expected = np.zeros(len(ABILITIES))
    expected[ABILITIES.index("levitate")] = 1
    np.testing.assert_array_equal(obs[OPP_ABILITIES], expected)
    assert obs[OPP_BASE_STATS.start] == pytest.approx(65 / 255)
    opponent.ability = "Thick Fat"
    expected.fill(0)
    expected[ABILITIES.index("thickfat")] = 1
    np.testing.assert_array_equal(embed(battle, state)[OPP_ABILITIES], expected)
    opponent.ability = "Torrent"
    assert not embed(battle, state)[OPP_ABILITIES].any()


def test_recompensas_e_hp_nao_revelado(battle):
    del battle.opponent_team["p2: Skarmory"]
    before = team_state(battle)
    assert before == ((3, 0), (3, 0))
    battle.opponent_active_pokemon.faint()
    battle.active_pokemon.set_hp_status("50/100")
    after = team_state(battle)
    assert after == ((2.5, 0), (2, 1))
    assert reward_for_step("shaped", True, before, after) == pytest.approx(1 + 0.5 * 0.5 / 3 + 0.1)
    assert reward_for_step("shaped", None, after, before) == pytest.approx(-0.5 * 0.5 / 3 - 0.1)
    assert reward_for_step("sparse", True, before, after) == 1
    assert reward_for_step("sparse", False, before, after) == -1
    assert reward_for_step("sparse", None, before, after) == 0


def test_pool_sem_repeticao_e_com_semente():
    first, second = PoolTeamBuilder3v3(), PoolTeamBuilder3v3()
    first.rng.seed(42)
    second.rng.seed(42)
    for _ in range(25):
        packed = first.yield_team()
        assert packed == second.yield_team()
        species = tuple(map(packed_species, packed.split("]")))
        assert first.last_species == species
        assert len({POKEDEX.get(name, {}).get("baseSpecies", name) for name in species}) == 3


def test_pool_trata_formas_como_a_mesma_especie():
    species = {"deoxys", "deoxysattack", "deoxysdefense", "tauros"}
    with pytest.raises(ValueError, match="pelo menos 3"):
        PoolTeamBuilder3v3(packed for packed in POOL if packed_species(packed) in species)


def test_memoria_volta_quando_a_especie_retorna(battle):
    state = ObservationState3v3()
    chimecho = battle.opponent_active_pokemon
    battle._replay_data.extend([
        ["", "move", "p1a: Brasa", "Earthquake", "p2a: Sino"],
        ["", "-immune", "p2a: Sino", "[from] ability: Levitate"],
        ["", "switch", "p2a: Skarmory", "Skarmory, M", "100/100"],
        ["", "move", "p2a: Skarmory", "Earthquake", "p1a: Brasa"],
        ["", "-immune", "p1a: Brasa"],
    ])
    battle.opponent_active_pokemon = battle.opponent_team["p2: Skarmory"]
    assert state.update(battle) == [(1, 2)]
    assert not embed(battle, state)[MEMORY].any()
    assert not state.update(battle)
    battle.opponent_active_pokemon = chimecho
    assert np.flatnonzero(embed(battle, state)[MEMORY]).tolist() == [6]
    state.reset()
    assert not embed(battle, state)[MEMORY].any()


def test_baseline_mapeia_golpe_e_troca_com_fallback(battle):
    from poke_env.player import Player

    order = Player.create_order(battle.available_switches[0])
    assert order_to_action(order, battle.active_pokemon) == 6
    order = Player.create_order(Move("icebeam", gen=3))
    player = SimpleNamespace(choose_move=lambda _: order)
    mask = action_mask(available_actions(battle))
    assert baseline_action(player, mask, battle) == (2, False)
    order = Player.create_order(Move("struggle", gen=3))
    assert baseline_action(player, mask, battle) == (0, True)


def offline_env(battle):
    env = PokemonEnv3v3.__new__(PokemonEnv3v3)
    env._closed = env._failed = False
    env.action_space = gym.spaces.Discrete(N_ACTIONS)
    env.battle = battle
    env.reward_mode = "sparse"
    env.state = ObservationState3v3()
    env.pool = SimpleNamespace(last_species=("chimecho", "skarmory", "ditto"))
    env.decisions = env.invalid_actions = env.automatic_actions = 0
    env.voluntary_switches = env.forced_switches = 0
    orders = []
    env._agent = SimpleNamespace(submit=orders.append)
    env._receive = lambda: battle
    return env, orders


def test_step_corrige_invalida_e_envia_struggle(battle):
    env, orders = offline_env(battle)
    battle.available_switches = []
    battle.available_moves = [Move("icebeam", gen=3)]
    _, _, _, _, info = env.step(6)
    assert orders[-1].order.id == "icebeam"
    assert info["n_acoes_invalidas"] == 1
    battle.available_moves = [Move("struggle", gen=3)]
    battle.valid_orders = [type(orders[-1])(battle.available_moves[0])]
    _, _, _, _, info = env.step(6)
    assert info["n_acoes_invalidas"] == 1
    assert info["n_acoes_automaticas"] == 1
    assert info["acao"] == "struggle"


def test_limite_de_decisoes_desiste_e_trunca(battle):
    env, orders = offline_env(battle)
    env.decisions = MAX_DECISIONS - 1
    env._challenge = SimpleNamespace(result=lambda timeout: None)
    finished = SimpleNamespace(**(vars(battle) | {"finished": True, "won": False}))
    states = iter((battle, finished))
    env._receive = lambda: next(states)
    _, reward, terminated, truncated, info = env.step(0)
    assert not terminated and truncated
    assert reward == 0
    assert info["truncada"] == 1
    assert info["decisoes"] == MAX_DECISIONS
    assert isinstance(orders[-1], ForfeitBattleOrder)
