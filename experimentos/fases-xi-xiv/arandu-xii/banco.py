import copy
import importlib
import json
import sys
from collections.abc import Iterator

FAMILIAS = {
    "consulta": "first last nth_or_last one only ilen all_unique is_sorted exactly_n minmax".split(),
    "grupos": "chunked sliced windowed ichunked distribute divide chunked_even split_at split_before split_after".split(),
    "texto": "camel2under under2camel slugify singularize pluralize a10n html2text unwrap_text asciify is_ascii".split(),
}
CAMBIOS = {
    "consulta": "first last nth_or_last is_sorted exactly_n minmax".split(),
    "grupos": FAMILIAS["grupos"],
    "texto": "slugify unwrap_text asciify".split(),
}
LISTAS = [
    [],
    [1],
    [0],
    [1, 1],
    [1, 2],
    [2, 1],
    [0, 0, 0],
    [1, 0, 1],
    [0, 1, 2],
    [3, 2, 1],
    [1, 2, 3, 4],
    [0, -1, -1, 0],
    [1, 2, 1, 2, 0],
    [2, 4, 6, 8, 10],
    [1, 1, 0, 1, 0, 0],
    [5, 4, 3, 0, 2, 1, 0],
]
TEXTOS = [
    "",
    "a",
    "cars",
    "mouse",
    "TwoWords",
    "foo_bar",
    "Foo BAR 42",
    "123",
    "Héllø!",
    "<b>Test</b>",
    "one\ntwo",
    "X - y_z",
    "httpServerID",
    "demonstration",
    "   letters   ",
    "🙂",
]
PUBLICAS = {"consulta": LISTAS, "grupos": LISTAS, "texto": TEXTOS}


def invoke(fn, x, change):
    n = fn.__name__
    size = 3 if change else 2
    if n in ["first", "last", "minmax"] and change:
        return fn(x, default=41)
    if n == "is_sorted" and change:
        return fn(x, strict=True)
    if n in [
        "nth_or_last",
        "exactly_n",
        "chunked",
        "sliced",
        "windowed",
        "ichunked",
        "chunked_even",
    ]:
        return fn(x, size)
    if n in ["divide", "distribute"]:
        return fn(size, x)
    if n.startswith("split_"):
        return fn(x, (lambda y: y < 0) if change else (lambda y: y == 0))
    if n == "slugify" and change:
        return fn(x, delim="-")
    if n == "unwrap_text" and change:
        return fn(x, ending=" ")
    if n == "asciify" and change:
        return fn(x, ignore=True)
    return fn(x)


def freeze(v):
    if isinstance(v, Iterator):
        return ["iter", [freeze(t) for t in v]]
    if type(v) in (list, tuple):
        return [type(v).__name__, [freeze(t) for t in v]]
    if isinstance(v, bytes):
        return ["bytes", v.hex()]
    if type(v) not in (int, bool, str, type(None)):
        raise TypeError("sin normalizar")
    return [type(v).__name__, v]


def measure(fn, x, change):
    try:
        return freeze(invoke(fn, copy.deepcopy(x), change))
    except (ValueError, IndexError, StopIteration, AttributeError) as exc:
        return ["exception", type(exc).__name__]


def main():
    pkg, new, inputs = json.load(sys.stdin)
    mod = importlib.import_module(
        pkg + ".strutils" if pkg == "boltons" else pkg + ".more"
    )
    result = {}
    for fam, names in FAMILIAS.items():
        if (fam == "texto") != (pkg == "boltons"):
            continue
        calls = [(n, False) for n in names]
        if new:
            calls.extend((n, True) for n in CAMBIOS[fam])
        result[fam] = {
            name + ("*" if change else ""): [
                measure(getattr(mod, name), x, change) for x in inputs[fam]
            ]
            for name, change in calls
        }
    print(json.dumps(result, ensure_ascii=True))


if __name__ == "__main__":
    main()
