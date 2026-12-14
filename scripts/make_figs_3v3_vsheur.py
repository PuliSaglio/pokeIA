"""Figuras 10 e 11: configuração C treinada contra o aleatório (C) e contra o heurístico (D)."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from analise_3v3 import OPPONENTS, configuration
from make_figs_3v3 import AQUA, BLUE, GRAY, MAGENTA, OUT, STEPS, plt, save, style
from dados_3v3 import OPP_LABELS

EVAL = Path("results/eval/3v3")
D_COLOR = "#7b4fd6"
COLORS = {"C": AQUA, "D": D_COLOR, "baseline-heuristic": MAGENTA, "baseline-random": GRAY}
LABELS = {"C": "C · treino vs aleatório", "D": "D · treino vs heurístico",
          "baseline-heuristic": "Heurística", "baseline-random": "Aleatório"}


def below(ax, columns, offset):
    ax.legend(frameon=False, ncol=columns, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, offset))


def tag(frame):
    frame = frame.copy()
    frame["configuracao"] = frame.run.map(configuration)
    return frame


def victories_and_curve(summary, checkpoints, out):
    fig, (left, right) = plt.subplots(1, 2, figsize=(13, 5))
    width = 0.2
    keys = ("baseline-random", "C", "D", "baseline-heuristic")
    for i, key in enumerate(keys):
        rows = summary[summary.configuracao.eq(key)].groupby("oponente").taxa_vitoria
        avg, low, high = (rows.agg(f).reindex(OPPONENTS) for f in ("mean", "min", "max"))
        x = np.arange(len(OPPONENTS)) + (i - 1.5) * width
        left.bar(x, avg, width * 0.9, color=COLORS[key], label=LABELS[key])
        if key in ("C", "D"):
            left.errorbar(x, avg, yerr=[avg - low, high - avg], fmt="none", ecolor="#333", lw=1, capsize=3)
    left.set_xticks(range(len(OPPONENTS)), [OPP_LABELS[o] for o in OPPONENTS])
    left.set_ylim(0, 1.05)
    left.set_title("Vitórias na avaliação final (1000 batalhas, seed 42)")
    style(left, "Vitórias")
    below(left, 2, -0.10)

    samples = checkpoints[checkpoints.oponente.eq("heuristic")]
    for key in ("C", "D"):
        grouped = samples[samples.configuracao.eq(key)].groupby("passos").taxa_vitoria
        avg = grouped.mean()
        right.fill_between(avg.index, grouped.min(), grouped.max(), color=COLORS[key], alpha=0.15, lw=0)
        right.plot(avg.index, avg, color=COLORS[key], marker="o", ms=4, lw=2, label=LABELS[key])
    base = summary.loc[summary.configuracao.eq("baseline-heuristic") & summary.oponente.eq("heuristic"),
                       "taxa_vitoria"].mean()
    right.axhline(base, color=MAGENTA, linestyle="--", lw=1.15, label=LABELS["baseline-heuristic"])
    right.xaxis.set_major_formatter(STEPS)
    right.set_xlabel("Passos de treino")
    right.set_title("Checkpoints contra o heurístico (500 batalhas)")
    style(right, "Vitórias")
    below(right, 3, -0.17)

    def rate(key, opp):
        return summary.loc[summary.configuracao.eq(key) & summary.oponente.eq(opp), "taxa_vitoria"].mean()
    title = (f"Treinar contra o heurístico: {rate('D', 'heuristic'):.1%} contra ele "
             f"({rate('C', 'heuristic'):.1%} em C), mas {rate('D', 'random'):.1%} contra o aleatório "
             f"({rate('C', 'random'):.1%})")
    save(fig, out, "10_treino_vs_heuristico.png", title,
         "Média de 3 seeds de treino · Hastes e faixas de mínimo–máximo entre seeds · Ambos shaped, só tipos",
         bottom=0.08)


def behaviour(switches, out):
    data = switches[switches.oponente.eq("heuristic")]
    keys = ("C", "D", "baseline-heuristic")
    fig, (left, right) = plt.subplots(1, 2, figsize=(13, 5))
    rates = (data[data.recorte.eq("heuristica")].groupby("configuracao")
             [["taxa_troca_desvantagem", "taxa_troca_sem_desvantagem", "fracao_reserva_melhor"]]
             .mean().reindex(keys))
    x = np.arange(len(keys))
    left.bar(x - 0.27, rates.taxa_troca_desvantagem, 0.26, color=BLUE, label="Troca em desvantagem")
    left.bar(x, rates.taxa_troca_sem_desvantagem, 0.26, color=GRAY, label="Troca sem desvantagem")
    left.bar(x + 0.27, rates.fracao_reserva_melhor, 0.26, color="#b5d3f5", label="Reserva escolhido é melhor")
    left.set_xticks(x, [LABELS[k].replace(" · ", "\n") for k in keys])
    left.set_title("Trocas pela régua do heurístico (matchup < −2)")
    style(left, "Fração")
    below(left, 2, -0.24)

    def share(section, action):
        rows = data[data.recorte.eq(section)]
        cols = [c for c in rows.columns if c.startswith("acao_")]
        totals = rows.groupby("configuracao")[cols].sum()
        return (totals[f"acao_{action}"] / totals.sum(axis=1)).reindex(keys)

    cases = {
        "Charizard sai\n(vs Água/Pedra/Elétrico)": share("charizard", "troca:venusaur")
        + share("charizard", "troca:swampert"),
        "Swampert usa Ice Beam\n(vs Grama)": share("swampert", "icebeam"),
        "Venusaur usa Sleep Powder\n(vs Fogo/Voador/Gelo/Psíquico)": share("venusaur", "sleeppowder"),
    }
    width = 0.26
    for i, key in enumerate(keys):
        values = [series[key] for series in cases.values()]
        right.bar(np.arange(len(cases)) + (i - 1) * width, values, width * 0.9, color=COLORS[key], label=LABELS[key])
    right.set_xticks(range(len(cases)), list(cases), fontsize=9)
    right.set_title("Escolhas nas situações difíceis de cada Pokémon")
    style(right, "Fração das decisões")
    below(right, 3, -0.17)
    d = rates.loc["D"]
    save(fig, out, "11_trocas_vs_heuristico.png",
         f"D troca mais, mas {d.taxa_troca_sem_desvantagem:.0%} das decisões sem desvantagem viram troca",
         "Avaliações contra o heurístico · Média de 3 seeds", bottom=0.08)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    summary = tag(pd.read_csv(EVAL / "summary.csv"))
    checkpoints = tag(pd.concat([pd.read_csv(EVAL / "checkpoints.csv"),
                                 pd.read_csv(EVAL / "checkpoints-vsheur.csv")]))
    switches = pd.read_csv(EVAL / "vsheur" / "trocas.csv")
    args.out.mkdir(parents=True, exist_ok=True)
    victories_and_curve(summary, checkpoints, args.out)
    behaviour(switches, args.out)
    print(f"Figuras 10–11 geradas em {args.out}.")


if __name__ == "__main__":
    main()
