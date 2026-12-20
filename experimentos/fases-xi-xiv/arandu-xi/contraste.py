import json
from itertools import combinations

from datos import csvout, digest
from evaluar import BINARY, COLS, score


def contrast(out, base, new):
    pred = out / "predicciones.jsonl"
    if (
        digest(pred)
        != "7698db6d86b312f46df8a46ba9fe61e3eb492e27b8dae57dfd943ce2bc2d6837"
    ):
        raise ValueError("Las predicciones cambiaron respecto al piloto.")
    by = {r["id"]: r["properties"] for r in new}
    before = {r["id"]: r["properties"] for r in base}

    def obs(n, c):
        return by.get(n, {}).get(c, "?")

    changes = [
        dict(id=n, propiedad=c, antes=v, despues=obs(n, c))
        for n, u in before.items()
        for c, v in u.items()
        if v != obs(n, c)
    ]
    csvout(out / "transiciones.csv", changes)
    pairs = []
    for a, b in combinations(sorted(before), 2):
        if before[a] == before[b]:
            split = [c for c in COLS if {obs(a, c), obs(b, c)} == BINARY]
            pairs.append(
                dict(a=a, b=b, divergencias=" ".join(split), separados=bool(split))
            )
    csvout(out / "colisiones.csv", pairs)
    scores = []
    for fold in ["desarrollo", "externo"]:
        x = []
        y = []
        for r in map(json.loads, pred.read_text().splitlines()):
            v = obs(r["id"], r["propiedad"])
            if r["lote"] == fold and v in BINARY:
                x.append(r)
                y.append(dict(r, y=int(v == "1")))
        for battery, batch in [("original", x), ("desafio", y)]:
            scores.extend(
                dict(lote=fold, bateria=battery, **s) for s in score(batch)[0]
            )
    csvout(out / "robustez.csv", scores)
    return changes, pairs, scores


def route(cases, plans, policy):
    result = {}
    for name, row in cases.items():
        if policy in ("REUSE", "SEARCH", "PROP", "RETRY"):
            arm = policy
        elif "-1" in row.values():
            arm = "PROP"
        elif policy == "incognitas" and plans[name]["observations"]:
            arm = "SEARCH"
        else:
            arm = "REUSE"
        result[name] = arm
    return result


def replay(out, cases, plans, archive):
    selected = []
    totals = []
    for policy in ["REUSE", "RETRY", "PROP", "SEARCH", "contraejemplos", "incognitas"]:
        actions = route(cases, plans, policy)
        rows = []
        for n, a in actions.items():
            (r,) = [
                v
                for v in archive
                if v["fase"] == "X" and v["tarea"] == n and v["politica"] == a
            ]
            rows.append(
                dict(
                    regla=policy,
                    tarea=n,
                    accion=a,
                    correcta=r["correcta"],
                    superadas=r["superadas"],
                    total=r["total"],
                    entrada=r["entrada"],
                    salida=r["salida"],
                    inferencia_s=r["tiempo"],
                    sondeo_s=plans[n]["probe_s"]
                    if policy not in ["REUSE", "RETRY"]
                    else 0,
                    busqueda_s=plans[n]["retrieval_s"] if a == "SEARCH" else 0,
                )
            )
        selected += rows
        totals.append(
            dict(
                regla=policy,
                correctas=sum(r["correcta"] for r in rows),
                llamadas=sum(r["accion"] != "REUSE" for r in rows),
                tokens=sum(r["entrada"] + r["salida"] for r in rows),
                **{
                    k: sum(r[k] for r in rows)
                    for k in ["inferencia_s", "sondeo_s", "busqueda_s"]
                },
            )
        )
    csvout(out / "replay.csv", selected)
    csvout(out / "coste.csv", totals)
    return totals


def materialized(rows):
    result = {}
    for r in rows:
        for v in r["runs"]:
            if "value" in v["trace"]["lista"]:
                result.setdefault(r["id"], []).append(
                    dict(input=v["input"], value=v["trace"]["lista"]["value"])
                )
    return result


def witness(a, b, sources):
    found = []
    for phase, data in sources:
        for left in data.get(a, []):
            for right in data.get(b, []):
                if (
                    left["input"] != right["input"]
                    or "value" not in left
                    or "value" not in right
                ):
                    continue
                if json.dumps(left["value"], sort_keys=True) != json.dumps(
                    right["value"], sort_keys=True
                ):
                    found.append(
                        dict(
                            etapa=phase,
                            entrada=left["input"],
                            salida_a=left["value"],
                            salida_b=right["value"],
                        )
                    )
    return found


def separate(out, m, b, base, new, pairs):
    from datos import collect, jsonl

    sources = [("original", materialized(base)), ("desafio", materialized(new))]
    pending = {
        p[k] for p in pairs if not witness(p["a"], p["b"], sources) for k in ["a", "b"]
    }
    td = out / "testigos"
    td.mkdir()
    extra = collect(td, m, b, "testigos", pending)
    sources.append(("adicional", {r["id"]: r["witnesses"] for r in extra}))
    summary = []
    for p in pairs:
        a, b = p["a"], p["b"]
        found = witness(a, b, sources)
        shortest = min(found, key=lambda w: len(w["entrada"])) if found else None
        summary.append(
            dict(
                a=a,
                b=b,
                primera=found[0]["etapa"] if found else "pendiente",
                testigo=shortest,
            )
        )
    jsonl(out / "testigos.jsonl", summary)
    csvout(
        out / "testigos.csv",
        [
            dict(
                a=r["a"],
                b=r["b"],
                primera=r["primera"],
                entrada=(r["testigo"] or {}).get("entrada"),
            )
            for r in summary
        ],
    )
    return summary
