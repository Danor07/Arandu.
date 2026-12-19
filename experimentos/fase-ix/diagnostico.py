"""Desglose posterior a la evaluación. Jamás se importa en el selector."""

import json
import re
import sys
from pathlib import Path


def resumir(out):
    tests = json.loads((out / "tests.json").read_text())
    filas = map(json.loads, (out / "resultados.jsonl").read_text().splitlines())
    total = especiales = 0
    for r in filas:
        if r["policy"] == "DOC" and r["repo"] == "h" and r["valid"] and r["chosen"]:
            fallos = tests["h1-" + r["chosen"]]["data"]["failed"]
            especiales += sum(
                bool(re.search(r"(?:nan|inf)", f.partition("[")[2], re.IGNORECASE))
                for f in fallos
            )
            total += len(fallos)
    return especiales, total


if __name__ == "__main__":
    print(
        "Fallos de DOC en humanize etiquetados con NaN o infinito",
        resumir(Path(sys.argv[1])),
    )
