import importlib
import inspect
import json
import sys
from functools import wraps

from banco import FAMILIAS, invoke, measure


def perturb(fn):
    @wraps(fn)
    def capture(*args, **kw):
        return args, kw

    args, kw = invoke(capture, [], False)
    sig = inspect.signature(fn)
    bound = sig.bind(*args, **kw)
    for param in sig.parameters.values():
        k = param.name
        v = bound.arguments.get(k, param.default)
        options = []
        if isinstance(v, bool):
            options = [not v]
        elif isinstance(v, int):
            options = [max(1, v - 1), v + 2]
        elif isinstance(v, str):
            options = ["|"]
        elif k == "default":
            options = [-99]
        elif k in ("pred", "predicate") and callable(v):
            options = [lambda t: t % 2 == 0, lambda t: t > 0]
        for i, other in enumerate(options):

            @wraps(fn)
            def mutant(*a, _k=k, _other=other, **kw):
                b = sig.bind(*a, **kw)
                b.arguments[_k] = _other
                return fn(*b.args, **b.kwargs)

            yield f"{k}.{i}", mutant


def main():
    pkg, new, inputs = json.load(sys.stdin)
    assert not new
    mod = importlib.import_module(pkg + (".strutils" if pkg == "boltons" else ".more"))
    result = {}
    for fam, names in FAMILIAS.items():
        if (fam == "texto") != (pkg == "boltons"):
            continue
        result[fam] = {
            n: {
                key: [measure(f, x, False) for x in inputs[fam]]
                for key, f in perturb(getattr(mod, n))
            }
            for n in names
        }
    print(json.dumps(result))


if __name__ == "__main__":
    main()
