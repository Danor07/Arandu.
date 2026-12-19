"""Verifica resultados de la reproducción, sin exigir igualdad de tiempos de ejecución."""

import json
import sys
from pathlib import Path

from base import ROOT, read


def comparar(out):
    for name in ["congelado", "enlaces"]:
        if read(ROOT / (name + ".json")) != read(out / (name + ".json")):
            raise ValueError(name)
    for name in ["resultados", "reparaciones"]:

        def load(d, name=name):
            items = [
                json.loads(l) for l in (d / (name + ".jsonl")).read_text().splitlines()
            ]
            return [{k: v for k, v in r.items() if not k.endswith("_s")} for r in items]

        if load(ROOT) != load(out):
            raise ValueError("Diferencia en " + name)
        print(len(load(out)), name, "verificados")


if __name__ == "__main__":
    comparar(Path(sys.argv[1]))
