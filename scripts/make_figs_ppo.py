"""Figuras do Marco 6: curva de aprendizado do PPO e comparação por grupo de imunidade."""
import re
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, ORANGE, AQUA, TXT, TXT2, GRID = "#257de0", "#f47230", "#00a888", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlecolor": TXT,
                     "axes.spines.top": False, "axes.spines.right": False})
OUT = "report/figuras/"
RUN = "results/runs/ppo-shaped-50k-final"

# 5. Curva de aprendizado
ep = pd.read_csv(f"{RUN}/episodes.csv")
win_col = [c for c in ep.columns if c.startswith("vit")][0]
roll = ep[win_col].rolling(500).mean()
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.plot(ep.index, roll, color=BLUE, lw=2)
for y, lab in [(0.71, "Swampert aleatório (71%)"), (0.90, "Heurística de tipos (90%)")]:
    ax.axhline(y, color=TXT2, lw=1, ls="--")
    ax.text(ep.index.max(), y + 0.008, lab, ha="right", color=TXT2, fontsize=9)
ax.set_ylim(0.6, 1.0); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.set_xlabel("Episódio (batalha) de treino"); ax.set_ylabel("Vitórias (média móvel de 500)")
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.set_title("MaskablePPO, recompensa shaped, seed 42: vitórias durante o treino\n(50 mil passos ≈ 13 mil batalhas, 2min17s; oponente aleatório)", fontsize=12)
fig.tight_layout(); fig.savefig(OUT + "05_ppo_curva_treino.png", dpi=160); plt.close(fig)

# 4. Comparação por grupo (baselines: matchups CSV; PPO: sonda)
probe = {m.group(1): float(m.group(2)) for m in
         re.finditer(r"^(normal|voador|levitate)\s+n=\s*\d+ vit=([\d.]+)", open("results/probe_ppo_shaped_50k.txt").read(), re.M)}
base = {"maxbp": {"normal": 0.83, "voador": 0.08, "levitate": 0.16},
        "heuristic": {"normal": 0.91, "voador": 0.90, "levitate": 0.40}}
grupos = [("normal", "Pode levar\nEarthquake"), ("voador", "Voador\n(imune pelo tipo)"),
          ("levitate", "Levitate\n(imune pela habilidade)")]
series = [("Maior dano", ORANGE, base["maxbp"]), ("Heurística de tipos", BLUE, base["heuristic"]),
          ("PPO (aprendido)", AQUA, probe)]
fig, ax = plt.subplots(figsize=(8, 4.4)); x = np.arange(3); w = 0.27
for k, (lab, c, d) in enumerate(series):
    vals = [d[g] for g, _ in grupos]
    bars = ax.bar(x + (k - 1) * w, vals, w - 0.03, color=c, label=lab)
    for r, v in zip(bars, vals):
        ax.text(r.get_x() + r.get_width() / 2, v + 0.02, f"{v:.0%}", ha="center", color=TXT, fontsize=10)
ax.set_xticks(x, [l for _, l in grupos]); ax.set_ylim(0, 1.15)
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.set_ylabel("Taxa de vitória do Swampert")
ax.set_title("Vitórias por imunidade do oponente a Earthquake: baselines vs. PPO", fontsize=12)
ax.legend(frameon=False, ncol=3, loc="upper right", bbox_to_anchor=(1, 1.03), fontsize=9)
fig.tight_layout(); fig.savefig(OUT + "04_ppo_vs_baselines_imunes.png", dpi=160); plt.close(fig)
print(probe)
