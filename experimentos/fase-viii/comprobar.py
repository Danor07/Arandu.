"""Compara las decisiones reproducidas, omitiendo las duraciones."""

import json
import sys
from pathlib import Path


def leer(p):
    return [
        {
            k: v
            for k, v in json.loads(line).items()
            if not k.endswith("_s") and k != "seconds"
        }
        for line in p.read_text().splitlines()
    ]


for folder in map(Path, sys.argv[1:]):
    names = ["resultados.jsonl", "historico.jsonl", "reparacion.jsonl"]
    files = [folder / n for n in names if (folder / n).exists()]
    if not files:
        raise SystemExit("Carpeta sin resultados")
    for p in files:
        if leer(p) != leer(Path(__file__).parent / p.name):
            raise SystemExit("Discrepancia en " + p.name)
        print(p.name, len(leer(p)), "filas verificadas")
