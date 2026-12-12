import json
from types import SimpleNamespace

import numpy as np
import torch
from stable_baselines3 import DQN

from agents.policy import load_policy


def test_dqn_argmax_ignora_acoes_indisponiveis(tmp_path, monkeypatch):
    (tmp_path / "config.json").write_text(json.dumps({"algo": "dqn"}))
    fake_model = SimpleNamespace(
        policy=SimpleNamespace(
            set_training_mode=lambda _: None,
            obs_to_tensor=lambda obs: (torch.as_tensor(obs).unsqueeze(0), False),
        ),
        q_net=lambda _: torch.tensor([[10.0, 2.0, 4.0, 8.0]]),
    )
    monkeypatch.setattr(DQN, "load", lambda *_args, **_kwargs: fake_model)
    _, choose = load_policy(tmp_path)
    observation = np.zeros(56, dtype=np.float32)
    assert choose(observation, np.array([False, True, True, False]), None, None) == 2
