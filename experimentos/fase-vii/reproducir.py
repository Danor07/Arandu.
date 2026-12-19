"""Reconstruye las entradas y puntúa las respuestas registradas sin inferencia."""

import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from jsonschema import Draft7Validator
from preparar import create, dump, plan, root


def cargar(nombre):
    return json.loads((root / nombre).read_text())


adj = {}
for a, b in cargar("grafo.json"):
    adj.setdefault(a, set()).add(b)
    adj.setdefault(b, set()).add(a)
huellas = cargar("huellas.json")
datos = [json.loads(x) for x in (root / "resultados.jsonl").read_text().splitlines()]
assert len(datos) == 60 and len({(x["arm"], x["name"]) for x in datos}) == 60
with TemporaryDirectory() as d:
    repo = Path(d)
    jobs = {x["name"]: x for x in create(repo)}
    for row in datos:
        t = jobs[row["name"]]
        arm = row["arm"]
        p = plan(t, "SELF-REPAIR" if arm == "DIRECT" else arm, repo, adj)
        assert (
            hashlib.sha256((p["prompt"] or "").encode()).hexdigest() == huellas[p["id"]]
        )
        assert bool(p["prompt"]) == row["attempted"]
        if arm == "DIRECT" and p["prompt"]:
            assert [
                Draft7Validator(p["schema"]).is_valid(x) for x in t["inputs"]
            ] == row["answer"]

        def medida(x):
            return x if type(x) == int else len(x)

        centro = sorted(medida(x) for x in t["inputs"] if x is not None)[2]
        esperado = [
            False
            if x is None
            else len(x) <= centro
            if isinstance(x, str)
            else medida(x) >= centro
            for x in t["inputs"]
        ]
        assert (
            esperado == row["expected"]
            and (dump(row["answer"]) == dump(esperado)) == row["correct"]
        )
for arm in sorted({r["arm"] for r in datos}):
    print(arm, sum(r["correct"] for r in datos if r["arm"] == arm), "/ 12")
