"""Perfiles de práctica y orden de refutación. No recibe los casos de auditoría."""

import time
from collections import defaultdict
from itertools import combinations

from casos import OLD, STATE, Job, oracle, put, run, tasks, v
from reglas import fit, prob
from selector import separation



def domain(op, x):
    if op == "window":
        return x[0]
    if op == "graph":
        return x[0]
    return x


def features(op, x):
    seq = domain(op, x)
    names = [r[0] for r in seq] if op in ("rank", "balance", "compose") else []
    values = (
        seq if op == "window" else [t for row in seq for t in row if isinstance(t, int)]
    )
    f = dict(
        vacio=not seq,
        unidad=len(seq) == 1,
        largo=len(seq) > 4,
        impar=len(seq) % 2 == 1,
        negativo=any(t < 0 for t in values),
        cero=0 in values,
        repetido=len(set(values)) < len(values),
        extremo=any(abs(t) > 32 for t in values),
        mayuscula=any(n.lower() != n for n in names),
        colision=len({n.casefold() for n in names}) != len(names),
    )
    if op in ("interval", "compose"):
        f.update(punto=any(row[-1] == row[-2] for row in seq))
    if op == "graph":
        f.update(mismo=x[1] == x[2], inversa=[x[2], x[1]] in seq)
    if op == "window":
        f.update(entera=len(seq) == x[1], ancho_uno=x[1] == 1)
    if op == "rank":
        f.update(empate=any(a[1] == b[1] for a, b in combinations(seq, 2)))
    return f


def pool(op):
    # One bank for all tickets and versions in a family, including unrelated controls.
    extras = {
        "balance": [
            [["ALFA", 1], ["alfa", -1]],
            [["B", -70], ["A", 70]],
            [["C", 48], ["c", 4]],
            [["d", -1], ["D", 2]],
            [["q", 0]],
            [],
            [["m", -201], ["m", 201], ["z", 9]],
        ],
        "rank": [
            [["Z", 0], ["a", 0]],
            [["B", 1], ["c", 2]],
            [["za", -2], ["Aa", -2], ["Z", -2]],
            [["e", 99], ["E", 99]],
            [],
            [["a", 0]],
        ],
        "graph": [
            [[[1, -3], [-3, 4]], 1, 4],
            [[[-5, 1]], 1, -5],
            [[[1, 4], [4, -9]], 4, -9],
            [[], 0, 1],
            [[[3, 3]], 3, 3],
        ],
        "interval": [
            [[1, 1], [2, 4]],
            [[0, 1], [2, 2], [5, 6]],
            [],
            [[-1, 0], [0, 2]],
            [[1, 4], [2, 3]],
        ],
        "compose": [[["A", -4, 1, 2], ["a", 8, 2, 3]], [], [["Z", 0, 1, 1]]],
        "window": [[[], 0], [[1, 1], 2], [[0], 1], [[99, -2, 0], 2], [[-3, -2, -1], 1]],
    }
    t = next(t for t in tasks.TASKS if t.operation == op)
    return extras[op] + tasks.make_cases(t, 144444, 13, True)


def pairs(d):
    return set(combinations(sorted(d.items()), 2))


def build(dest):
    t0 = time.perf_counter()
    groups = defaultdict(list)
    for cap in STATE["caps"]:
        groups[cap["key"].split(":")[0]].append(cap)
    bank = {}
    for op, caps in groups.items():
        xs = pool(op)
        attrs = [features(op, x) for x in xs]
        rows = {}
        faults = {}
        trees = {}
        for cap in caps:
            code = v.get(OLD, cap["sha256"])
            values, err, _ = run(code, xs)
            if values is None:
                raise ValueError((cap["key"], err))
            rows[cap["key"]] = values
        if op == "rank":
            t = Job(0, "rank", "reverse")
            rows["contraste:reverse"] = [oracle(t, x) for x in xs]
        for a, b in combinations(rows, 2):
            key = a + "~" + b
            y = [
                v.dumps(i) != v.dumps(j) for i, j in zip(rows[a], rows[b], strict=True)
            ]
            faults[key] = y
            if any(y):
                trees[key] = fit(attrs, y, 2)
        diff = [separation(rows, k) for k in range(len(xs))]
        risk = [
            max([prob(tree, f) for tree in trees.values()], default=0) for f in attrs
        ]
        # Pairwise novelty, separation and estimated risk share one scale.
        states = [pairs(f) for f in attrs]
        covered = set()
        indices = []
        for i in range(6):

            def score(k):
                novelty = len(states[k] - covered) / len(states[k])
                return (
                    novelty + 0.5 * diff[k] / max(1, max(diff)) + 0.5 * risk[k]
                    if i < 3
                    else novelty
                )

            pick = max((k for k in range(len(xs)) if k not in indices), key=score)
            indices.append(pick)
            covered.update(states[pick])
        bank[op] = dict(
            entradas=xs,
            rasgos=attrs,
            capacidades=rows,
            variantes=faults,
            perfiles=trees,
            separacion=diff,
            riesgo=risk,
            orden=indices,
        )
    sec = time.perf_counter() - t0
    put(dest / "matrices.json", bank)
    put(
        dest / "adquisicion.json",
        dict(
            seconds=sec,
            executions=len(STATE["caps"]),
            cases=sum(
                len(bank[c["key"].split(":")[0]]["entradas"]) for c in STATE["caps"]
            ),
        ),
    )
    return bank


def coverage(op, examples, entry):
    previous = set().union(*(pairs(a) for a in entry["rasgos"]))
    current = set().union(*(pairs(features(op, x)) for x in examples))
    return len(previous & current) / len(current)


def confidence(version, ambiguous, profile, verified, passed):
    if version == "cambio" or not passed or not verified:
        return 0
    return (
        (35 if version == "vigente" else 18)
        + 20 * profile
        + 25
        + 20
        - 10 * int(ambiguous)
    )


def action(mode, version, ambiguous, score, extra=None):
    if version == "cambio" or not score:
        return "investigar"
    if mode == "DISCRETA":
        if version == "vigente" and not ambiguous:
            return "reutilizar"
        if extra is None:
            return "verificar"
        return "reutilizar" if extra and version == "vigente" else "investigar"
    if score >= 80:
        return "reutilizar"
    if score < 55:
        return "investigar"
    if extra is None:
        return "verificar"
    return "reutilizar" if extra and score + 5 >= 80 else "investigar"
