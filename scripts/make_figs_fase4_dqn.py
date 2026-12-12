"""Figuras do Marco 8 (fase 4, DQN): DQN × PPO na avaliação, memória sem sinal e curvas de treino."""
import glob
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlecolor": TXT,
                     "axes.spines.top": False, "axes.spines.right": False})
OUT = "report/figuras/"
pct = plt.FuncFormatter(lambda v, _: f"{v:.0%}")
s = pd.read_csv("results/eval/summary.csv")


def runs(prefix):
    return s[s.run.str.fullmatch(prefix + r"-s\d")]


# 9. DQN × PPO (shaped, 300k, sinal de imunidade) + memória sem o sinal
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), gridspec_kw={"width_ratios": [1.25, 1]})
ax = axes[0]
cats = [("random", "geral", "vs aleatório"), ("maxbp", "geral", "vs maior dano"),
        ("heuristic", "geral", "vs heurística"), ("heuristic", "levitate", "Levitate\nvs heurística")]
x = np.arange(len(cats))
for i, (prefix, lab, color) in enumerate([("ppo-shaped-300k-immune", "PPO", BLUE),
                                           ("dqn-shaped-300k-immune", "DQN", ORANGE)]):
    d = runs(prefix); d = d[d.amostra != "chimecho"]
    vals = [d[(d.oponente == o) & (d.grupo == g)].taxa_vitoria for o, g, _ in cats]
    m = [v.mean() for v in vals]
    err = np.array([[mi - v.min() for mi, v in zip(m, vals)], [v.max() - mi for mi, v in zip(m, vals)]])
    ax.bar(x + (i - 0.5) * 0.36, m, 0.34, color=color, label=lab, yerr=err, ecolor=TXT2, capsize=3)
    for xi, v in zip(x, m):
        ax.text(xi + (i - 0.5) * 0.36, v + 0.025, f"{v:.0%}", ha="center", fontsize=9, color=TXT)
ax.axhline(0.36, color=TXT2, ls="--", lw=1)
ax.text(3.4, 0.30, "a heurística vs Levitate: 36%", ha="right", fontsize=8.5, color=TXT2,
        bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
ax.set_xticks(x, [c[2] for c in cats], fontsize=9.5); ax.set_ylim(0, 1.08); ax.yaxis.set_major_formatter(pct)
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.legend(frameon=False, loc="lower left")
ax.set_title("Vitória na avaliação (shaped, 300k, sinal de imunidade)\nmédia de 3 seeds; barra = mín–máx", fontsize=11)

ax = axes[1]
groups = [("ppo-shaped-300k", "PPO\nsem sinal"), ("dqn-shaped-300k", "DQN\nsem sinal"),
          ("ppo-shaped-300k-immune", "PPO\ncom sinal"), ("dqn-shaped-300k-immune", "DQN\ncom sinal")]
for i, (prefix, _) in enumerate(groups):
    d = runs(prefix)
    v = d[(d.amostra == "chimecho") & (d.oponente == "random") & (d.grupo == "geral")].taxa_eq_apos_imunidade
    color = BLUE if prefix.startswith("ppo") else ORANGE
    ax.bar(i, v.mean(), 0.6, color=color, alpha=0.35)
    ax.scatter(np.full(len(v), i) + np.linspace(-0.12, 0.12, len(v)), v, color=color, s=28, zorder=3)
    ax.text(i, v.mean() + 0.04, f"{v.mean():.0%}", ha="center", fontsize=9.5, color=TXT)
ax.set_xticks(range(len(groups)), [g[1] for g in groups], fontsize=9.5)
ax.set_ylim(0, 0.65); ax.yaxis.set_major_formatter(pct); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.set_title("Repetiu Earthquake depois da imunidade\n(vs Chimecho aleatório; pontos = seeds; menor é melhor)", fontsize=11)
fig.tight_layout(); fig.savefig(OUT + "09_dqn_vs_ppo.png", dpi=160); plt.close(fig)

# 10. Curvas de treino: PPO × DQN (o DQN ainda explora com ε até 65% do orçamento)
fig, ax = plt.subplots(figsize=(8.5, 4.3))
for pattern, lab, color, ls, total in [
        ("ppo-shaped-300k-immune", "PPO 300k", BLUE, "-", 300_000),
        ("dqn-shaped-300k-immune", "DQN 300k", ORANGE, "-", 300_000),
        ("dqn-shaped-1m-immune", "DQN 1M", ORANGE, ":", 1_000_000)]:
    grid = np.linspace(20_000, total, 200)
    curves = []
    for f in sorted(glob.glob(f"results/runs/{pattern}-s*/episodes.csv")):
        e = pd.read_csv(f)
        roll = e.vitoria.rolling(2000, min_periods=2000).mean()
        curves.append(np.interp(grid, e.timestep, roll.bfill()))
    c = np.array(curves)
    ax.fill_between(grid, c.min(0), c.max(0), color=color, alpha=0.15, lw=0)
    ax.plot(grid, c.mean(0), color=color, lw=2, ls=ls, label=lab)
for xv, lab in [(195_000, "ε do DQN 300k\nchega a 0,05"), (650_000, "ε do DQN 1M\nchega a 0,05")]:
    ax.axvline(xv, color=TXT2, lw=1, ls="--"); ax.text(xv + 8_000, 0.735, lab, fontsize=8.5, color=TXT2)
ax.set_ylim(0.72, 0.95); ax.yaxis.set_major_formatter(pct)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
ax.set_xlabel("Passos de treino"); ax.set_ylabel("Vitórias (média móvel de 2000 batalhas)")
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.legend(frameon=False, loc="lower right")
ax.set_title("Vitórias durante o treino (shaped, sinal de imunidade, 3 seeds)\n"
             "a curva do DQN acompanha o fim da exploração aleatória, não só o aprendizado", fontsize=11)
fig.tight_layout(); fig.savefig(OUT + "10_curvas_dqn_vs_ppo.png", dpi=160); plt.close(fig)
print("ok")
