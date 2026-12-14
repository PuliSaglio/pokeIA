"""Análise de lacunas do 3v3: tabelas e figuras 12–16 de report/3v3/lacunas-3v3.md.

Usa só as avaliações já feitas (results/eval/3v3/<run>/<oponente>.csv e
<oponente>-decisoes.csv): configurações A, B, C e D (3 seeds cada) e os três baselines,
todos contra os mesmos 1000 times de oponente (seed 42).
Rodar da raiz: .venv/bin/python scripts/make_figs_lacunas_3v3.py
"""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from poke_env.data import GenData  # noqa: E402

from env.groups import LEVITATE_SPECIES  # noqa: E402

EVAL = Path("results/eval/3v3")
OUT = Path("report/3v3/figuras")
BLUE, ORANGE, AQUA, YELLOW, MAGENTA, PURPLE = (
    "#257de0", "#f47230", "#00a888", "#f2a600", "#ee7fac", "#7b4fd6")
TXT, TXT2, GRID, GRAY = "#191919", "#666666", "#e6e6e6", "#9c9c9c"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": GRID, "axes.labelcolor": TXT2,
                     "xtick.color": TXT2, "ytick.color": TXT2, "axes.titlecolor": TXT,
                     "axes.spines.top": False, "axes.spines.right": False})
PCT = plt.FuncFormatter(lambda v, _: f"{v:.0%}")

CONFIGS = {"A": "3v3-ppo-shaped-id-300k", "B": "3v3-ppo-sparse-id-300k",
           "C": "3v3-ppo-shaped-noid-300k", "D": "3v3-ppo-shaped-noid-vsheur-300k"}
BASELINES = {"rand": "baseline-random", "maxbp": "baseline-maxbp", "heur": "baseline-heuristic"}
LABEL = {"A": "A · shaped + id.", "B": "B · sparse + id.", "C": "C · só tipos",
         "D": "D · treino vs heur.", "heur": "Heurística", "maxbp": "Maior dano",
         "rand": "Aleatório", "PPO": "PPO (A+B+C)"}
COLOR = {"A": BLUE, "B": ORANGE, "C": AQUA, "D": PURPLE, "heur": MAGENTA,
         "maxbp": YELLOW, "rand": GRAY, "PPO": BLUE}
ORDER = ["A", "B", "C", "D", "heur"]

GEN = GenData.from_gen(3)
DEX, CHART = GEN.pokedex, GEN.type_chart
MOVE_TYPE = {"earthquake": "Ground", "surf": "Water", "icebeam": "Ice", "toxic": "Poison",
             "flamethrower": "Fire", "dragonclaw": "Dragon", "aerialace": "Flying",
             "gigadrain": "Grass", "sludgebomb": "Poison"}
ATTACKS = {"swampert": ["earthquake", "surf", "icebeam"],
           "charizard": ["flamethrower", "dragonclaw", "earthquake", "aerialace"],
           "venusaur": ["gigadrain", "sludgebomb"]}
FLASH_FIRE = frozenset(s for s in DEX if "Flash Fire" in DEX[s].get("abilities", {}).values())
# Lendários e pseudo-lendários/atacantes de stats altos que dominam as derrotas.
STRONG = frozenset({
    "latias", "latios", "kyogre", "groudon", "rayquaza", "mewtwo", "lugia", "hooh", "slaking",
    "regirock", "regice", "registeel", "metagross", "salamence", "tyranitar", "dragonite",
    "celebi", "mew", "jirachi", "deoxys", "entei", "raikou", "suicune", "zapdos", "moltres",
    "articuno", "snorlax", "gyarados"})


def types(species):
    return DEX[species]["types"]


@lru_cache(None)
def mult(move, species):
    """Multiplicador de tipo com Levitate, Flash Fire, Wonder Guard e imunidade a Toxic."""
    if move == "toxic":
        return 0.0 if {"Poison", "Steel"} & set(types(species)) else 1.0
    kind = MOVE_TYPE.get(move)
    if kind is None:
        return np.nan
    value = float(np.prod([CHART[t.upper()][kind.upper()] for t in types(species)]))
    if kind == "Ground" and (species in LEVITATE_SPECIES or species.startswith("unown")):
        value = 0.0
    if kind == "Fire" and species in FLASH_FIRE:
        value = 0.0
    if species == "shedinja" and value < 2:
        value = 0.0
    return value


