import json
import random
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experimento import LISTA, ROOT, dump, kind, quix, sha, verify, writecsv
from reglas import features, fresh, key, schedule, score


def routes(xs, models):
    normal = schedule(xs, models)
    codes = [set(combinations(tuple(features(x).items()), 2)) for x in xs]

    def expand(i):
        seen = codes[i].copy()
        path = [i]
        for _ in range(4):
            j = max(
                (n for n in range(len(xs)) if n not in path),
                key=lambda n: len(codes[n] - seen),
            )
            path.append(j)
            seen.update(codes[j])
        return path

    paths = [expand(i) for i in range(len(xs))]
    assert normal["DIVERSA"] == paths[0]
    return dict(
        AZAR=[None],
        MATRIZ=[normal["MATRIZ"]],
        LARGA=[normal["LARGA"]],
        DIVERSA=[paths[0]],
        DIVERSA_MEDIA=paths,
        PRIMERA=[paths[normal["MATRIZ"][0]]],
    )


def run(base, out):
    verify(base)
    out.mkdir()
    parts = json.loads((base / "entradas.json").read_text())
    models = json.loads((base / "modelos.json").read_text())
    used = {
        k: {key(v) for batch in slices for v in batch} for k, slices in parts.items()
    }
    plan = {}
    for seed in range(13700, 13708):
        plan[seed] = {}
        for k in parts:
            xs = fresh(k, seed, 80, used[k])
            random.Random(seed + 900).shuffle(xs)
            plan[seed][k] = {
                "entradas": xs,
                "planes": routes(
                    xs, [r for l, r in models.items() if kind(l.split("/")[0]) == k]
                ),
            }
    dump(out / "planes.json", plan)
    dump(
        out / "sello.json",
        dict(
            plan=sha(out / "planes.json"),
            metodo=sha(Path(__file__)),
            texto=sha(ROOT / "EXTENSION.md"),
            base=sha(base / "sello.json"),
        ),
    )
    raw = quix(
        {k: [v for entry in plan.values() for v in entry[k]["entradas"]] for k in parts}
    )
    dump(out / "evaluacion.json", raw)
    rows = []
    by = defaultdict(list)
    for idx, (seed, choice) in enumerate(plan.items()):
        for name, results in raw.items():
            k = "lista" if name in LISTA else "texto"
            labels = [r["difiere"] for r in results[80 * idx : 80 * (idx + 1)]]
            for policy, orders in choice[k]["planes"].items():
                for h in [1, 3, 5]:
                    s = [score(labels, order, h) for order in orders]
                    row = dict(
                        semilla=seed,
                        programa=name,
                        politica=policy,
                        tope=h,
                        alcanzable=int(any(labels)),
                        detectado=mean(t[0] for t in s),
                        consultas=mean(t[1] for t in s),
                    )
                    rows.append(row)
                    by[seed, policy, h].append(row)
    writecsv(out / "detalle.csv", rows)
    groups = defaultdict(list)
    totals = []
    for (seed, p, h), rs in sorted(by.items()):
        r = dict(
            semilla=seed,
            politica=p,
            tope=h,
            **{
                k: sum(a[k] for a in rs)
                for k in ["alcanzable", "detectado", "consultas"]
            },
        )
        groups[p, h].append(r)
        totals.append(r)
    writecsv(out / "por_banco.csv", totals)
    summary = []
    for (p, h), rs in sorted(groups.items()):
        vals = [r["detectado"] for r in rs]
        summary.append(
            dict(
                politica=p,
                tope=h,
                media=mean(vals),
                minimo=min(vals),
                maximo=max(vals),
                consultas=mean(r["consultas"] for r in rs),
            )
        )
    writecsv(out / "resumen.csv", summary)


if __name__ == "__main__":
    run(ROOT / sys.argv[1], ROOT / sys.argv[2])
