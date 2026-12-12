"""Figuras do Marco 9 (fase 5, Q-Learning): checkpoints sem exploração e comparação final dos 3 algoritmos."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00a888", "#f2a600", "#ee7fac"
TXT, TXT2, GRID, GRAY = "#191919", "#666666", "#e6e6e6", "#9c9c9c"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlecolor": TXT,
                     "axes.spines.top": False, "axes.spines.right": False})
OUT = "report/figuras/"
pct = plt.FuncFormatter(lambda v, _: f"{v:.0%}")
ALGOS = [("ppo", "PPO", BLUE), ("dqn", "DQN", ORANGE), ("qlearning", "Q-Learning", AQUA)]

# 11. Checkpoints avaliados sem exploração
c = pd.read_csv("results/eval/checkpoints.csv")
fig, ax = plt.subplots(figsize=(8.5, 4.4))
for algo, lab, color in ALGOS:
    g = c[c.algo == algo].groupby("passos").taxa_vitoria
    m, lo, hi = g.mean(), g.min(), g.max()
    ax.fill_between(m.index, lo, hi, color=color, alpha=0.15, lw=0)
    ax.plot(m.index, m, color=color, lw=2, marker="o", ms=4, label=lab)
for y, lab in [(0.756, "Swampert aleatório (76%)"), (0.884, "Heurística (88%)")]:
    ax.axhline(y, color=TXT2, lw=1, ls="--"); ax.text(300_000, y + 0.004, lab, ha="right", color=TXT2, fontsize=9)
ax.set_xlim(0, 310_000); ax.set_ylim(0.72, 0.96); ax.yaxis.set_major_formatter(pct)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
ax.set_xlabel("Passos de treino do checkpoint"); ax.set_ylabel("Vitórias vs oponente aleatório")
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.legend(frameon=False, loc="lower right", ncol=3)
ax.set_title("Checkpoints avaliados SEM exploração (500 batalhas por seed; faixa = mín–máx de 3 seeds)\n"
             "com 10 mil passos (~2.500 batalhas) os três já estão perto da heurística", fontsize=11)
fig.tight_layout(); fig.savefig(OUT + "11_checkpoints_3_algoritmos.png", dpi=160); plt.close(fig)

# 12. Comparação final (shaped, 300k, sinal de imunidade) vs heurística
s = pd.read_csv("results/eval/summary.csv")
s = s[(s.amostra != "chimecho") & (s.grupo == "geral")]
cfgs = [("baseline-heuristic", "Heurística (sem RL)", GRAY)] + [
    (f"{a}-shaped-300k-immune", l, col) for a, l, col in ALGOS]
opps = [("random", "vs aleatório"), ("maxbp", "vs maior dano"), ("heuristic", "vs heurística")]
fig, ax = plt.subplots(figsize=(9, 4.4))
x = np.arange(len(opps)); w = 0.2
for i, (prefix, lab, color) in enumerate(cfgs):
    d = s[s.run == prefix] if prefix.startswith("baseline") else s[s.run.str.fullmatch(prefix + r"-s\d")]
    vals = [d[d.oponente == o].taxa_vitoria for o, _ in opps]
    m = np.array([v.mean() for v in vals])
    err = np.array([[mi - v.min() for mi, v in zip(m, vals)], [v.max() - mi for mi, v in zip(m, vals)]])
    xs = x + (i - 1.5) * w
    ax.bar(xs, m, w * 0.92, color=color, label=lab, yerr=err, ecolor=TXT2, capsize=2)
    for xi, v in zip(xs, m):
        ax.text(xi, v + 0.012, f"{v:.0%}", ha="center", fontsize=8.5, color=TXT)
ax.set_xticks(x, [o[1] for o in opps]); ax.set_ylim(0.6, 1.0); ax.yaxis.set_major_formatter(pct)
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper center", ncol=4, bbox_to_anchor=(0.5, -0.1), fontsize=9.5)
ax.set_title("Vitórias do Swampert: os 3 algoritmos vs a heurística de tipos\n"
             "(shaped, 300k, sinal de imunidade; 1000 batalhas por oponente; RL = média de 3 seeds, barra = mín–máx; eixo começa em 60%)", fontsize=10.5)
fig.tight_layout(); fig.savefig(OUT + "12_comparacao_final.png", dpi=160); plt.close(fig)
print("ok")