def load():
    runs = {cfg: [f"{prefix}-s{i}" for i in (1, 2, 3)] for cfg, prefix in CONFIGS.items()}
    runs |= {key: [run] for key, run in BASELINES.items()}
    battles, decisions = [], []
    for pol, names in runs.items():
        for run in names:
            for opp in ("random", "maxbp", "heuristic"):
                tag = dict(pol=pol, run=run, op=opp)
                battles.append(pd.read_csv(EVAL / run / f"{opp}.csv").assign(**tag))
                decisions.append(pd.read_csv(EVAL / run / f"{opp}-decisoes.csv").assign(**tag))
    b = pd.concat(battles, ignore_index=True)
    d = pd.concat(decisions, ignore_index=True)
    d = d[d.especie_oponente.notna() & (d.especie_oponente != "")].copy()
    d["troca"] = d.acao.str.startswith("troca")
    d["mult"] = [mult(a, s) if a in MOVE_TYPE else np.nan for a, s in zip(d.acao, d.especie_oponente)]
    d["P"] = d.pol.replace({"A": "PPO", "B": "PPO", "C": "PPO"})
    return b, d


def damage_rows(d):
    """Dano observado: queda de HP do mesmo oponente entre turnos consecutivos.

    Exclui as decisões em que o oponente desmaiou ou trocou (a espécie muda), então
    subestima golpes que derrubam; serve para comparar golpes, não como valor absoluto.
    """
    d = d.sort_values(["run", "op", "episodio", "turno"])
    g = d.groupby(["run", "op", "episodio"])
    nxt = pd.DataFrame({"sp": g.especie_oponente.shift(-1), "hp": g.hp_oponente.shift(-1),
                        "t": g.turno.shift(-1)})
    keep = (d.force_switch == 0) & d.acao.isin(MOVE_TYPE) & (nxt.t == d.turno + 1) \
        & (nxt.sp == d.especie_oponente)
    x = d[keep].copy()
    x["dano"] = x.hp_oponente - nxt.hp[keep]
    return x


def team_table(b):
    """Uma linha por time de oponente: vitória média de cada política contra o heurístico."""
    h = b[b.op == "heuristic"]
    w = h.pivot_table(index="episodio", columns="pol", values="vitoria", aggfunc="mean")
    w["PPO"] = h[h.pol.isin(["A", "B", "C"])].groupby("episodio").vitoria.mean()
    w["todas"] = h[h.pol.isin(ORDER)].groupby("episodio").vitoria.mean()
    w["time"] = h[h.pol == "heur"].set_index("episodio").especies_oponente
    return w


def category(team):
    mons = team.split(";")
    if any(s in FLASH_FIRE for s in mons):
        return "Fogo com Flash Fire"
    if any("Fire" in types(s) for s in mons):
        return "Fogo sem Flash Fire"
    if any(s in LEVITATE_SPECIES for s in mons):
        return "Levitate"
    if any("Grass" in types(s) for s in mons):
        return "Grama"
    return "resto"


CATS = ["Fogo com Flash Fire", "Fogo sem Flash Fire", "Levitate", "Grama", "resto"]


def style(ax, ylabel, percent=True):
    ax.set_ylabel(ylabel)
    if percent:
        ax.yaxis.set_major_formatter(PCT)
    ax.grid(axis="y", color=GRID)
    ax.set_axisbelow(True)


