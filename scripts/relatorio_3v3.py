"""Escreve as tabelas do relatório de dados da fase 2 do 3v3."""

import argparse
import json
from datetime import timedelta
from pathlib import Path

import pandas as pd

from analise_3v3 import ACTIONS, BASELINES, CONFIG_PREFIX, EVAL_DIR, OPPONENTS, SPECIES
from dados_3v3 import (
    CHECKPOINT_TARGETS, CONFIGS, EVAL_1V1, LABELS, OPP_LABELS, RUNS_DIR, best_configuration,
    head_to_head, read_checkpoints, read_summary, win_stats,
)

CASE_LABELS = {
    "swampert": "Swampert × Grama",
    "charizard": "Charizard × Água/Pedra/Elétrico",
    "venusaur": "Venusaur × Fogo/Voador/Gelo/Psíquico",
}
ACTION_LABELS = {
    "earthquake": "Earthquake", "surf": "Surf", "icebeam": "Ice Beam", "toxic": "Toxic",
    "flamethrower": "Flamethrower", "dragonclaw": "Dragon Claw", "aerialace": "Aerial Ace",
    "gigadrain": "Giga Drain", "sludgebomb": "Sludge Bomb", "sleeppowder": "Sleep Powder",
    "synthesis": "Synthesis", "outra": "Outra",
    **{f"troca:{species}": f"→ {species.title()}" for species in SPECIES},
}
RULERS = {"heuristica": "Matchup < −2", "tipo": "Fraqueza de tipo"}


def decimal(value, decimals=1):
    return f"{value:.{decimals}f}".replace(".", ",")


def integer(value):
    return f"{int(value):,}".replace(",", ".")


def mean_sd(values, scale=100, decimals=1):
    values = values.dropna()
    if values.empty:
        return "—"
    average = decimal(scale * values.mean(), decimals)
    if len(values) == 1:
        return average
    return f"{average} ± {decimal(scale * values.std(), decimals)}"


def markdown_table(headers, rows):
    yield "| " + " | ".join(headers) + " |"
    yield "| " + " | ".join("---" for _ in headers) + " |"
    for row in rows:
        yield "| " + " | ".join(map(str, row)) + " |"


def selections(frame, keys=CONFIGS):
    for key in keys:
        for opponent in OPPONENTS:
            subset = frame[frame.configuracao.eq(key) & frame.oponente.eq(opponent)]
            if not subset.empty:
                yield key, opponent, subset


def validate_official(summary, checkpoints):
    runs = {f"{prefix}-s{seed}" for prefix in CONFIG_PREFIX.values() for seed in (1, 2, 3)}
    combinations = {(run, opponent) for run in runs | set(BASELINES) for opponent in OPPONENTS}
    observed = set(zip(summary.run, summary.oponente))
    if combinations != observed or len(summary) != len(combinations):
        raise ValueError("O resumo oficial precisa conter os nove runs e três baselines × três oponentes.")
    if not summary.episodios.eq(1000).all() or not summary.seed_avaliacao.eq(42).all():
        raise ValueError("A avaliação final requer 1.000 batalhas com seed 42.")
    steps = {70_000 if step == 75_000 else step for step in CHECKPOINT_TARGETS}
    combinations = {(run, opponent, step) for run in runs for opponent in ("random", "heuristic") for step in steps}
    observed = set(zip(checkpoints.run, checkpoints.oponente, checkpoints.passos))
    if combinations != observed or len(checkpoints) != len(combinations):
        raise ValueError("Os checkpoints oficiais precisam conter nove runs × dez pontos × dois oponentes.")
    if not checkpoints.episodios.eq(500).all() or not checkpoints.seed_avaliacao.eq(42).all():
        raise ValueError("Os checkpoints requerem 500 batalhas por ponto e seed 42.")


