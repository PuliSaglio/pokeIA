"""Gera as figuras do experimento 3v3 a partir dos CSVs de avaliação."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analise_3v3 import ACTIONS, EVAL_DIR, OPPONENTS
from dados_3v3 import (
    CONFIGS, EVAL_1V1, LABELS, OPP_LABELS, best_configuration, head_to_head,
    read_checkpoints, read_summary, win_stats,
)

BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00a888", "#f2a600", "#ee7fac"
TXT, TXT2, GRID, GRAY = "#191919", "#666666", "#e6e6e6", "#9c9c9c"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlecolor": TXT,
                     "axes.spines.top": False, "axes.spines.right": False})
COLORS = {
    "A": BLUE, "B": ORANGE, "C": AQUA, "Smoke": BLUE, "baseline-random": GRAY,
    "baseline-maxbp": YELLOW, "baseline-heuristic": MAGENTA,
}
PCT = plt.FuncFormatter(lambda value, _: f"{value:.0%}")
PP = plt.FuncFormatter(lambda value, _: f"{100 * value:.0f}")
STEPS = plt.FuncFormatter(lambda value, _: f"{value / 1000:g}k")
OUT = Path("report/3v3/figuras")


def present(rows, keys=CONFIGS):
    return tuple(config for config in keys if config in rows.configuracao.to_numpy())


def style(ax, ylabel, *, percent=True):
    ax.set_ylabel(ylabel)
    if percent:
        ax.yaxis.set_major_formatter(PCT)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)


def save(fig, out, filename, title, note=None, *, bottom=0.055):
    fig.suptitle(title, fontsize=13, fontweight="bold")
    if note:
        fig.text(0.5, 0.014, note, ha="center", color=TXT2, fontsize=9)
    fig.tight_layout(rect=(0, bottom, 1, 0.93))
    fig.savefig(out / filename, dpi=160, bbox_inches="tight")
    plt.close(fig)


def legend(ax, *, columns=3, below=False):
    position = {"loc": "upper center", "bbox_to_anchor": (0.5, -0.10)} if below else {}
    ax.legend(frameon=False, ncol=columns, fontsize=9, **position)


def bars(ax, rows, configs, metric, *, category="oponente", categories=OPPONENTS,
         labels=OPP_LABELS, confidence=False):
    ticks = np.arange(len(categories))
    width = 0.8 / max(1, len(configs))
    for index, config in enumerate(configs):
        samples = rows[rows.configuracao.eq(config)]
        subsets = [samples[samples[category].eq(key)] for key in categories]
        values = np.array([subset[metric].mean() for subset in subsets])
        positions = ticks + width * (index - (len(configs) - 1) / 2)
        ax.bar(positions, values, width * 0.90, color=COLORS[config], label=LABELS[config])
        if confidence:
            for position, value, subset in zip(positions, values, subsets):
                if subset.empty:
                    continue
                _, _, low, high, ci_low, ci_high = win_stats(subset)
                ax.vlines(position, ci_low, ci_high, color=TXT2, linewidth=0.9)
                ax.hlines((ci_low, ci_high), position - width * 0.14,
                          position + width * 0.14, color=TXT2, linewidth=0.9)
                if len(subset) > 1:
                    ax.vlines(position + width * 0.22, low, high, color=TXT, linewidth=2.3)
    ax.set_xticks(ticks, [labels[key] for key in categories])


def curves(ax, checkpoints, summary, configs, opponent, *, baselines=True):
    samples = checkpoints[checkpoints.oponente.eq(opponent)]
    for config in configs:
        grouped = samples[samples.configuracao.eq(config)].groupby("passos").taxa_vitoria
        avg = grouped.mean()
        if avg.empty:
            continue
        ax.fill_between(avg.index, grouped.min().to_numpy(), grouped.max().to_numpy(),
                        color=COLORS[config], alpha=0.15, lw=0)
        ax.plot(avg.index, avg, color=COLORS[config], marker="o", ms=4, lw=2, label=LABELS[config])
    if baselines:
        subset = summary[summary.oponente.eq(opponent)]
        for config in present(subset, CONFIGS[-3:]):
            value = subset.loc[subset.configuracao.eq(config), "taxa_vitoria"].mean()
            ax.axhline(value, color=COLORS[config], linestyle="--", lw=1.15, label=LABELS[config])
    if samples.empty:
        ax.text(0.5, 0.10, "Sem checkpoints avaliados neste painel", ha="center", transform=ax.transAxes)
    ax.xaxis.set_major_formatter(STEPS)
    ax.set_xlabel("Passos de treino")
    ax.set_title(f"Contra {OPP_LABELS[opponent].lower()}")
    style(ax, "Vitórias")
    if ax.get_legend_handles_labels()[0]:
        legend(ax, columns=2)


def final_wins(summary, out):
    fig, ax = plt.subplots(figsize=(11, 5.0))
    bars(ax, summary, present(summary), "taxa_vitoria", confidence=True)
    eligible = summary[summary.oponente.eq("heuristic")].groupby("configuracao").taxa_vitoria.mean()
    winner = eligible.idxmax()
    ax.set_ylim(0, 1.06)
    style(ax, "Vitórias")
    legend(ax, below=True)
    save(fig, out, "01_vitoria_por_oponente.png",
         f"{LABELS[winner]} tem a maior média de vitórias contra o heurístico ({eligible[winner]:.1%})",
         "A haste com pontas mostra o IC95 de Wilson agregado e a haste grossa mostra o mínimo–máximo entre seeds")


def checkpoint_curves(summary, checkpoints, out):
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.0))
    configs = present(summary, ("A", "B", "C", "Smoke"))
    for ax, opponent in zip(axes, ("heuristic", "random")):
        curves(ax, checkpoints, summary, configs, opponent)
    deviations = checkpoints.groupby(["oponente", "passos"]).taxa_vitoria.agg(lambda values: values.max() - values.min())
    if "heuristic" in deviations.index.get_level_values(0) and "random" in deviations.index.get_level_values(0):
        spreads = deviations.groupby(level=0).mean()
        most = spreads.idxmax()
        title = f"Os checkpoints se separam mais contra o {OPP_LABELS[most].lower()}"
    else:
        title = "O PPO smoke já supera o baseline aleatório nos checkpoints"
    save(fig, out, "02_checkpoints.png", title,
         "Faixas de mínimo–máximo entre seeds · Baselines tracejados · Inferência sem exploração")


def reward_comparison(summary, checkpoints, out):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.9))
    configs = present(summary, ("A", "B", "Smoke"))
    bars(axes[0], summary, configs, "taxa_vitoria", confidence=True)
    axes[0].set_ylim(0, 1.06)
    style(axes[0], "Vitórias finais")
    legend(axes[0], columns=2, below=True)
    curves(axes[1], checkpoints, summary, configs, "heuristic", baselines=False)
    means = summary[summary.oponente.eq("heuristic")].groupby("configuracao").taxa_vitoria.mean()
    title = "O PPO smoke usa recompensa shaped"
    if {"A", "B"} <= set(configs):
        gain = means["A"] - means["B"]
        title = f"Shaped tem {100 * gain:+.1f} pp frente a sparse contra o heurístico"
    save(fig, out, "03_sparse_shaped.png", title,
         "Ambas as configurações usam identidade do oponente · Hastes de Wilson e de mínimo–máximo entre seeds")


def identity_comparison(summary, contacts, out):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.9))
    configs = present(summary, ("A", "C", "Smoke"))
    bars(axes[0], summary, configs, "taxa_vitoria", confidence=True)
    axes[0].set_ylim(0, 1.06)
    style(axes[0], "Vitórias finais")
    legend(axes[0], columns=2, below=True)
    subset = contacts[contacts.oponente.eq("heuristic")]
    metric = "taxa_sem_efeito_quando_exposto"
    bars(axes[1], subset, configs, metric, category="grupo", categories=("geral", "voador", "levitate"),
         labels={"geral": "Todas", "voador": "Voador", "levitate": "Levitate"})
    style(axes[1], "Earthquake sem efeito · por exposição")
    axes[1].set_title("Primeiro contato contra o heurístico")
    means = subset[subset.grupo.eq("geral")].groupby("configuracao")[metric].mean()
    title = f"O PPO smoke escolhe Earthquake em {means['Smoke']:.1%} dos contatos imunes" if "Smoke" in configs else (
        f"A diferença com identidade é de {100 * (means['A'] - means['C']):+.1f} pp na taxa de Earthquake sem efeito"
    )
    save(fig, out, "04_identidade_tipos.png", title,
         "A exposição exige Swampert ou Charizard ativo diante de Voador ou de espécie que só tem Levitate")


def context_switches(switches, out):
    keys = present(switches, ("A", "B", "C", "Smoke", "baseline-random", "baseline-heuristic"))
    data = switches[switches.oponente.eq("heuristic") & switches.configuracao.isin(keys)]
    fields = ["taxa_troca_desvantagem", "taxa_troca_sem_desvantagem"]
    subsets = [data[data.recorte.eq(section)].groupby("configuracao")[fields].mean().reindex(keys)
               for section in ("heuristica", "tipo")]
    different = not np.allclose(subsets[0], subsets[1], equal_nan=True)
    fig, axes = plt.subplots(1, 2 if different else 1, figsize=(12 if different else 7, 5), squeeze=False)
    for ax, rates, title in zip(axes[0], subsets, ("Matchup heurístico < −2", "Fraqueza a um tipo rival")):
        ticks = np.arange(len(rates))
        ax.bar(ticks - 0.18, rates[fields[0]], 0.34, color=BLUE, label="Em desvantagem")
        ax.bar(ticks + 0.18, rates[fields[1]], 0.34, color=GRAY, label="Sem desvantagem")
        ax.set_xticks(ticks, [key.replace("baseline-", "") for key in rates.index], rotation=15)
        ax.set_title(title)
        style(ax, "Trocas por decisão elegível")
        legend(ax, columns=2)
    more = int((subsets[0][fields[0]] > subsets[0][fields[1]]).sum())
    save(fig, out, "05_trocas_desvantagem.png",
         f"{more} de {len(keys)} políticas trocam mais em desvantagem pela régua heurística",
         "Avaliações contra o heurístico · O denominador contém todas as decisões não forçadas com contexto")


def grass_case(switches, out):
    data = switches[switches.recorte.eq("swampert")]
    configs = present(data)
    labels = {
        "earthquake": "Earthquake", "surf": "Surf", "icebeam": "Ice Beam", "toxic": "Toxic",
        "troca:charizard": "→ Charizard", "troca:venusaur": "→ Venusaur", "outra": "Outra",
    }
    colors = (BLUE, AQUA, YELLOW, ORANGE, MAGENTA, GRAY, TXT2)
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), sharey=True)
    for ax, opponent in zip(axes, OPPONENTS):
        rows = data[data.oponente.eq(opponent)].copy()
        offset = np.zeros(len(configs))
        for (action, label), color in zip(labels.items(), colors):
            rows["proporcao"] = rows[f"acao_{action}"] / rows.decisoes.replace(0, np.nan)
            share = rows.groupby("configuracao").proporcao.mean().reindex(configs).fillna(0).to_numpy()
            ax.barh(range(len(configs)), share, left=offset, color=color, label=label)
            offset += share
        ax.set_yticks(range(len(configs)), [LABELS[key] for key in configs])
        ax.set_xlim(0, 1)
        ax.xaxis.set_major_formatter(PCT)
        ax.set_title(f"Contra {OPP_LABELS[opponent].lower()}")
    axes[0].invert_yaxis()
    handles, legend_labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, legend_labels, loc="lower center", ncol=7, frameon=False, fontsize=9)
    rates = data[data.oponente.eq("heuristic")].groupby("configuracao").taxa_troca.mean()
    winner = rates.idxmax()
    save(fig, out, "06_swampert_grama.png",
         f"Contra Grama, {LABELS[winner]} é quem mais troca Swampert diante do heurístico ({rates[winner]:.1%})")


def duration(switches, out):
    data = switches[switches.recorte.eq("geral")]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.7))
    for ax, (metric, label) in zip(axes, (
        ("turnos_medios", "Turnos por batalha"), ("restantes_agente_medio", "Restantes do agente"),
        ("restantes_oponente_medio", "Restantes do oponente"),
    )):
        bars(ax, data, present(data), metric)
        style(ax, label, percent=False)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, ncol=3, loc="lower center",
               bbox_to_anchor=(0.5, 0.045), fontsize=9)
    averages = data[data.oponente.eq("heuristic")].groupby("configuracao").turnos_medios.mean()
    longest = averages.idxmax()
    save(fig, out, "07_duracao_restantes.png",
         f"{LABELS[longest]} teve as batalhas mais longas contra o heurístico ({averages[longest]:.1f} turnos)",
         "Cada barra é a média das seeds disponíveis", bottom=0.17)


def difficult_species(summary, species, out):
    config = best_configuration(summary, "heuristic")
    data = species[
        species.nivel.eq("configuracao") & species.configuracao.eq(config) & species.oponente.eq("heuristic")
    ].sort_values(["taxa_vitoria", "especie"]).head(12)
    fig, ax = plt.subplots(figsize=(9, 5.6))
    if data.empty:
        ax.text(0.5, 0.5, "Menos de 30 batalhas por espécie nesta amostra", ha="center", transform=ax.transAxes)
        title = f"Espécies enfrentadas por {LABELS[config]}"
    else:
        ax.barh(data.especie, data.taxa_vitoria, color=COLORS[config])
        ax.invert_yaxis()
        for index, row in enumerate(data.itertuples()):
            label = f"{row.taxa_vitoria:.1%} · n={row.batalhas}"
            if row.taxa_vitoria < 0.85:
                ax.text(row.taxa_vitoria + 0.012, index, label, va="center", fontsize=9)
            else:
                ax.text(row.taxa_vitoria - 0.012, index, label, va="center", ha="right", color="white", fontsize=9)
        title = f"Equipes com {data.iloc[0].especie} tiveram a menor taxa de vitória do PPO {config}"
    ax.set_xlim(0, 1)
    ax.xaxis.set_major_formatter(PCT)
    ax.set_xlabel("Vitórias contra times com a espécie · oponente heurístico")
    save(fig, out, "08_especies_dificeis.png", title,
         f"{LABELS[config]} tem a maior média contra o heurístico · Mínimo de 30 batalhas agregadas")


def compare_formats(summary, out, path_1v1):
    data = list(head_to_head(summary, path_1v1))
    fig, ax = plt.subplots(figsize=(9.2, 4.7))
    x = np.arange(len(OPPONENTS))
    for index, (fmt, color) in enumerate((("1v1", BLUE), ("3v3", AQUA))):
        values = [rates - baseline for label, _, baseline, rates in data if label == fmt]
        means = np.array([value.mean() for value in values])
        err = np.maximum(0, [means - [value.min() for value in values], [value.max() for value in values] - means])
        positions = x + (index - 0.5) * 0.34
        ax.bar(positions, means, 0.30, yerr=err, capsize=3, ecolor=TXT2, color=color, label=fmt)
        for position, value in zip(positions, means):
            offset = 0.012 if value >= 0 else -0.017
            ax.text(position, value + offset, f"{100 * value:+.1f}", ha="center", va="bottom" if value >= 0 else "top", fontsize=9)
    ax.set_xticks(x, [OPP_LABELS[opponent] for opponent in OPPONENTS])
    ax.yaxis.set_major_formatter(PP)
    style(ax, "Ganho sobre a baseline aleatória (pp)", percent=False)
    ax.axhline(0, color=TXT2, lw=0.8)
    ax.margins(y=0.22)
    legend(ax, columns=2)
    fmt, opponent, baseline, rates = max(data, key=lambda row: row[3].mean() - row[2])
    config = "C" if "C" in summary.configuracao.to_numpy() else "Smoke"
    save(fig, out, "09_comparacao_1v1.png",
         f"O maior ganho sobre a política aleatória é no {fmt} contra {OPP_LABELS[opponent].lower()}",
         f"PPO shaped + memória de imunidade no 1v1 e {LABELS[config]} no 3v3 · Hastes de mínimo–máximo entre seeds")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eval-dir", type=Path, default=EVAL_DIR)
    parser.add_argument("--analise-dir", type=Path)
    parser.add_argument("--eval-1v1", type=Path, default=EVAL_1V1)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    files = args.analise_dir or args.eval_dir
    summary = read_summary(args.eval_dir / "summary.csv")
    checkpoints = read_checkpoints(args.eval_dir / "checkpoints.csv")
    switches = pd.read_csv(files / "trocas.csv")
    contacts = pd.read_csv(files / "primeiro_contato.csv")
    species = pd.read_csv(files / "especies.csv")
    args.out.mkdir(parents=True, exist_ok=True)
    final_wins(summary, args.out)
    checkpoint_curves(summary, checkpoints, args.out)
    reward_comparison(summary, checkpoints, args.out)
    identity_comparison(summary, contacts, args.out)
    context_switches(switches, args.out)
    grass_case(switches, args.out)
    duration(switches, args.out)
    difficult_species(summary, species, args.out)
    compare_formats(summary, args.out, args.eval_1v1)
    print(f"Figuras 01–09 geradas em {args.out}.")


if __name__ == "__main__":
    main()