def save(fig, name, title, note=None):
    fig.suptitle(title, fontsize=13, fontweight="bold")
    if note:
        fig.text(0.5, 0.01, note, ha="center", color=TXT2, fontsize=9)
    fig.tight_layout(rect=(0, 0.05 if note else 0, 1, 0.93))
    fig.savefig(OUT / name, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print(f"  -> {OUT / name}")


def section(title):
    print(f"\n=== {title} ===")


# ---------------------------------------------------------------- 1. placar pareado
def fig_gap(w):
    section("1. Onde o PPO ganha e perde da heurística (vs heurístico, mesmos 1000 times)")
    w = w.assign(cat=w.time.map(category))
    rows = []
    for key in ("PPO", "D"):
        for cat in CATS:
            sub = w[w.cat == cat]
            rows.append(dict(politica=key, grupo=cat, batalhas=len(sub), rl=sub[key].mean(),
                             heur=sub.heur.mean(), contrib=100 * (sub[key] - sub.heur).sum() / len(w)))
        print(f"{LABEL[key]}: total {100 * (w[key] - w.heur).mean():+.2f} pt")
    t = pd.DataFrame(rows)
    print(t.round(3).to_string(index=False))

    fig, ax = plt.subplots(figsize=(10, 4.6))
    x = np.arange(len(CATS))
    for i, key in enumerate(("PPO", "D")):
        vals = t[t.politica == key].contrib.to_numpy()
        bars = ax.bar(x + (i - 0.5) * 0.38, vals, 0.36, color=COLOR[key], label=LABEL[key])
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v + (0.08 if v >= 0 else -0.08),
                    f"{v:+.1f}", ha="center", va="bottom" if v >= 0 else "top", fontsize=9, color=TXT)
    ax.axhline(0, color=TXT2, lw=0.8)
    n = t[t.politica == "PPO"].batalhas.to_numpy()
    ax.set_xticks(x, [f"{c}\n({k} times)" for c, k in zip(CATS, n)], fontsize=9)
    style(ax, "contribuição para a diferença (pontos)", percent=False)
    ax.legend(frameon=False, fontsize=9)
    totals = {k: 100 * (w[k] - w.heur).mean() for k in ("PPO", "D")}
    save(fig, "12_gap_ppo_vs_heuristica.png",
         f"O empate com a heurística é uma soma que se cancela "
         f"(PPO {totals['PPO']:+.1f} pt, D {totals['D']:+.1f} pt)",
         "Contra o oponente heurístico. Cada time entra no primeiro grupo da lista em que se encaixa.")
    return t


# ---------------------------------------------------------------- 2. Flash Fire
def fig_flash_fire(b, d, dmg):
    section("2. Flash Fire: Flamethrower sem efeito")
    print("Espécies com Flash Fire no pool:", sorted(FLASH_FIRE & set(d.especie_oponente)))
    c = dmg[(dmg.ativo == "charizard") & dmg.tipos_oponente.str.contains("fire")].copy()
    c["ff"] = c.especie_oponente.isin(FLASH_FIRE)
    print("Dano observado do Charizard contra Fogo (fração do HP):")
    print(c.groupby(["ff", "acao"]).dano.agg(["median", "mean", "size"]).round(2))

    f = d[(d.op == "heuristic") & (d.force_switch == 0) & (d.ativo == "charizard")
          & d.especie_oponente.isin(FLASH_FIRE)]
    share = f.groupby("pol").acao.value_counts(normalize=True).unstack().fillna(0)
    print("Ações do Charizard diante de um Flash Fire (vs heurístico):")
    print(share.round(2).to_string())
    f = f.sort_values(["run", "episodio", "turno"])
    f = f.assign(k=f.groupby(["run", "episodio", "especie_oponente"]).cumcount() + 1)
    rep = f[f.pol.isin(["A", "B", "C", "D"])].groupby(["pol", "k"]).acao.apply(
        lambda s: (s == "flamethrower").mean()).unstack().iloc[:, :5]
    print("Uso de Flamethrower na k-ésima decisão contra o mesmo Flash Fire:")
    print(rep.round(2).to_string())

    h = b[b.op == "heuristic"].copy()
    h["ff"] = h.especies_oponente.map(lambda t: any(s in FLASH_FIRE for s in t.split(";")))
    win = h.groupby(["pol", "ff"]).vitoria.mean().unstack()
    print("Vitória vs heurístico, times com e sem Flash Fire:")
    print(win.round(3).to_string(), "\n times com Flash Fire:", int(h[h.pol == "heur"].ff.sum()))

    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.6))
    x = np.arange(len(ORDER))
    ft = [share.loc[p].get("flamethrower", 0) for p in ORDER]
    left.bar(x, ft, 0.6, color=[COLOR[p] for p in ORDER])
    for i, v in enumerate(ft):
        left.text(i, v + 0.02, f"{v:.0%}", ha="center", fontsize=9)
    left.set_xticks(x, [LABEL[p] for p in ORDER], fontsize=8.5, rotation=15)
    left.set_ylim(0, 1.1)
    style(left, "decisões do Charizard com Flamethrower")
    left.set_title("Charizard diante de um Flash Fire: Flamethrower\n(dano observado: 0)",
                   fontsize=11)
    for i, flag in enumerate((False, True)):
        vals = [win.loc[p, flag] for p in ORDER]
        right.bar(x + (i - 0.5) * 0.38, vals, 0.36, color=[COLOR[p] for p in ORDER],
                  alpha=0.35 if not flag else 1.0,
                  label="times sem Flash Fire" if not flag else "times com Flash Fire")
    right.set_xticks(x, [LABEL[p] for p in ORDER], fontsize=8.5, rotation=15)
    right.set_ylim(0, 1)
    style(right, "vitória contra o heurístico")
    right.legend(frameon=False, fontsize=9, loc="lower left")
    right.set_title("Times com Flash Fire derrubam o PPO, não a heurística", fontsize=11)
    save(fig, "13_flash_fire.png", "Flash Fire: a imunidade que a memória do 3v3 não vê",
         "Flash Fire possível: Ninetales, Rapidash, Arcanine, Houndoom, Flareon. "
         "57 de 1000 times. Contra o oponente heurístico.")


