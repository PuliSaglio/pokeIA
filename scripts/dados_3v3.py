"""Carrega e agrega os CSVs usados no relatório e nas figuras 3v3."""

from pathlib import Path

import pandas as pd

from analise_3v3 import BASELINES, CONFIG_PREFIX, OPPONENTS, configuration
from evaluate import wilson

RUNS_DIR = Path("results/runs")
EVAL_1V1 = Path("results/eval/summary.csv")
CONFIGS = (*CONFIG_PREFIX, "Smoke", *BASELINES)
LABELS = {
    "A": "A · shaped + identidade",
    "B": "B · sparse + identidade",
    "C": "C · shaped, só tipos",
    "Smoke": "PPO smoke",
    "baseline-random": "Baseline random",
    "baseline-maxbp": "Baseline Max BP",
    "baseline-heuristic": "Baseline heurística",
}
OPP_LABELS = {"random": "Aleatório", "maxbp": "Max BP", "heuristic": "Heurístico"}
CHECKPOINT_TARGETS = (10_000, 20_000, 30_000, 50_000, 75_000, 100_000, 150_000, 200_000, 250_000, 300_000)


def read_summary(path):
    rows = pd.read_csv(path)
    rows["configuracao"] = rows.run.map(configuration)
    return rows[rows.configuracao.isin(CONFIGS)]


def read_checkpoints(path):
    if not path.is_file():
        return pd.DataFrame(columns=["configuracao", "oponente", "passos", "taxa_vitoria"])
    rows = pd.read_csv(path)
    if "oponente" not in rows:
        rows["oponente"] = "random"
    rows["configuracao"] = rows.run.map(configuration)
    return rows


def win_stats(rows):
    rates = rows.taxa_vitoria
    lower, upper = wilson(int(rows.vitorias.sum()), int(rows.episodios.sum()))
    return rates.mean(), rates.std(), rates.min(), rates.max(), lower, upper


def best_configuration(summary, opponent):
    rates = summary[summary.oponente.eq(opponent) & summary.configuracao.isin((*CONFIG_PREFIX, "Smoke"))]
    means = rates.groupby("configuracao").taxa_vitoria.mean()
    return means.idxmax()


def head_to_head(summary, path_1v1=EVAL_1V1):
    """Compara o controle C com o PPO 1v1 de memória de imunidade."""
    old = pd.read_csv(path_1v1)
    old = old[old.amostra.eq("pool") & old.grupo.eq("geral")]
    qualified = old.run.str.fullmatch(r"ppo-shaped-300k-immune-s[123]")
    config_3v3 = "C" if "C" in summary.configuracao.to_numpy() else "Smoke"
    for fmt, source, selected in (
        ("1v1", old, qualified),
        ("3v3", summary, summary.configuracao.eq(config_3v3)),
    ):
        for opponent in OPPONENTS:
            rows = source[source.oponente.eq(opponent)]
            baseline = rows.loc[rows.run.eq("baseline-random"), "taxa_vitoria"]
            ppo = source.loc[selected & source.oponente.eq(opponent), "taxa_vitoria"]
            if len(baseline) != 1 or ppo.empty:
                raise ValueError(f"Comparação incompleta em {fmt} contra {opponent}.")
            yield fmt, opponent, baseline.iloc[0], ppo
