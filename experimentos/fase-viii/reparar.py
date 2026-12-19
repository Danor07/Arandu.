"""Extensión exploratoria posterior. Recupera únicamente imports estándar del origen."""

import ast
import json
import sys
from pathlib import Path

from comun import MOD, guardar, leer, verificar
from evaluar import tabla, validar
from historico import funciones


def restaurar(src, faltan):
    candidatos = {}
    for st in ast.parse(src).body:
        if not isinstance(st, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(st, ast.ImportFrom) and (st.level or st.module == "__future__"):
            continue
        for alias in st.names:
            origen = st.module if isinstance(st, ast.ImportFrom) else alias.name
            destino = alias.asname or alias.name.split(".")[0]
            if (
                destino not in faltan
                or origen.split(".")[0] not in sys.stdlib_module_names
            ):
                continue
            nuevo = (
                ast.ImportFrom(origen, [alias], 0)
                if isinstance(st, ast.ImportFrom)
                else ast.Import([alias])
            )
            candidatos.setdefault(destino, set()).add(ast.unparse(nuevo))
    if not faltan or any(len(candidatos.get(k, [])) != 1 for k in faltan):
        return []
    return [next(iter(candidatos[k])) for k in sorted(faltan)]


def reparar(old, new, hist, out):
    verificar(old, 0)
    verificar(new, 1)
    out.mkdir()
    fs = funciones(old)
    planes = []
    cambios = {}
    # Solo consumir las decisiones públicas, sin puntuaciones ni suites.
    for p in leer(hist / "decisiones.json"):
        if not p["acquired"] or p["CHECKED"]:
            continue
        n = p["name"]
        imports = (
            restaurar((old / MOD).read_text(), p["missing"]) if p["signature"] else []
        )
        test = None
        if imports:
            body = "\n".join(imports + [ast.unparse(s) for s in fs[n].body[1:]])
            test = validar(new, n, body)
            if test["ok"]:
                cambios[n] = body
        planes.append(
            dict(
                name=n,
                imports=imports,
                accepted=n in cambios,
                seconds=test["seconds"] if test else 0,
            )
        )
    guardar(out / "decisiones.json", planes)
    controles = {
        x["name"]: x
        for x in map(json.loads, (hist / "historico.jsonl").read_text().splitlines())
    }
    clases = {
        f.name.lower(): f.name
        for f in ast.parse((new / "tests/test_recipes.py").read_text()).body
        if isinstance(f, ast.ClassDef)
    }
    for p in planes:
        n = p["name"]
        p.update(exclusion=controles[n]["reason"], ok=None)
        if not p["exclusion"] and p["accepted"]:
            test = validar(
                new, n, cambios[n], False, clases[n.replace("_", "") + "tests"]
            )
            p["ok"] = test["ok"]
            guardar(out / (n + ".json"), test)
    tabla(out / "reparacion", planes)
    print((out / "reparacion.csv").read_text())


if __name__ == "__main__":
    reparar(*map(Path, sys.argv[1:]))