# ---------------------------------------------------------------- 3. dano real
def damage_group(species):
    ts = types(species)
    if species in FLASH_FIRE:
        return "Fogo (Flash Fire)"
    for t, name in (("Dragon", "Dragão"), ("Grass", "Grama"), ("Rock", "Pedra"),
                    ("Electric", "Elétrico"), ("Water", "Água")):
        if t in ts:
            return name
    return "outros"


def fig_dano_real(d, dmg):
    section("3. Escolha de golpe medida pelo dano observado")
    x = dmg.assign(g=dmg.especie_oponente.map(damage_group))
    emp = x.groupby(["ativo", "g", "acao"]).dano.agg(["mean", "size"])
    print(emp[emp["size"] >= 30].round(3).to_string())
    dec = d[(d.op == "heuristic") & (d.force_switch == 0) & d.acao.isin(MOVE_TYPE)]
    dec = dec.assign(g=dec.especie_oponente.map(damage_group))
    choice = dec[dec.P.isin(["PPO", "D", "heur"])].groupby(["ativo", "g", "P"]).acao.value_counts(
        normalize=True)
    cases = [("charizard", "Água"), ("charizard", "Pedra"), ("charizard", "Elétrico"),
             ("charizard", "Dragão"), ("venusaur", "Grama"), ("venusaur", "Dragão")]
    print("Escolha (vs heurístico) nos casos da figura:")
    for a, g in cases:
        print(a, g, {p: choice.loc[(a, g, p)].round(2).to_dict() for p in ("PPO", "D", "heur")})

    fig, axes = plt.subplots(1, len(cases), figsize=(15, 4.4), sharey=True)
    move_color = {"flamethrower": "#e8553b", "dragonclaw": "#5b5fc7", "earthquake": "#8a6a3b",
                  "aerialace": "#7fc4e8", "gigadrain": "#4caf50", "sludgebomb": "#9b59b6"}
    for ax, (a, g) in zip(axes, cases):
        moves = ATTACKS[a]
        means = [emp["mean"].get((a, g, m), np.nan) for m in moves]
        ax.bar(range(len(moves)), means, 0.65, color=[move_color[m] for m in moves])
        for i, m in enumerate(moves):
            ppo = choice.get((a, g, "PPO", m), 0)
            heur = choice.get((a, g, "heur", m), 0)
            if not np.isnan(means[i]):
                ax.text(i, means[i] + 0.01, f"PPO {ppo:.0%}\nHeur {heur:.0%}", ha="center",
                        fontsize=7.5, color=TXT)
        ax.set_xticks(range(len(moves)), [m.replace("thrower", "thr.").replace("claw", " Claw")
                                          for m in moves], rotation=35, fontsize=8)
        ax.set_title(f"{a.capitalize()} × {g}", fontsize=10)
        ax.grid(axis="y", color=GRID)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("HP do oponente tirado por turno")
    axes[0].yaxis.set_major_formatter(PCT)
    axes[0].set_ylim(0, 0.62)
    save(fig, "14_dano_observado.png",
         "Dano observado por golpe (barras) e quanto cada política escolhe o golpe (texto)",
         "Dano = queda de HP do mesmo oponente entre turnos consecutivos, em todas as avaliações. "
         "Escolha: decisões contra o oponente heurístico.")


