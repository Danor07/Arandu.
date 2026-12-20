import math
import random
from itertools import combinations


def key(x):
    return x if isinstance(x, str) else tuple(x)


def fresh(kind, seed, n, used):
    rng = random.Random(seed)
    xs = []
    while len(xs) < n:
        if kind == "lista":
            x = rng.choices([-5, -2, -1, 0, 0, 1, 1, 2, 3, 6], k=rng.randint(1, 7))
            if rng.random() < 0.25:
                x.sort(reverse=rng.choice([True, False]))
        else:
            pieces = [
                "a",
                "q",
                "Z",
                "z",
                "s",
                "X",
                "0",
                "31",
                "!",
                "_",
                "&",
                " ",
                "\t",
                "\n",
                "\n\n",
                "<i>",
                "</i>",
                "cajas",
                "ño",
                "ع",
                "🍉",
                "mouse",
                "box",
                "fish",
            ]
            x = "".join(rng.choices(pieces, k=rng.randint(1, 6)))
        if key(x) not in used:
            used.add(key(x))
            xs.append(x)
    return xs


def batches(kind, base):
    used = set(map(key, base))
    return [base] + [
        fresh(kind, s, n, used) for s, n in [(13601, 96), (13602, 64), (13603, 128)]
    ]


def features(x):
    text = isinstance(x, str)
    z = dict(
        vacia=not x,
        unidad=len(x) == 1,
        corta=len(x) <= 2,
        larga=len(x) >= 5,
        impar=len(x) % 2 == 1,
        repite=len(set(x)) < len(x),
        adyacente=any(a == b for a, b in zip(x, x[1:])),
        extremos=len(x) > 1 and x[0] == x[-1],
    )
    if text:
        z.update(
            mayuscula=any(c.isupper() for c in x),
            digito=any(c.isdigit() for c in x),
            no_ascii=not x.isascii(),
            blanco=any(c.isspace() for c in x),
            salto="\n" in x,
            parrafo="\n\n" in x,
            marca="<" in x and ">" in x,
            signo=any(not (c.isspace() or c.isalnum()) for c in x),
            borde=x.strip() != x,
        )
    else:
        z.update(
            cero=0 in x,
            negativo=any(a < 0 for a in x),
            positivo=any(a > 0 for a in x),
            empieza_cero=x[:1] == [0],
            termina_cero=x[-1:] == [0],
            sube=any(a < b for a, b in zip(x, x[1:])),
            baja=any(a > b for a, b in zip(x, x[1:])),
            estricta=len(x) > 1 and all(a < b for a, b in zip(x, x[1:])),
            mixta=bool(x and min(x) < 0 < max(x)),
        )
    return z


def fit(X, y, depth):
    def train(rows, d):
        s = sum(y[i] for i in rows)
        n = len(rows)
        node = {"n": n, "fallos": s, "p": (s + 1) / (n + 2)}
        if s in (0, n) or not d:
            return node
        best = 1e-10
        for c in sorted(X[0]):
            a = [i for i in rows if X[i][c]]
            h = len(a)
            if min(h, n - h) < 3:
                continue
            t = sum(y[i] for i in a)
            gain = t**2 / h + (s - t) ** 2 / (n - h) - s**2 / n
            if gain > best:
                best = gain
                split = c
                left = a
        if best > 1e-10:
            node.update(
                cond=split,
                si=train(left, d - 1),
                no=train([i for i in rows if not X[i][split]], d - 1),
            )
        return node

    return train(list(range(len(y))), depth)


def prob(tree, x):
    while "cond" in tree:
        tree = tree["si" if x[tree["cond"]] else "no"]
    return tree["p"]


def schedule(xs, rows):
    X = list(map(features, xs))
    opt = list(range(len(xs)))

    def diverse():
        states = [set(combinations(tuple(v.items()), 2)) for v in X]
        covered = set()
        order = []
        for _ in range(5):
            i = max(
                (i for i in opt if i not in order),
                key=lambda j: len(states[j] - covered),
            )
            order.append(i)
            covered.update(states[i])
        return order

    def choose(depth):
        trees = [r[depth] for r in rows if r["fallos"]]
        val = [[prob(t, x) for t in trees] for x in X]
        weight = [1.0] * len(trees)
        order = []
        for _ in range(5):
            i = max(
                (i for i in opt if i not in order),
                key=lambda j: sum(a * b for a, b in zip(val[j], weight)),
            )
            order.append(i)
            weight = [a * (1 - b) for a, b in zip(weight, val[i])]
        return order

    return {
        "LARGA": sorted(opt, key=lambda j: -len(xs[j]))[:5],
        "DIVERSA": diverse(),
        "SIMPLE": choose("simple"),
        "MATRIZ": choose("matriz"),
    }


def score(labels, order, budget):
    if order is None:
        n = len(labels)
        ok = n - sum(labels)

        def miss(k):
            return math.comb(ok, k) / math.comb(n, k)

        return 1 - miss(budget), sum(miss(j) for j in range(budget))
    for j, i in enumerate(order[:budget], 1):
        if labels[i]:
            return 1, j
    return 0, budget
