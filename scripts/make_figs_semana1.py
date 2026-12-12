"""Figuras do diário (marcos 1-3): baselines, vitória por tipo, imunes a Earthquake."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BLUE, ORANGE, TXT, TXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlecolor": TXT,
                     "axes.spines.top": False, "axes.spines.right": False})
OUT = "report/figuras/"
POL = {"heuristic": "Heurística de tipos", "maxbp": "Maior dano (base power)"}
LEVITATE = {"gastly", "haunter", "gengar", "koffing", "weezing", "misdreavus", "unown", "vibrava",
            "flygon", "lunatone", "solrock", "baltoy", "claydol", "duskull", "chimecho", "latias", "latios"}

# 1. Heatmap dos baselines (média das 2 rodadas)
b = pd.read_csv("results/baselines_1v1.csv").groupby(["swampert", "oponente"]).winrate.mean().unstack()
order = ["Aleatório", "Maior dano", "Heurística"]
b = b.loc[order, order]
fig, ax = plt.subplots(figsize=(6, 4.2))
ax.imshow(b.values, cmap="Blues", vmin=0.3, vmax=1.0)
for i in range(3):
    for j in range(3):
        v = b.values[i, j]
        ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=14,
                color="white" if v > 0.75 else TXT)
ax.set_xticks(range(3), order); ax.set_yticks(range(3), order)
ax.set_xlabel("Política do oponente (set aleatório)"); ax.set_ylabel("Política do Swampert")
ax.set_title("Vitórias do Swampert no 1v1, por par de políticas\n(média de 2 rodadas × 200 partidas)", fontsize=12)
for s in ax.spines.values(): s.set_visible(False)
fig.tight_layout(); fig.savefig(OUT + "01_baselines_heatmap.png", dpi=160); plt.close(fig)

# 2. Vitória por tipo do oponente
df = pd.concat([pd.read_csv(f"results/raw/matchups_{p}.csv") for p in POL]).fillna({"opp_type2": ""})
long = pd.concat([df.assign(t=df.opp_type1), df[df.opp_type2 != ""].assign(t=df[df.opp_type2 != ""].opp_type2)])
g = long.groupby(["t", "policy"]).won.mean().unstack().sort_values("maxbp")
y = np.arange(len(g)); h = 0.38
fig, ax = plt.subplots(figsize=(7.5, 7))
ax.barh(y + h / 2, g["heuristic"], h - 0.04, color=BLUE, label=POL["heuristic"])
ax.barh(y - h / 2, g["maxbp"], h - 0.04, color=ORANGE, label=POL["maxbp"])
ax.set_yticks(y, [t.capitalize() for t in g.index]); ax.set_xlim(0, 1)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.grid(axis="x", color=GRID); ax.set_axisbelow(True)
ax.set_xlabel("Taxa de vitória do Swampert")
ax.set_title("Vitórias do Swampert por tipo do oponente\n(1500 partidas por política; oponente conta nos 2 tipos)", fontsize=12)
ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.08), ncol=2, frameon=False)
fig.tight_layout(); fig.savefig(OUT + "02_vitoria_por_tipo.png", dpi=160); plt.close(fig)

# 3. Imunes a Earthquake, separando Voador (tipo) de Levitate (habilidade)
fly = df.opp_type1.eq("FLYING") | df.opp_type2.eq("FLYING")
df["grupo"] = "Pode levar\nEarthquake"
df.loc[(df.opp_species.isin(LEVITATE) | df.opp_species.str.startswith("unown")), "grupo"] = "Levitate\n(imune pela habilidade)"
df.loc[fly, "grupo"] = "Voador\n(imune pelo tipo)"
grupos = ["Pode levar\nEarthquake", "Voador\n(imune pelo tipo)", "Levitate\n(imune pela habilidade)"]
g3 = df.groupby(["grupo", "policy"]).won.agg(["mean", "count"]).reset_index()
fig, ax = plt.subplots(figsize=(7.5, 4.3))
x = np.arange(len(grupos)); w = 0.36
for k, (p, c) in enumerate([("heuristic", BLUE), ("maxbp", ORANGE)]):
    sub = g3[g3.policy == p].set_index("grupo").loc[grupos]
    bars = ax.bar(x + (k - 0.5) * w, sub["mean"], w - 0.04, color=c, label=POL[p])
    for r, v, n in zip(bars, sub["mean"], sub["count"]):
        ax.text(r.get_x() + r.get_width() / 2, v + 0.02, f"{v:.0%}", ha="center", color=TXT, fontsize=11)
        ax.text(r.get_x() + r.get_width() / 2, 0.02, f"n={n}", ha="center", color="white", fontsize=8)
ax.set_xticks(x, grupos)
ax.set_ylim(0, 1.15); ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.set_ylabel("Taxa de vitória do Swampert")
ax.set_title("Vitórias do Swampert por imunidade do oponente a Earthquake", fontsize=12)
ax.legend(frameon=False, loc="upper right", ncol=2, bbox_to_anchor=(1, 1.03))
fig.tight_layout(); fig.savefig(OUT + "03_imunes_earthquake.png", dpi=160); plt.close(fig)
print(g3.round(2).to_string())
