"""Sorteia um time do pool de oponentes para jogar contra o bot em condições justas.

O time sai no formato de exportação do Showdown: copie a saída, abra o Teambuilder,
crie um time "[Gen 3] Custom Game", clique em "Import from text" e cole.

Uso:
    .venv/bin/python scripts/sortear_time.py            # 1 Pokémon (para o 1v1)
    .venv/bin/python scripts/sortear_time.py --tamanho 3  # 3 Pokémon, sem espécie repetida (3v3)
"""
import argparse
import json
import os
import random
import subprocess
from pathlib import Path

POOL = json.loads((Path(__file__).resolve().parents[1] / "data/opponent_pool_gen3.json").read_text())
SHOWDOWN = Path(os.environ.get("POKEIA_SHOWDOWN_DIR", Path.home() / "orca/pokemon-showdown"))
EXPORT_JS = """
const {Teams} = require('./dist/sim/teams');
let txt = '';
process.stdin.on('data', d => txt += d).on('end', () => {
  const team = Teams.unpack(txt.trim());
  for (const mon of team) mon.level = 100;
  process.stdout.write(Teams.export(team));
});
"""


def sortear(tamanho, rng):
    escolhidos, especies = [], set()
    while len(escolhidos) < tamanho:
        s = rng.choice(POOL)
        if s["species"] not in especies:
            escolhidos.append(s["packed"])
            especies.add(s["species"])
    return "]".join(escolhidos)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tamanho", type=int, choices=(1, 3), default=1)
    p.add_argument("--seed", type=int, help="para repetir o mesmo sorteio")
    a = p.parse_args()
    packed = sortear(a.tamanho, random.Random(a.seed))
    out = subprocess.run(["node", "-e", EXPORT_JS], input=packed, text=True, capture_output=True,
                         cwd=SHOWDOWN, check=True)
    print(out.stdout.replace("Ability:", "Level: 100\nAbility:"))


if __name__ == "__main__":
    main()
