"""El selector recibe una biblioteca de respuestas y una consulta sin identidad."""

import json
from collections import Counter
from fractions import Fraction
from math import comb

POLICIES = ["AZAR", "FIJA", "ACTIVA", "CONFIRMA"]


def fingerprint(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def separation(pool, index):
    hist = Counter(fingerprint(v[index]) for v in pool.values())
    return comb(len(pool), 2) - sum(comb(n, 2) for n in hist.values())


def choose(policy, base, current, xs, used):
    def key(i):
        new = False
        if policy == "CONFIRMA" and len(current) == 1:
            row = next(iter(current.values()))
            new = all(row[i] != row[j] for j in used)
        pool = (
            current if policy in ("ACTIVA", "CONFIRMA") and len(current) > 1 else base
        )
        return new, separation(pool, i), -len(xs[i]), -i

    return max((i for i in range(len(xs)) if i not in used), key=key)


def paths(base, xs, ask, policy, budget):
    def walk(pool, used, mass, confirmed):
        final = len(used) == budget or (
            policy != "EXHAUSTIVA"
            and (not pool or (len(pool) == 1 and (policy != "CONFIRMA" or confirmed)))
        )
        if final:
            accept = len(pool) == 1 and (policy != "CONFIRMA" or confirmed)
            yield dict(
                indices=used,
                restantes=list(pool),
                elegido=next(iter(pool)) if accept else None,
                peso=[mass.numerator, mass.denominator],
            )
            return
        if policy == "AZAR":
            options = [j for j in range(len(xs)) if j not in used]
        elif policy == "EXHAUSTIVA":
            options = [len(used)]
        else:
            options = [choose(policy, base, pool, xs, used)]
        for i in options:
            answer = ask(i)
            survivors = {k: v for k, v in pool.items() if v[i] == answer}
            yield from walk(survivors, used + [i], mass / len(options), len(pool) == 1)

    yield from walk(base, [], Fraction(1), False)
