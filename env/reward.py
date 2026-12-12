"""Recompensas por resultado e por variação do HP."""

REWARDS = ("sparse", "shaped")


def reward_for_step(
    mode: str,
    won: bool | None,
    previous_hp: tuple[float, float],
    current_hp: tuple[float, float],
) -> float:
    """Recebe as frações de HP na ordem agente, oponente."""
    outcome = 0.0 if won is None else (1.0 if won else -1.0)
    if mode == "sparse":
        return outcome
    if mode == "shaped":
        own_loss = previous_hp[0] - current_hp[0]
        opponent_loss = previous_hp[1] - current_hp[1]
        return outcome + 0.5 * (opponent_loss - own_loss)
    raise ValueError(f"Recompensa desconhecida: {mode}")
