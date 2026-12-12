"""Análise das lacunas (além do Levitate): figuras e tabelas de report/lacunas.md.

Usa só as avaliações já feitas (results/eval/<run>/<oponente>.csv): baselines e os três
algoritmos na configuração final (shaped, 300k, sinal de imunidade, 3 seeds).
Rodar da raiz: .venv/bin/python scripts/make_figs_lacunas.py
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from poke_env.data import GenData  # noqa: E402

from env.groups import LEVITATE_SPECIES  # noqa: E402

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00a888"
TXT, TXT2, GRID, GRAY, LGRAY = "#191919", "#666666", "#e6e6e6", "#9c9c9c", "#cfcfcf"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlecolor": TXT,
                     "axes.spines.top": False, "axes.spines.right": False})
OUT = Path("report/figuras")
pct = plt.FuncFormatter(lambda v, _: f"{v:.0%}")
M = ["earthquake", "surf", "icebeam", "toxic"]
MOVE_LABEL = {"earthquake": "Earthquake", "surf": "Surf", "icebeam": "Ice Beam", "toxic": "Toxic"}
MOVE_COLOR = {"earthquake": "#8a6a3b", "surf": BLUE, "icebeam": "#7fc4e8", "toxic": "#9b59b6"}
POLICIES = [("aleatorio", "Aleatório", LGRAY), ("maior_dano", "Maior dano", LGRAY),
            ("heuristica", "Heurística", GRAY), ("qlearning", "Q-Learning", AQUA),
            ("dqn", "DQN", ORANGE), ("ppo", "PPO", BLUE)]
LABEL = {k: lab for k, lab, _ in POLICIES}
COLOR = {k: c for k, _, c in POLICIES}
RL = ["qlearning", "dqn", "ppo"]


def load():
    runs = {"heuristica": ["baseline-heuristic"], "maior_dano": ["baseline-maxbp"],
            "aleatorio": ["baseline-random"]}
    for algo in RL:
        runs[algo] = [f"{algo}-shaped-300k-immune-s{i}" for i in (1, 2, 3)]
    frames = []
    for algo, names in runs.items():
        for run in names:
            for opp in ("random", "maxbp", "heuristic"):
                d = pd.read_csv(f"results/eval/{run}/{opp}.csv")
                frames.append(d.assign(algo=algo, run=run, oponente=opp))
    df = pd.concat(frames, ignore_index=True)

    gen = GenData.from_gen(3)
    dex, chart = gen.pokedex, gen.type_chart

    def mult(attack, types, species):
        value = np.prod([chart[t.upper()][attack.upper()] for t in types])
        if attack == "Ground" and (species in LEVITATE_SPECIES or species.startswith("unown")):
            value = 0
        if species == "shedinja" and value < 2:  # Wonder Guard
            value = 0
        return value

    rows = {}
    for s in df.especie_oponente.unique():
        e = dex[s]
        types = e["types"]
        rows[s] = dict(tipos="/".join(types), t1=types[0], t2=types[1] if len(types) > 1 else None,
                       defesa=e["baseStats"]["def"], defesa_esp=e["baseStats"]["spd"],
                       m_eq=mult("Ground", types, s), m_surf=mult("Water", types, s),
                       m_ice=mult("Ice", types, s))
    info = pd.DataFrame(rows).T
    df = df.join(info, on="especie_oponente")
    best_raw = df[["m_eq", "m_surf", "m_ice"]].max(axis=1)
    best_stab = np.maximum(df[["m_eq", "m_surf"]].max(axis=1), df.m_ice * 0.75)  # Ice Beam sem STAB

    def category(i):
        if df.especie_oponente.iat[i] == "shedinja":
            return "Shedinja"
        if df.m_eq.iat[i] == 0:
            return "imune a Earthquake"
        if best_raw.iat[i] >= 2:
            return "tem golpe 2× ou mais"
        if best_stab.iat[i] <= 0.8:
            return "tudo resistido"
        return "neutro"

    df["categoria"] = [category(i) for i in range(len(df))]
    df["melhor_ataque"] = pd.cut(best_stab, [-0.1, 0.1, 0.8, 1.2, 5],
                                 labels=["nenhum\n(Shedinja)", "só resistidos\nou Ice Beam neutro",
                                         "neutro", "super efetivo\n(2× ou 4×)"])
    return df


def shares(frame, by):
    t = frame.groupby(by)[M].sum()
    return t.div(t.sum(axis=1), axis=0)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(OUT / name, dpi=160)
    plt.close(fig)


def fig_shedinja(df):
    s = df[df.especie_oponente == "shedinja"]
    win = s.groupby("algo").vitoria.mean()
    tox = shares(s, "algo").toxic
    turns = s.groupby("algo").turnos.mean()
    fig, ax = plt.subplots(figsize=(8.5, 4))
    keys = [k for k, _, _ in POLICIES]
    ax.bar(range(len(keys)), [win[k] for k in keys], 0.62, color=[COLOR[k] for k in keys])
    for i, k in enumerate(keys):
        ax.text(i, win[k] + 0.03, f"{win[k]:.0%}", ha="center", color=TXT, fontsize=10)
    ax.set_xticks(range(len(keys)), [f"{LABEL[k]}\nToxic {tox[k]:.0%}\n{turns[k]:.1f} turnos" for k in keys],
                  fontsize=9)
    ax.set_ylim(0, 1.12); ax.yaxis.set_major_formatter(pct); ax.set_ylabel("Vitórias")
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.set_title("Shedinja (Wonder Guard): só o Toxic causa dano, e só o RL descobriu isso\n"
                 "(9 batalhas por baseline, 27 por algoritmo de RL)", fontsize=11)
    save(fig, "13_shedinja_toxic.png")
    return win, tox, turns


def fig_toxic_por_categoria(df):
    cats = list(df.melhor_ataque.cat.categories)
    t = shares(df[df.algo.isin(RL)], ["melhor_ataque", "algo"]).toxic.unstack()
    fig, ax = plt.subplots(figsize=(9, 4.2))
    x = np.arange(len(cats)); w = 0.26
    for i, algo in enumerate(RL):
        vals = [t.loc[c, algo] for c in cats]
        xs = x + (i - 1) * w
        ax.bar(xs, vals, w * 0.92, color=COLOR[algo], label=LABEL[algo])
        for xi, v in zip(xs, vals):
            ax.text(xi, v + 0.015, f"{v:.0%}", ha="center", fontsize=8.5, color=TXT)
    n_species = df.drop_duplicates("especie_oponente").groupby("melhor_ataque").size()
    ax.set_xticks(x, [f"{c}\n({n_species[c]} espécie{'s' if n_species[c] > 1 else ''})" for c in cats],
                  fontsize=9.5)
    ax.set_xlabel("Melhor ataque disponível contra o oponente (STAB considerado)")
    ax.yaxis.set_major_formatter(pct); ax.set_ylim(0, 0.9); ax.set_ylabel("Turnos com Toxic")
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=3, loc="upper right")
    ax.set_title("Quando o agente usa Toxic?\n"
                 "as redes aprenderam \"Toxic quando nenhum ataque é bom\"; a tabela, só no caso extremo do Shedinja",
                 fontsize=10.5)
    save(fig, "14_toxic_por_confronto.png")
    return t.loc[cats]


def fig_neutros(df):
    neu = df[(df.m_eq == 1) & (df.m_surf == 1)]
    keys = ["heuristica", "qlearning", "dqn", "ppo"]
    mix = shares(neu, "algo").loc[keys]
    fisico = neu.defesa.astype(float) > neu.defesa_esp.astype(float)
    eq_split = pd.DataFrame({
        "defesa física maior": shares(neu[fisico], "algo").earthquake,
        "defesa especial maior": shares(neu[~fisico], "algo").earthquake,
    }).loc[keys]
    stats = neu.groupby("algo").agg(v=("vitoria", "mean"), t=("turnos", "mean")).loc[keys]

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1.15, 1]})
    left = np.zeros(len(keys))
    for m in M:
        a1.barh(range(len(keys)), mix[m], left=left, color=MOVE_COLOR[m], label=MOVE_LABEL[m],
                edgecolor="white", linewidth=2)
        for i, (l, v) in enumerate(zip(left, mix[m])):
            if v >= 0.08:
                a1.text(l + v / 2, i, f"{v:.0%}", ha="center", va="center", color="white", fontsize=9)
        left += mix[m].values
    a1.set_yticks(range(len(keys)),
                  [f"{LABEL[k]}\n{stats.v[k]:.0%} vit. · {stats.t[k]:.1f} turnos" for k in keys])
    a1.invert_yaxis(); a1.xaxis.set_major_formatter(pct); a1.set_xlim(0, 1)
    a1.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.08), fontsize=9)
    a1.set_title("Golpes escolhidos quando Earthquake e Surf são neutros", fontsize=10.5)

    x = np.arange(len(keys)); w = 0.38
    for j, (col, color) in enumerate(zip(eq_split.columns, ["#8a6a3b", "#d2b48c"])):
        xs = x + (j - 0.5) * w
        a2.bar(xs, eq_split[col], w * 0.92, color=color, label=col)
        for xi, v in zip(xs, eq_split[col]):
            a2.text(xi, v + 0.015, f"{v:.0%}", ha="center", fontsize=8.5, color=TXT)
    a2.set_xticks(x, [LABEL[k] for k in keys]); a2.yaxis.set_major_formatter(pct); a2.set_ylim(0, 1.05)
    a2.set_ylabel("Turnos com Earthquake (físico)"); a2.grid(axis="y", color=GRID); a2.set_axisbelow(True)
    a2.legend(frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2)
    a2.set_title("Earthquake é físico, Surf é especial:\nquem troca de golpe conforme a defesa do oponente?",
                 fontsize=10.5)
    save(fig, "15_confrontos_neutros.png")
    return mix, eq_split, stats, neu.especie_oponente.nunique()


def fig_gap(df):
    df = df.assign(categoria=df.categoria.replace({"Shedinja": "outros", "tudo resistido": "outros"}))
    cats = ["neutro", "imune a Earthquake", "tem golpe 2× ou mais", "outros"]
    w = df.groupby(["categoria", "algo"]).vitoria.mean().unstack()
    freq = df[df.run == "ppo-shaped-300k-immune-s1"].groupby("categoria").size() / 3
    redes = (w.ppo + w.dqn) / 2
    contrib = ((redes - w.qlearning) * freq / 10).loc[cats]  # pontos percentuais no geral
    total = (df[df.algo.isin(["ppo", "dqn"])].vitoria.mean() - df[df.algo == "qlearning"].vitoria.mean()) * 100
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    ax.barh(range(len(cats)), contrib, 0.6, color=[AQUA if c == "neutro" else LGRAY for c in cats])
    for i, (c, v) in enumerate(contrib.items()):
        ax.text(v + 0.03 if v >= 0 else v - 0.03, i,
                f"{v:+.2f} pt  ({freq[c]:.0f} de 1000 batalhas)", va="center",
                ha="left" if v >= 0 else "right", fontsize=9, color=TXT)
    ax.set_yticks(range(len(cats)), cats); ax.invert_yaxis(); ax.axvline(0, color=TXT2, lw=1)
    ax.set_xlim(-0.3, 2.6); ax.set_xlabel("Pontos de vitória que as redes ganham da tabela")
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.set_title(f"De onde vem a vantagem das redes sobre a tabela ({total:.1f} pontos no total)?\n"
                 "dos confrontos neutros, não do Levitate", fontsize=10.5)
    save(fig, "16_gap_redes_vs_tabela.png")
    return contrib, freq, total


def fig_imbativeis(df):
    sw = df.pivot_table(index="especie_oponente", columns="algo", values="vitoria", aggfunc="mean")
    sw["n"] = df[df.algo == "ppo"].groupby("especie_oponente").size()
    sw["melhor"] = sw[["ppo", "dqn", "qlearning", "heuristica"]].max(axis=1)
    hard = sw[(sw.melhor < 0.5) & (sw.n >= 18)].sort_values("melhor")
    nets = df[df.algo.isin(["ppo", "dqn"])]
    losses = nets[nets.vitoria == 0]
    frac_losses = losses.especie_oponente.isin(hard.index).mean()
    frac_battles = nets.especie_oponente.isin(hard.index).mean()
    tipos = df.drop_duplicates("especie_oponente").set_index("especie_oponente").tipos

    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    y = np.arange(len(hard))
    for k in ["heuristica", "qlearning", "dqn", "ppo"]:
        ax.scatter(hard[k], y, s=60, color=COLOR[k], label=LABEL[k], zorder=3,
                   edgecolor="white", linewidth=1.5)
    ax.set_yticks(y, [f"{s.capitalize()} ({tipos[s]})" for s in hard.index])
    ax.axvline(0.5, color=TXT2, lw=1, ls="--")
    ax.xaxis.set_major_formatter(pct); ax.set_xlim(-0.02, 0.6); ax.set_xlabel("Vitórias")
    ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
    ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.13), fontsize=9)
    ax.set_title(f"{len(hard)} espécies que ninguém vence em mais de 50% das vezes:\n"
                 f"{frac_battles:.1%} das batalhas, mas {frac_losses:.0%} das derrotas do PPO e do DQN",
                 fontsize=10.5)
    save(fig, "17_especies_imbativeis.png")
    return hard, frac_losses, frac_battles


def fig_tipos(df):
    a = df.assign(tipo=df.t1)
    b = df[df.t2.notna()].assign(tipo=lambda d: d.t2)
    long = pd.concat([a, b], ignore_index=True)
    keys = ["aleatorio", "maior_dano", "heuristica", "qlearning", "dqn", "ppo"]
    w = long.pivot_table(index="tipo", columns="algo", values="vitoria", aggfunc="mean")[keys]
    w = w.sort_values("ppo")
    fig, ax = plt.subplots(figsize=(7.5, 7))
    im = ax.imshow(w.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for i in range(w.shape[0]):
        for j in range(w.shape[1]):
            v = w.values[i, j]
            ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=8.5,
                    color="white" if v > 0.6 else TXT)
    ax.set_xticks(range(len(keys)), [LABEL[k] for k in keys], rotation=20)
    ax.set_yticks(range(len(w)), w.index)
    ax.spines[:].set_visible(False); ax.tick_params(length=0)
    ax.set_title("Vitórias por tipo do oponente (dois tipos entram nas duas linhas)\n"
                 "Grama é o teto para todos; Fantasma é onde o RL mais ganha da heurística", fontsize=10.5)
    fig.colorbar(im, ax=ax, format=pct, shrink=0.6)
    save(fig, "18_vitoria_por_tipo_algoritmos.png")
    return w


def main():
    pd.set_option("display.width", 200)
    df = load()
    print("== Geral (9000 batalhas por algoritmo de RL, 3000 por baseline)")
    print(df.groupby("algo").agg(vitoria=("vitoria", "mean"), turnos=("turnos", "mean"))
          .loc[[k for k, _, _ in POLICIES]].round(3))
    print(shares(df, "algo").loc[[k for k, _, _ in POLICIES]].round(3))
    print(df.groupby(["algo", "vitoria"]).turnos.mean().unstack().round(2))
    print("\n== Shedinja"); print(pd.DataFrame(dict(zip(["vit", "toxic", "turnos"], fig_shedinja(df)))).round(2))
    print("\n== Toxic por melhor ataque"); print(fig_toxic_por_categoria(df).round(3))
    mix, split, stats, n = fig_neutros(df)
    print(f"\n== Neutros ({n} espécies)"); print(mix.round(3)); print(split.round(3)); print(stats.round(2))
    contrib, freq, total = fig_gap(df)
    print(f"\n== Gap redes - tabela: {total:.2f} pt"); print(pd.DataFrame({"contrib": contrib, "freq": freq}).round(2))
    hard, fl, fb = fig_imbativeis(df)
    print(f"\n== Imbatíveis: {fb:.3f} das batalhas, {fl:.3f} das derrotas")
    print(hard[["heuristica", "qlearning", "dqn", "ppo", "n"]].round(2))
    print("\n== Por tipo"); print(fig_tipos(df).round(2))
    tox = shares(df[df.algo.isin(RL)], ["especie_oponente", "algo"]).toxic.unstack()
    tox["n"] = df[df.algo == "ppo"].groupby("especie_oponente").size()
    tox = tox.join(df.drop_duplicates("especie_oponente").set_index("especie_oponente")[["tipos", "m_eq", "m_surf", "m_ice"]])
    for algo in RL:
        print(f"\n== Mais Toxic ({algo})"); print(tox[tox.n >= 18].sort_values(algo, ascending=False).head(8).round(2))


if __name__ == "__main__":
    main()