def wins_table(summary):
    for key in CONFIGS:
        policy = summary[summary.configuracao.eq(key)]
        if policy.empty:
            continue
        rates = []
        for opponent in OPPONENTS:
            subset = policy[policy.oponente.eq(opponent)]
            if subset.empty:
                rates.append("—")
                continue
            _, _, _, _, low, high = win_stats(subset)
            rates.append(f"{mean_sd(subset.taxa_vitoria)} [{decimal(100 * low)}–{decimal(100 * high)}]")
        yield [LABELS[key], policy.run.nunique(), *rates]


def checkpoints_table(frame):
    columns = [(key, opponent) for opponent in ("random", "heuristic")
               for key in ("A", "B", "C", "Smoke") if frame.configuracao.eq(key).any()]
    headers = ["Passos"] + [f"{key} × {OPP_LABELS[opponent]}" for key, opponent in columns]

    def rows():
        for step, section in frame.groupby("passos", sort=True):
            name = "70.000 (alvo 75.000)" if step == 70_000 else integer(step)
            yield [name] + [
                mean_sd(section.loc[section.configuracao.eq(key) & section.oponente.eq(opponent), "taxa_vitoria"])
                for key, opponent in columns
            ]

    return markdown_table(headers, rows())


def switches_table(frame):
    fields = (
        "taxa_troca", "taxa_troca_desvantagem", "taxa_troca_sem_desvantagem",
        "fracao_trocas_em_desvantagem", "fracao_reserva_melhor",
    )
    for ruler in RULERS:
        for key, opponent, subset in selections(frame[frame.recorte.eq(ruler)]):
            general = frame[frame.configuracao.eq(key) & frame.oponente.eq(opponent) & frame.recorte.eq("geral")]
            yield [
                LABELS[key], OPP_LABELS[opponent], RULERS[ruler],
                mean_sd(general.taxa_troca),
                integer(subset.decisoes_desvantagem.sum()), integer(subset.decisoes_sem_desvantagem.sum()),
                *(mean_sd(subset[field]) for field in fields[1:]),
            ]


def action_distribution(subset, denominator, *, top=None):
    denominator = subset[denominator].replace(0, float("nan"))
    if denominator.isna().all():
        return "—"
    nonzero = []
    for action in ACTIONS:
        ratio = subset[f"acao_{action}"] / denominator
        if ratio.sum() > 0:
            nonzero.append((ratio.mean(), f"{ACTION_LABELS[action]} {mean_sd(ratio)}"))
    if top is not None:
        nonzero = sorted(nonzero, key=lambda item: -item[0])[:top]
    return " · ".join(label for _, label in nonzero) or "—"


def cases_table(frame):
    for case in SPECIES:
        for key, opponent, subset in selections(frame[frame.recorte.eq(case)]):
            yield [
                CASE_LABELS[case], LABELS[key], OPP_LABELS[opponent], integer(subset.decisoes.sum()),
                mean_sd(subset.taxa_troca), action_distribution(subset, "decisoes"),
            ]


def contacts_table(frame):
    for key, opponent, subset in selections(frame):
        for group in ("geral", "normal", "voador", "levitate"):
            data = subset[subset.grupo.eq(group)]
            yield [
                LABELS[key], OPP_LABELS[opponent], group, integer(data.primeiros_contatos.sum()),
                integer(data.contatos_com_imunidade_e_earthquake.sum()),
                mean_sd(data.taxa_sem_efeito_por_contato), mean_sd(data.taxa_sem_efeito_quando_exposto),
                mean_sd(data.taxa_toxic), mean_sd(data.taxa_sleep_powder),
                action_distribution(data, "primeiros_contatos", top=3),
            ]


def duration_table(frame):
    for key, opponent, subset in selections(frame[frame.recorte.eq("geral")]):
        yield [
            LABELS[key], OPP_LABELS[opponent], mean_sd(subset.turnos_medios, 1, 2),
            mean_sd(subset.restantes_agente_medio, 1, 2), mean_sd(subset.restantes_oponente_medio, 1, 2),
            integer(subset.truncadas.sum()),
        ]