# ---------------------------------------------------------------- 4. leitura da defesa
def fig_defesa(d, dmg):
    section("4. Confrontos neutros do Swampert: Earthquake ou Surf pela defesa do oponente")

    def neutral(df):
        sp = df.especie_oponente
        ok = [mult("earthquake", s) == 1 and mult("surf", s) == 1 for s in sp]
        df = df[ok].copy()
        df["defesa_maior"] = [DEX[s]["baseStats"]["def"] > DEX[s]["baseStats"]["spd"]
                              for s in df.especie_oponente]
        return df

    n = neutral(d[(d.op == "heuristic") & (d.force_switch == 0) & (d.ativo == "swampert")
                  & d.acao.isin(["earthquake", "surf", "icebeam", "toxic"])])
    eq = n.groupby(["pol", "defesa_maior"]).acao.apply(lambda s: (s == "earthquake").mean()).unstack()
    eq["diferenca"] = eq[False] - eq[True]
    print(eq.round(2).to_string())
    e = neutral(dmg[(dmg.ativo == "swampert") & dmg.acao.isin(["earthquake", "surf"])])
    emp = e.groupby(["defesa_maior", "acao"]).dano.agg(["mean", "size"])
    print("Dano observado:")
    print(emp.round(3).to_string())

    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={"width_ratios": [1, 2]})
    for i, flag in enumerate((False, True)):
        vals = [emp["mean"][(flag, m)] for m in ("earthquake", "surf")]
        left.bar(np.arange(2) + (i - 0.5) * 0.38, vals, 0.36,
                 color=["#8a6a3b", BLUE], alpha=1.0 if flag else 0.45,
                 label="Defesa > Def. Esp." if flag else "Def. Esp. ≥ Defesa")
    left.set_xticks([0, 1], ["Earthquake", "Surf"])
    style(left, "HP do oponente tirado por turno")
    left.legend(frameon=False, fontsize=8.5)
    left.set_title("Dano observado", fontsize=11)
    x = np.arange(len(ORDER))
    for i, flag in enumerate((False, True)):
        right.bar(x + (i - 0.5) * 0.38, [eq.loc[p, flag] for p in ORDER], 0.36,
                  color=[COLOR[p] for p in ORDER], alpha=1.0 if flag else 0.45)
    for i, p in enumerate(ORDER):
        right.text(i, max(eq.loc[p, False], eq.loc[p, True]) + 0.03,
                   f"{100 * eq.loc[p, 'diferenca']:+.0f} pt", ha="center", fontsize=9)
    right.set_xticks(x, [LABEL[p] for p in ORDER], fontsize=9)
    right.set_ylim(0, 1.1)
    style(right, "decisões do Swampert com Earthquake")
    right.set_title("Claro: Def. Esp. maior · escuro: Defesa maior (deveria cair)", fontsize=11)
    save(fig, "15_leitura_defesa.png",
         "Só a heurística troca Earthquake por Surf contra defesa física alta",
         "Oponentes em que Earthquake e Surf são neutros. Decisões contra o oponente heurístico.")


