"""Carrega políticas treinadas e aplica a máscara durante a inferência."""

import json
from pathlib import Path

import numpy as np

from .q_learning import TABLE_SHAPE, discretize


class TabularPolicy:
    """Argmax mascarado com acesso à linha consultada na tabela."""

    def __init__(self, table, memory_signal):
        self.table = table
        self.memory_signal = memory_signal

    def decision(self, mask, battle, state):
        index = discretize(battle, state, self.memory_signal)
        values = self.table[index]
        valid = np.flatnonzero(mask)
        return int(valid[values[valid].argmax()]), index, values

    def __call__(self, observation, mask, battle, state):
        action, _, _ = self.decision(mask, battle, state)
        return action


def load_policy(run_dir, *, checkpoint=None):
    """Retorna as opções do run e uma função de decisão determinística."""
    run_dir = Path(run_dir)
    config = json.loads((run_dir / "config.json").read_text(encoding="utf-8"))
    algo = config["algo"]
    if algo == "qlearning":
        table = np.load(run_dir / "model.npy" if checkpoint is None else checkpoint)
        if table.shape != TABLE_SHAPE:
            raise ValueError(f"Dimensões inesperadas na tabela de {run_dir}: {table.shape}")

        return config, TabularPolicy(table, config.get("memory_signal", "hp_delta"))

    model_path = run_dir / "model.zip" if checkpoint is None else checkpoint
    if algo == "ppo":
        from sb3_contrib import MaskablePPO

        model = MaskablePPO.load(model_path, device="cpu")

        def ppo(observation, mask, battle, state):
            action, _ = model.predict(observation, action_masks=mask, deterministic=True)
            return int(action.item())

        return config, ppo

    if algo == "dqn":
        import torch
        from stable_baselines3 import DQN

        model = DQN.load(model_path, device="cpu")
        model.policy.set_training_mode(False)

        def dqn(observation, mask, battle, state):
            inputs, _ = model.policy.obs_to_tensor(observation)
            with torch.inference_mode():
                values = model.q_net(inputs)[0].cpu().numpy()
            valid = np.flatnonzero(mask)
            return int(valid[values[valid].argmax()])

        return config, dqn

    raise ValueError(f"Algoritmo desconhecido: {algo}")