def species_table(species, summary):
    if species.empty:
        return
    configs = tuple(key for key in ("A", "B", "C", "Smoke") if summary.configuracao.eq(key).any())
    data = species[species.nivel.eq("configuracao") & species.configuracao.isin(configs)]
    for opponent in OPPONENTS:
        section = data[data.oponente.eq(opponent)]
        best = best_configuration(summary, opponent)
        ranked = section[section.configuracao.eq(best)].sort_values(["taxa_vitoria", "especie"])
        for name in ranked.especie.head(12):
            values = []
            for key in configs:
                row = section[section.especie.eq(name) & section.configuracao.eq(key)]
                if row.empty:
                    values.append("—")
                    continue
                item = row.iloc[0]
                rate = decimal(item.taxa_vitoria * 100)
                if pd.notna(item.desvio_entre_seeds):
                    rate += f" ± {decimal(item.desvio_entre_seeds * 100)}"
                values.append(f"{rate} (n={integer(item.batalhas)})")
            yield [OPP_LABELS[opponent], name, *values]


def training_table(summary, runs_dir):
    for run in sorted(run for run in summary.run.unique() if run.startswith("3v3-")):
        config = json.loads((runs_dir / run / "config.json").read_text(encoding="utf-8"))
        elapsed = config["elapsed_seconds"]
        steps = config["timesteps_completed"]
        yield [run, integer(steps), integer(config["episodes_completed"]),
               str(timedelta(seconds=round(elapsed))), decimal(steps / elapsed)]


def comparison_table(summary, path_1v1):
    for fmt, opponent, baseline, ppo in head_to_head(summary, path_1v1):
        yield [fmt, OPP_LABELS[opponent], decimal(100 * baseline), mean_sd(ppo), mean_sd(ppo - baseline)]


def diagnostics(summary, switches, contacts):
    trained = summary[summary.configuracao.isin(CONFIG_PREFIX)]
    deltas = []
    for (key, opponent), subset in trained.groupby(["configuracao", "oponente"]):
        lowest = subset.loc[subset.taxa_vitoria.idxmin()]
        highest = subset.loc[subset.taxa_vitoria.idxmax()]
        deltas.append((highest.taxa_vitoria - lowest.taxa_vitoria, key, opponent, lowest, highest))
    if deltas:
        delta, key, opponent, low, high = max(deltas, key=lambda item: item[0])
        yield (
            f"- A maior amplitude de vitórias entre seeds foi de {decimal(delta * 100)} pp em {key} contra "
            f"{OPP_LABELS[opponent].lower()}, de {decimal(low.taxa_vitoria * 100)}% na seed "
            f"{int(low.seed_treino)} a {decimal(high.taxa_vitoria * 100)}% na seed {int(high.seed_treino)}."
        )
    data = switches[switches.recorte.eq("geral")]
    row = data.loc[data.taxa_troca.idxmax()]
    yield f"- A maior taxa de troca foi de {decimal(row.taxa_troca * 100)}% em `{row.run}` contra {row.oponente}."
    grass = switches[
        switches.recorte.eq("swampert") & switches.oponente.eq("heuristic") & switches.configuracao.eq("A")
    ].sort_values("run")
    if not grass.empty:
        rates = ", ".join(
            f"{decimal(item.taxa_troca * 100)}% na seed {item.run.rsplit('-s', 1)[1]} (n={item.decisoes})"
            for item in grass.itertuples()
        )
        yield f"- Swampert de A trocou diante de Grama contra o heurístico em {rates}."
    maxbp = contacts[
        contacts.configuracao.eq("baseline-maxbp") & contacts.oponente.eq("heuristic") & contacts.grupo.eq("geral")
    ]
    if not maxbp.empty:
        result = maxbp.iloc[0]
        yield (
            f"- Contra o heurístico, Max BP escolheu Earthquake em {int(result.earthquake_sem_efeito)} de "
            f"{int(result.contatos_com_imunidade_e_earthquake)} primeiros contatos com alvo imune e Earthquake no set."
        )
    yield f"- A avaliação final registrou {integer(summary.truncadas.sum())} truncamentos em {integer(summary.episodios.sum())} batalhas."


