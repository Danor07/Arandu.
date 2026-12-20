"""Ejecutar exclusivamente en el entorno aislado del banco."""

import ast
import importlib
import inspect
import itertools
import json
import operator
import random
import sys
from collections.abc import Iterator
from pathlib import Path

GROUPS = {
    "forma": ["iterador", "escalar", "anidado"],
    "consumo": ["admite_iterador", "diferido", "parcial"],
    "fronteras": ["admite_vacio", "admite_uno", "admite_texto"],
    "transformacion": [
        "conserva_longitud",
        "invariante_inversion",
        "conserva_orden",
        "idempotente",
    ],
}
SLOTS = {
    "src",
    "seq",
    "it",
    "iterable",
    "iterator",
    "roots",
    "coefficients",
    "signal",
    "vec1",
}
EXTRA = {
    "n": 2,
    "k": 2,
    "size": 2,
    "r": 2,
    "index": 0,
    "value": 1,
    "x": 2,
    "pred": bool,
    "predicate": bool,
    "key": abs,
    "binop": operator.add,
    "ind": 1,
    "el": 0,
    "vec2": (2, 1, 1),
    "kernel": (1, 2),
}


def signed(x):
    return "1" if x else "-1"


def freeze(obj):
    if isinstance(obj, dict):
        return {str(k): freeze(v) for k, v in obj.items()}
    if isinstance(obj, (Iterator, tuple, list, range)):
        values = list(itertools.islice(obj, 513))
        if len(values) > 512:
            raise OverflowError
        return [freeze(x) for x in values]
    if isinstance(obj, (float, int, bool, str, type(None))):
        return obj
    raise TypeError


def key(x):
    return json.dumps(x, sort_keys=True)


def adapt(fn):
    args = list(inspect.signature(fn).parameters.values())
    slots = [
        a.name
        for a in args
        if a.name in SLOTS and a.kind not in (a.VAR_POSITIONAL, a.VAR_KEYWORD)
    ]
    if len(slots) != 1:
        raise ValueError("entrada no unidimensional o no identificada")
    supplied = {}
    for a in args:
        if (
            a.name == slots[0]
            or a.default is not a.empty
            or a.kind in (a.VAR_POSITIONAL, a.VAR_KEYWORD)
        ):
            continue
        if a.name not in EXTRA:
            raise ValueError("parámetro sin adaptador: " + a.name)
        supplied[a.name] = EXTRA[a.name]
    return lambda x: fn(**supplied, **{slots[0]: x})


class Meter:
    def __init__(self, x):
        self.src = iter(x)
        self.count = 0

    def __iter__(self):
        return self

    def __next__(self):
        value = next(self.src)
        self.count += 1
        return value


def sample(f, x):
    a = {}
    log = {}

    def call(tag, v):
        try:
            r = f(v)
            it = isinstance(r, Iterator)
            pre = v.count if isinstance(v, Meter) else None
            if it:
                first = list(itertools.islice(r, 1))
                after = v.count if pre is not None else None
                r = itertools.chain(first, r)
            else:
                after = pre
            data = freeze(r)
            log[tag] = dict(value=data, early=pre, first=after, iterator=it)
            return log[tag]
        except Exception as e:
            log[tag] = dict(error=type(e).__name__)
            return None

    obj = call("lista", list(x))
    alt = call("flujo", Meter(x))
    if obj is None:
        obj = alt
    if obj is None:
        return {}, log
    for tag, v in [("vacio", []), ("uno", [1]), ("texto", "abcde")]:
        a["admite_" + tag] = signed(
            call(tag, iter(v) if "error" in log["lista"] else v) is not None
        )
    a["admite_iterador"] = signed(alt is not None)
    a["diferido"] = signed(alt["early"] == 0) if alt else "0"
    a["parcial"] = signed(alt["first"] < len(x)) if alt else "0"
    y = obj["value"]
    seq = isinstance(y, list)
    a["iterador"] = signed(obj["iterator"])
    a["escalar"] = signed(not isinstance(y, (list, dict)))
    a["anidado"] = (
        signed(any(isinstance(z, (list, dict)) for z in y)) if seq and y else "0"
    )
    a["conserva_longitud"] = signed(len(y) == len(x)) if seq else "0"
    inv = call("inversa", iter(x[::-1]) if "error" in log["lista"] else x[::-1])
    a["invariante_inversion"] = signed(key(y) == key(inv["value"])) if inv else "?"
    simple = seq and bool(y) and all(type(z) == int for z in y)
    if simple:
        it = iter(x)
        a["conserva_orden"] = signed(all(z in it for z in y))
        again = call("segunda", iter(y) if "error" in log["lista"] else list(y))
        a["idempotente"] = signed(key(y) == key(again["value"])) if again else "?"
    else:
        a.update(conserva_orden="0", idempotente="0")
    return a, log


def probe(fn, desafio):
    f = adapt(fn)
    rows = []
    for seed in [71, 193]:
        x = [1, 0, 2, 2, 3, 1, 4, 0]
        if desafio:
            x = [1, 1, -3, 0, 2, 1, 1] if seed == 71 else [-2, 0, 1, 1, 0, 3, -2]
            seed = None
        else:
            random.Random(seed).shuffle(x)
        row, log = sample(f, x)
        if not row:
            raise ValueError(
                "sin salida materializable para enteros planos: " + str(log)
            )
        rows.append(dict(seed=seed, input=x, properties=row, trace=log))
    return {
        k: v if v == rows[1]["properties"][k] else "?"
        for k, v in rows[0]["properties"].items()
    }, rows


WITNESSES = [
    [None, 1, 2],
    [1, 2, None],
    [0, 1, 2],
    [3, 3, 1, 2],
    [-3, -1, 2, 0],
    [1, 2, 3, 4, 5],
    [1, 1, 1, 1],
    [0, 1, 0, 2],
]


def witnesses(fn):
    f = adapt(fn)
    records = []
    for x in WITNESSES:
        try:
            records.append(dict(input=x, value=freeze(f(x.copy()))))
        except Exception as e:
            records.append(dict(input=x, error=type(e).__name__))
    return records


def main():
    jobs, desafio = json.load(sys.stdin)
    out = []
    for mod, allowed in jobs.items():
        m = importlib.import_module(mod)
        functions = [
            n
            for n in ast.parse(Path(m.__file__).read_text()).body
            if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")
        ]
        for n in functions:
            if allowed is not None and n.name not in allowed:
                continue
            result = dict(
                module=mod,
                name=n.name,
                text=n.name
                + " "
                + (ast.get_docstring(n) or "")
                .split(".")[0]
                .split(">>>")[0]
                .strip()[:200],
            )
            try:
                fn = getattr(m, n.name)
                if desafio == "testigos":
                    result["witnesses"] = witnesses(fn)
                else:
                    result["properties"], result["runs"] = probe(fn, desafio)
            except (ValueError, TypeError) as e:
                result["reason"] = str(e)
            out.append(result)
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main()
