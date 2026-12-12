"""Figuras do Marco 7 (fase 3, PPO): curvas sparse×shaped, memória por hipótese, superstição do H2."""
import glob
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from poke_env.data import GenData

BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
GRAY, TXT, TXT2, GRID = "#9c9c9c", "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlecolor": TXT,
                     "axes.spines.top": False, "axes.spines.right": False})
OUT = "report/figuras/"
pct = plt.FuncFormatter(lambda v, _: f"{v:.0%}")

# 6. Curvas de treino sparse × shaped (3 seeds, média e faixa min–max), por timestep
fig, ax = plt.subplots(figsize=(7.5, 4.2))
grid = np.linspace(20_000, 300_000, 140)
for reward, color in [("sparse", ORANGE), ("shaped", BLUE)]:
    curves = []
    for f in sorted(glob.glob(f"results/runs/ppo-{reward}-300k-s*/episodes.csv")):
        e = pd.read_csv(f)
        roll = e.vitoria.rolling(2000, min_periods=2000).mean()
        curves.append(np.interp(grid, e.timestep, roll.bfill()))
    c = np.array(curves)
    ax.fill_between(grid, c.min(0), c.max(0), color=color, alpha=0.18, lw=0)
    ax.plot(grid, c.mean(0), color=color, lw=2, label=f"{reward} (média de {len(c)} seeds; faixa = mín–máx)")
for y, lab in [(0.756, "Swampert aleatório (76%)"), (0.884, "Heurística (88%)")]:
    ax.axhline(y, color=TXT2, lw=1, ls="--"); ax.text(300_000, y + 0.004, lab, ha="right", color=TXT2, fontsize=9)
ax.set_ylim(0.72, 0.95); ax.yaxis.set_major_formatter(pct)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v/1000:.0f}k"))
ax.set_xlabel("Passos de treino"); ax.set_ylabel("Vitórias (média móvel de 2000 batalhas)")
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.set_title("PPO: vitórias durante o treino, recompensa sparse vs. shaped\n(oponente aleatório; referências avaliadas com 1000 batalhas)", fontsize=12)
ax.legend(frameon=False, loc="lower right", fontsize=9)
fig.tight_layout(); fig.savefig(OUT + "06_ppo_sparse_vs_shaped.png", dpi=160); plt.close(fig)

# 7. Memória: repetição de EQ após imunidade e vitória contra Chimecho (oponente aleatório)
s = pd.read_csv("results/eval/summary.csv")
cfgs = [("ppo-shaped-50k-final", "PPO 50k\n(Marco 6)"), ("ppo-shaped-300k-s", "Base\n300k"),
        ("ppo-shaped-1m-s", "H1: treino\nlongo (1M)"), ("ppo-shaped-300k-lev30-s", "H2: 30%\nLevitate"),
        ("ppo-shaped-300k-immune-s", "H3: sinal\nde imunidade")]
def agg(prefix, sample, col):
    d = s[(s.run.str.startswith(prefix)) & (s.oponente == "random") & (s.amostra == sample) & (s.grupo == "geral")]
    if prefix == "ppo-shaped-300k-s":
        d = d[d.run.str.fullmatch(r"ppo-shaped-300k-s\d")]
    v = d[col].astype(float).dropna()
    return (v.mean(), v.std() if len(v) > 1 else 0) if len(v) else (np.nan, 0)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.3), sharey=True)
x = np.arange(len(cfgs))
for ax, (sample, col, title, color) in zip(axes, [
        ("chimecho", "taxa_eq_apos_imunidade", "Repetiu Earthquake depois da imunidade\n(contra Chimecho; menor é melhor)", ORANGE),
        ("chimecho", "taxa_vitoria_chimecho", "Vitória contra Chimecho\n(maior é melhor)", BLUE)]):
    vals = [agg(p, sample, col) for p, _ in cfgs]
    m = [v[0] for v in vals]; e = [v[1] for v in vals]
    bars = ax.bar(x, np.nan_to_num(m), 0.62, color=color, yerr=e, ecolor=TXT2, capsize=3)
    for xi, v in zip(x, m):
        ax.text(xi, (0 if np.isnan(v) else v) + 0.04, "não usou EQ" if np.isnan(v) else f"{v:.0%}",
                ha="center", color=TXT, fontsize=9)
    ax.set_xticks(x, [l for _, l in cfgs], fontsize=9); ax.set_ylim(0, 1.12); ax.yaxis.set_major_formatter(pct)
    ax.grid(axis="y", color=GRID); ax.set_axisbelow(True); ax.set_title(title, fontsize=11)
fig.suptitle("Uso da memória por configuração do PPO (média de 3 seeds ± desvio; oponente aleatório)", fontsize=12)
fig.tight_layout(); fig.savefig(OUT + "07_memoria_por_hipotese.png", dpi=160); plt.close(fig)

# 8. Superstição do H2: Psíquicos SEM Levitate
dex = GenData.from_gen(3).pokedex
def is_psy(sp):
    e = dex.get(sp) or dex.get(sp.replace("-", ""))
    return bool(e) and "Psychic" in e["types"]
rows = []
for prefix, lab in cfgs[1:]:
    for f in glob.glob(f"results/eval/{prefix}*/*.csv"):
        if "chimecho" in f or (prefix == "ppo-shaped-300k-s" and "-lev30" in f or prefix == "ppo-shaped-300k-s" and "-immune" in f):
            continue
        d = pd.read_csv(f); d["cfg"] = lab; rows.append(d)
df = pd.concat(rows)
df = df[(df.grupo == "normal") & df.especie_oponente.map(is_psy)]
df["tot"] = df[["earthquake", "surf", "icebeam", "toxic"]].sum(axis=1)
g = df.groupby("cfg").agg(eqn=("earthquake", "sum"), tot=("tot", "sum"), vit=("vitoria", "mean"), n=("vitoria", "size"))
g["eqs"] = g.eqn / g.tot
g = g.loc[[l for _, l in cfgs[1:]]]
fig, ax = plt.subplots(figsize=(7.5, 4.2)); x = np.arange(len(g)); w = 0.38
for k, (col, lab, c) in enumerate([("eqs", "Turnos com Earthquake", ORANGE), ("vit", "Vitórias", BLUE)]):
    bars = ax.bar(x + (k - 0.5) * w, g[col], w - 0.04, color=c, label=lab)
    for r, v in zip(bars, g[col]):
        ax.text(r.get_x() + r.get_width() / 2, v + 0.02, f"{v:.0%}", ha="center", color=TXT, fontsize=10)
ax.set_xticks(x, g.index, fontsize=9); ax.set_ylim(0, 1.12); ax.yaxis.set_major_formatter(pct)
ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
ax.set_title(f"Contra Psíquicos SEM Levitate (Alakazam, Starmie, Metagross…)\nEarthquake acerta normalmente; {int(g.n.iloc[0])} batalhas por configuração", fontsize=12)
ax.legend(frameon=False, ncol=2, loc="upper right", bbox_to_anchor=(1, 1.02))
fig.tight_layout(); fig.savefig(OUT + "08_h2_supersticao_psiquico.png", dpi=160); plt.close(fig)
print(g.round(3).to_string())
for p, l in cfgs: print(l.replace("\n", " "), agg(p, "chimecho", "taxa_eq_apos_imunidade"), agg(p, "chimecho", "taxa_vitoria_chimecho"))