def report(eval_dir, analysis_dir, out, runs_dir, path_1v1, smoke):
    summary = read_summary(eval_dir / "summary.csv")
    checkpoints = read_checkpoints(eval_dir / "checkpoints.csv")
    if not smoke:
        validate_official(summary, checkpoints)
    switches = pd.read_csv(analysis_dir / "trocas.csv")
    contacts = pd.read_csv(analysis_dir / "primeiro_contato.csv")
    species = pd.read_csv(analysis_dir / "especies.csv")
    config_columns = [key for key in ("A", "B", "C", "Smoke") if summary.configuracao.eq(key).any()]
    sections = [
        "# Experimento 3v3 · avaliação de MaskablePPO",
        (
            "Em Gen 3 Custom Game, Swampert, Charizard e Venusaur enfrentaram times de três sets do pool. "
            "A usa recompensa shaped com identidade, B usa sparse com identidade e C usa shaped com tipos. "
            "Os três treinaram contra oponente aleatório com memória de imunidade. Na avaliação, o PPO "
            "escolheu ações sem exploração, com máscara. Os três baselines jogaram com o mesmo time do agente. "
            "As médias dão o mesmo peso a cada seed, e ± indica desvio-padrão amostral entre seeds, em pontos "
            "percentuais para taxas. Contagens somam as seeds. Um traço indica denominador ausente. "
            + ("Esta execução usa as avaliações de smoke e o checkpoint antigo contra aleatório." if smoke else
               "A avaliação final usou 1.000 batalhas por run e oponente, e a curva de checkpoints usou 500 "
               "batalhas por ponto e oponente, ambas com seed 42. A porta de teste foi 8001.")
        ),
        "## Vitória final (%)",
        "O IC95 de Wilson entre colchetes usa as batalhas agregadas em cada célula. É descritivo porque as seeds "
        "compartilham a sequência de times, e o desvio entre seeds representa a variação entre políticas treinadas. "
        "Os IC95 de cada run estão em [summary.csv](summary.csv).",
        "\n".join(markdown_table(["Configuração", "Seeds", *map(OPP_LABELS.get, OPPONENTS)], wins_table(summary))),
        "## Checkpoints sem exploração (%)",
        "O alvo de 75.000 passos corresponde ao checkpoint gravado em 70.000, eleito no empate de distância "
        "com 80.000. As linhas mostram os passos efetivamente avaliados." if not smoke else
        "A amostra de smoke contém apenas checkpoints contra aleatório.",
        "\n".join(checkpoints_table(checkpoints)),
        "## Trocas e contexto (%)",
        "O denominador geral é toda decisão não forçada, inclusive quando uma troca está indisponível. "
        "As taxas condicionais usam casos com a régua calculável. Fraqueza de tipo significa que pelo menos "
        "um tipo do oponente atinge os tipos fixos do ativo com multiplicador de 2× ou mais na tabela Gen 3. "
        "A fração de reserva melhor é **aproximada** entre trocas com o destino conhecido. Aplicamos "
        "`_estimate_matchup` aos tipos e à velocidade base, com o HP mostrado do oponente e o último HP do "
        "reserva enquanto esteve ativo, ou 100% quando sua estreia ainda estava pendente. Alterações de HP "
        "entre a última decisão e a saída não aparecem no CSV. O matchup do ativo já consta no log.",
        "\n".join(markdown_table(
            ["Configuração", "Oponente", "Régua", "Troca geral", "N com desv.", "N sem desv.", "P(troca ∣ desv.)",
             "P(troca ∣ sem desv.)", "Trocas em desv.", "Reserva melhor"],
            switches_table(switches),
        )),
        "## Casos nomeados (%)",
        "As ações usam ordens enviadas. A distribuição inclui todos os golpes e destinos observados.",
        "\n".join(markdown_table(
            ["Caso", "Configuração", "Oponente", "Decisões", "P(troca)", "Distribuição de ações"], cases_table(switches),
        )),
        "## Primeiro contato (%)",
        "O primeiro contato é a primeira decisão não forçada com cada espécie adversária ativa no episódio. "
        "Exposição a Earthquake imune exige Swampert ou Charizard ativo e oponente Voador ou com Levitate "
        "como única habilidade possível. A medida é **aproximada** pela ordem enviada e pela imunidade do alvo "
        "no momento da decisão. Toxic e Sleep Powder usam todas as decisões não forçadas daquele grupo com "
        "oponente identificado. A classificação usa `env.groups.opponent_group`. A tabela mostra até três "
        "ações mais frequentes por grupo. A distribuição completa está em [primeiro_contato.csv](primeiro_contato.csv).",
        "\n".join(markdown_table(
            ["Configuração", "Oponente", "Grupo", "Contatos", "Expostos", "EQ imune por contato",
             "EQ imune por exposição", "Toxic", "Sleep Powder", "Ações mais frequentes"],
            contacts_table(contacts),
        )),
        "## Duração e Pokémon restantes",
        "\n".join(markdown_table(
            ["Configuração", "Oponente", "Turnos", "Restantes do agente", "Restantes do oponente", "Truncadas"],
            duration_table(switches),
        )),
        "## Espécies difíceis (%)",
        "Até 12 espécies de menor vitória na configuração com maior média contra cada oponente. A espécie entra "
        "na conta se esteve no time adversário, inclusive quando não foi revelada. O corte de 30 batalhas se "
        "aplica à soma das seeds para cada configuração e oponente. As seeds repetem a amostra de times. "
        "As demais espécies elegíveis e o recorte com os três tipos de oponente juntos estão em [especies.csv](especies.csv).",
        "\n".join(markdown_table(["Oponente", "Espécie", *config_columns], species_table(species, summary))),
        "## Treinos concluídos",
        "\n".join(markdown_table(["Run", "Passos", "Episódios", "Tempo", "Passos/s"], training_table(summary, runs_dir))),
        "## Comparação com o 1v1",
        "O 1v1 usa as três seeds de `ppo-shaped-300k-immune`. O 3v3 usa a configuração C com shaped, tipos e "
        "memória de imunidade. Cada ganho subtrai a taxa da baseline aleatória com o mesmo time no formato "
        "correspondente." if not smoke else
        "A comparação de smoke usa o PPO 3v3 com identidade e as três seeds do PPO 1v1.",
        "\n".join(markdown_table(
            ["Formato", "Oponente", "Baseline random (%)", "PPO (%)", "Ganho (pp)"], comparison_table(summary, path_1v1),
        )),
        "## Verificações dos dados",
        "\n".join(diagnostics(summary, switches, contacts)),
    ]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n\n".join(sections) + "\n", encoding="utf-8")
    print(f"Relatório escrito em {out}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--eval-dir", type=Path, default=EVAL_DIR)
    parser.add_argument("--analise-dir", type=Path)
    parser.add_argument("--runs-dir", type=Path, default=RUNS_DIR)
    parser.add_argument("--eval-1v1", type=Path, default=EVAL_1V1)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--smoke", action="store_true", help="Aceita a amostra incompleta do smoke.")
    args = parser.parse_args()
    report(args.eval_dir, args.analise_dir or args.eval_dir, args.out or args.eval_dir / "relatorio-3v3.md",
           args.runs_dir, args.eval_1v1, args.smoke)


if __name__ == "__main__":
    main()
