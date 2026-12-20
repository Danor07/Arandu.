import math
import random
import re
from collections import Counter
from fractions import Fraction
from statistics import mean

from datos import csvout, jsonl
from sondas import GROUPS

COLS = sum(GROUPS.values(), [])
BINARY = {"1", "-1"}
METHODS = ["uniforme", "frecuencia", "texto", "incidencia", "combinado"]


def agreement(a, b, hide):
    common = [c for c in COLS if c not in hide and a[c] in BINARY and b[c] in BINARY]
    return (
        Fraction(sum(a[c] == b[c] for c in common), len(common))
        if len(common) >= 3
        else None
    )


def words(a, b):
    x, y = (Counter(re.findall("[a-z]+", s.lower())) for s in (a, b))
    return round(
        sum(x[k] * y[k] for k in x)
        / math.sqrt(sum(t * t for t in x.values()) * sum(t * t for t in y.values())),
        12,
    )


def weights(items, k):
    if not items:
        return {}
    cut = sorted(items.values(), reverse=True)[min(len(items), k) - 1]
    frac = (min(len(items), k) - sum(v > cut for v in items.values())) / sum(
        v == cut for v in items.values()
    )
    return {n: 1 if d > cut else frac for n, d in items.items() if d >= cut}


def probability(labels, sims, default):
    w = weights({n: v for n, v in sims.items() if n in labels and v is not None}, 3)
    if not w:
        return default, w
    return (1 + sum(v * labels[n] for n, v in w.items())) / (2 + sum(w.values())), w


def predict(rows):
    dev = [r for r in rows if r["lote"] == "desarrollo"]
    names = {r["name"] for r in rows if r["lote"] == "externo"}
    for test in rows:
        train = [
            r
            for r in dev
            if r["id"] != test["id"]
            and (test["lote"] == "desarrollo" or r["name"] not in names)
        ]
        txt = {r["id"]: words(test["text"], r["text"]) for r in train}
        for group, masked in GROUPS.items():
            sim = {
                r["id"]: agreement(test["properties"], r["properties"], masked)
                for r in train
            }
            for c in masked:
                if test["properties"][c] not in BINARY:
                    continue
                labels = {
                    r["id"]: int(r["properties"][c] == "1")
                    for r in train
                    if r["properties"][c] in BINARY
                }
                base = (sum(labels.values()) + 1) / (len(labels) + 2)
                t, wt = probability(labels, txt, base)
                s, ws = probability(labels, sim, base)
                yield dict(
                    lote=test["lote"],
                    id=test["id"],
                    familia=group,
                    propiedad=c,
                    y=int(test["properties"][c] == "1"),
                    uniforme=0.5,
                    frecuencia=base,
                    texto=t,
                    incidencia=s,
                    combinado=(s + t) / 2,
                    n=len(labels),
                    vecinos_texto=wt,
                    vecinos_incidencia=ws,
                )


def score(rows):
    by = {}
    for r in rows:
        by.setdefault(r["id"], []).append(r)
    losses = {
        m: [mean((r[m] - r["y"]) ** 2 for r in group) for group in by.values()]
        for m in METHODS
    }

    def hit(p, y):
        return 0.5 if math.isclose(p, 0.5, abs_tol=1e-12) else int((p > 0.5) == y)

    return [
        dict(
            metodo=m,
            funciones=len(by),
            celdas=len(rows),
            brier=mean(losses[m]),
            balanceada=mean(
                mean(hit(r[m], y) for r in rows if r["y"] == y) for y in [0, 1]
            )
            if len({r["y"] for r in rows}) == 2
            else None,
        )
        for m in METHODS
    ], losses


def evaluate(out, rows):
    pred = list(predict(rows))
    jsonl(out / "predicciones.jsonl", pred)
    summary = []
    diff = []
    for fold in ["desarrollo", "externo"]:
        for g in ["todas", *GROUPS]:
            batch = [
                r for r in pred if r["lote"] == fold and g in ("todas", r["familia"])
            ]
            scores, losses = score(batch)
            summary.extend(dict(lote=fold, familia=g, **v) for v in scores)
            for baseline in ["frecuencia", "texto"]:
                d = [
                    a - b
                    for a, b in zip(losses["incidencia"], losses[baseline], strict=True)
                ]
                rng = random.Random(7101)
                boot = sorted(
                    sum(rng.choices(d, k=len(d))) / len(d) for i in range(2000)
                )
                diff.append(
                    dict(
                        lote=fold,
                        familia=g,
                        contra=baseline,
                        delta=mean(d),
                        p025=boot[49],
                        p975=boot[1949],
                    )
                )
    csvout(out / "metricas.csv", summary)
    csvout(out / "diferencias.csv", diff)
    return summary, diff


def concepts(rows):
    known = {
        r["id"]: frozenset(k for k, v in r["properties"].items() if v == "1")
        for r in rows
    }
    dev = {r["id"] for r in rows if r["lote"] == "desarrollo"}
    sets = set()
    for n in sorted(dev):
        s = known[n]
        sets.update([s] + [s & t for t in sets])
    for s in sorted(sets, key=lambda v: (-len(v), sorted(v))):
        support = {n for n, v in known.items() if s <= v}
        if s and len(support & dev) >= 3:
            yield dict(
                propiedades=" + ".join(sorted(s)),
                desarrollo=len(support & dev),
                externo=len(support - dev),
                miembros=" ".join(sorted(support)),
            )


def triage(out, m, b):
    train = [(r["signature"], r["examples"], int(not r["correct"])) for r in m]
    hold = [
        dict(
            nombre=r["name"],
            firma=r["same"],
            ejemplos=r["public"] == "ok",
            estado=r["public"],
            fallo=int(not r["correct"]),
        )
        for r in b
    ]
    stats = []
    for name, fields in [
        ("global", ()),
        ("firma_sola", (0,)),
        ("ejemplos_solos", (1,)),
        ("ambos", (0, 1)),
    ]:
        for r in hold:
            values = (r["firma"], r["ejemplos"])
            ys = [t[2] for t in train if all(t[j] == values[j] for j in fields)]
            r[name] = (sum(ys) + 1) / (len(ys) + 2)
        w = weights({r["nombre"]: r[name] for r in hold}, 4)
        for r in hold:
            r["revision_" + name] = w.get(r["nombre"], 0)
        stats.append(
            dict(
                metodo=name,
                brier=mean((r[name] - r["fallo"]) ** 2 for r in hold),
                fallos_en_cuatro=sum(r["fallo"] * w.get(r["nombre"], 0) for r in hold),
            )
        )
    csvout(out / "riesgos.csv", hold)
    csvout(out / "priorizacion.csv", stats)
    return stats
