import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experimento import ROOT, compare, dump, kind, sha, verify, writecsv, xy
from reglas import features, prob, score


def select(vals):
    weights = [1.0] * len(vals)
    picks = []
    for _ in range(5):
        j = max(
            (j for j in range(80) if j not in picks),
            key=lambda i: sum(w * v[i] for w, v in zip(weights, vals)),
        )
        picks.append(j)
        weights = [w * (1 - v[j]) for w, v in zip(weights, vals)]
    return picks


def run(base, batches, out):
    out.mkdir()
    verify(base)
    inputs = batches / "planes.json"
    assert sha(inputs) == json.loads((batches / "sello.json").read_text())["plan"]
    banks = json.loads(inputs.read_text())
    rows = {
        k: v["matriz"]
        for k, v in json.loads((base / "modelos.json").read_text()).items()
        if v["fallos"]
    }
    plans = {}
    for s, bank in banks.items():
        plans[s] = {}
        for domain in bank:
            X = list(map(features, bank[domain]["entradas"]))
            profiles = {
                k: [prob(t, x) for x in X]
                for k, t in rows.items()
                if kind(k.split("/")[0]) == domain
            }
            general = select(list(profiles.values()))
            assert general == bank[domain]["planes"]["MATRIZ"][0]
            for label, vec in profiles.items():

                def same(k):
                    return k.rsplit("/", 1)[0] == label.rsplit("/", 1)[0]

                others = [p for k, p in profiles.items() if same(k) and k != label]
                plans[s][label] = dict(
                    AZAR=None,
                    DIVERSA=bank[domain]["planes"]["DIVERSA"][0],
                    GLOBAL=general,
                    FUNCION=select([p for k, p in profiles.items() if same(k)]),
                    RIESGO=select([vec]),
                    OTRA=select(
                        others or [p for k, p in profiles.items() if not same(k)]
                    ),
                )
    dump(out / "planes.json", plans)
    dump(
        out / "sello.json",
        dict(
            planes=sha(out / "planes.json"),
            bancos=sha(inputs),
            protocolo=sha(ROOT / "RECURRENCIA.md"),
            programa=sha(Path(__file__)),
            modelos=sha(base / "modelos.json"),
        ),
    )
    cases = []
    scores = defaultdict(list)
    for s, bank in banks.items():
        vals = xy({k: v["entradas"] for k, v in bank.items()})
        observed = compare(*vals)
        dump(out / f"{s}.json", observed)
        for label, policies in plans[s].items():
            y = observed[label]
            for policy, path in policies.items():
                for h in (1, 3, 5):
                    hits, cost = score(y, path, h)
                    item = dict(
                        semilla=s,
                        caso=label,
                        metodo=policy,
                        tope=h,
                        alcanzable=int(any(y)),
                        detectado=hits,
                        consultas=cost,
                    )
                    cases.append(item)
                    for group in ("todos", label.split("/")[-1]):
                        scores[group, policy, h, s].append(item)
    writecsv(out / "casos.csv", cases)
    groups = defaultdict(list)
    for (g, p, h, s), rs in scores.items():
        groups[g, p, h].append(
            dict(
                n=len(rs),
                **{
                    k: sum(i[k] for i in rs)
                    for k in ("alcanzable", "detectado", "consultas")
                },
            )
        )
    totals = [
        dict(
            grupo=g, metodo=p, tope=h, **{k: mean(v[k] for v in vals) for k in vals[0]}
        )
        for (g, p, h), vals in sorted(groups.items())
    ]
    writecsv(out / "resumen.csv", totals)


if __name__ == "__main__":
    run(*(ROOT / arg for arg in sys.argv[1:]))