# ---------------------------------------------------------------- 5. teto estrutural
def fig_teto(w):
    section("5. Teto estrutural")
    hard = w.todas < 0.25
    for key in ("PPO", "D", "heur"):
        share = ((1 - w[key])[hard]).sum() / (1 - w[key]).sum()
        print(f"{LABEL[key]}: times difíceis = {hard.mean():.1%} das batalhas, {share:.1%} das derrotas")
    count = Counter(s for t in w.time[hard] for s in t.split(";"))
    total = Counter(s for t in w.time for s in t.split(";"))
    print("Espécies mais frequentes nos times difíceis (vezes / vezes no total):",
          [(s, n, total[s]) for s, n in count.most_common(10)])
    w = w.assign(fortes=w.time.map(lambda t: min(sum(s in STRONG for s in t.split(";")), 2)))
    t = w.groupby("fortes")[["PPO", "D", "heur", "rand"]].mean()
    t["times"] = w.groupby("fortes").size()
    print(t.round(3).to_string())

    fig, ax = plt.subplots(figsize=(9, 4.4))
    keys = ["rand", "PPO", "D", "heur"]
    x = np.arange(len(t))
    for i, key in enumerate(keys):
        ax.bar(x + (i - 1.5) * 0.2, t[key], 0.19, color=COLOR[key], label=LABEL[key])
    ax.set_xticks(x, [f"{k}{'+' if k == 2 else ''} forte{'s' if k != 1 else ''}\n({n} times)"
                      for k, n in zip(t.index, t.times)])
    ax.set_ylim(0, 1)
    style(ax, "vitória contra o heurístico")
    ax.legend(frameon=False, fontsize=9, ncol=4, loc="upper right")
    save(fig, "16_teto_estrutural.png",
         "Cada lendário ou atacante forte no time adversário custa ~20 pontos a todos",
         "\"Forte\": lendários e atacantes de stats altos (lista no script). Contra o oponente heurístico.")


# ---------------------------------------------------------------- tabelas sem figura
def extras(d, w):
    section("6. Golpes sem efeito (vs heurístico, decisões de ataque)")
    a = d[(d.op == "heuristic") & (d.force_switch == 0) & d.acao.isin(MOVE_TYPE)]
    print(a.groupby("pol").mult.apply(lambda s: (s == 0).mean()).round(3).to_string())
    top = a[a.mult == 0].assign(c=lambda x: x.ativo + " " + x.acao + " → " + x.especie_oponente)
    for pol, sub in top.groupby("pol"):
        print(f"  {pol}: {sub.c.value_counts().head(3).to_dict()}")

    section("7. Shedinja (13 de 1000 times)")
    s = d[(d.op == "heuristic") & (d.especie_oponente == "shedinja") & (d.force_switch == 0)]
    r = s.groupby("pol").apply(lambda x: pd.Series({
        "decisoes_por_batalha": len(x) / x[["run", "episodio"]].drop_duplicates().shape[0],
        "sem_efeito": (x.mult == 0).mean(), "toxic": (x.acao == "toxic").mean(),
        "troca": x.troca.mean()}), include_groups=False)
    print(r.round(2).to_string())

    section("8. Swampert quando só há golpes resistidos (Gyarados, Pelipper, Mantine, Ludicolo)")
    sw = d[(d.op == "heuristic") & (d.force_switch == 0) & (d.ativo == "swampert")
           & d.especie_oponente.isin(["gyarados", "pelipper", "mantine", "ludicolo"])]
    print(sw.groupby("pol").acao.value_counts(normalize=True).unstack().fillna(0).round(2).to_string())

    section("9. Troca em desvantagem por faixa de HP do ativo; Synthesis e Sleep Powder")
    h = d[(d.op == "heuristic") & (d.force_switch == 0)].copy()
    h["hp"] = pd.cut(h.hp_ativo, [0, .25, .5, .75, 1.01], labels=["<25%", "25-50%", "50-75%", ">75%"])
    print(h[h.matchup_ativo < -2].groupby(["pol", "hp"], observed=True).troca.mean().unstack().round(2)
          .to_string())
    v = h[h.ativo == "venusaur"]
    print(v.groupby("pol").acao.apply(lambda s: pd.Series({
        "synthesis": (s == "synthesis").mean(), "sleeppowder": (s == "sleeppowder").mean()}))
          .unstack().round(3).to_string())


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    b, d = load()
    dmg = damage_rows(d)
    w = team_table(b)
    print("Mesmos times em todas as políticas:",
          bool((b[b.op == "heuristic"].groupby("episodio").especies_oponente.nunique() == 1).all()))
    fig_gap(w)
    fig_flash_fire(b, d, dmg)
    fig_dano_real(d, dmg)
    fig_defesa(d, dmg)
    fig_teto(w)
    extras(d, w)


if __name__ == "__main__":
    main()
