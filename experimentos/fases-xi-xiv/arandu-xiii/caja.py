"""Paquetes de terceros solo desde el entorno aislado."""

import copy
import importlib
import json
import sys
from collections.abc import Iterator
from itertools import combinations

LISTA = "lis max_sublist_sum mergesort quicksort bucketsort powerset kth next_permutation find_first_in_sorted find_in_sorted flatten kheapsort".split()
TEXTO = "lcs_length levenshtein longest_common_subsequence is_valid_parenthesization".split()
QHASH = "4257f44b0ff1181dedaedee6a447e133219fcebf"


def args(n, x):
    if n == "bucketsort":
        return [[a + 5 for a in x], max(x, default=0) + 6]
    if n == "powerset":
        return [sorted(set(x))]
    if n == "kth":
        return [x or [0], len(x) // 2]
    if n == "next_permutation":
        return [sorted(range(len(x)), key=x.__getitem__)]
    if n.startswith("find_"):
        return [sorted(x), 0]
    if n == "flatten":
        return [[[a] if a % 2 else a for a in x]]
    if n == "kheapsort":
        return [x, max(1, len(x) - 1)]
    if n == "is_valid_parenthesization":
        return ["".join("()"[ord(c) % 2] for c in x)]
    if n in TEXTO:
        s = "".join("abc"[ord(c) % 3] for c in x[:8])
        return [s[::2], s[1::2]]
    return [x]


def subsets(a):
    return [v for i in range(len(a) + 1) for v in combinations(a, i)]


def subseq(a, b):
    it = iter(b)
    return all(x in it for x in a)


def canonical(n, a, v):
    if n == "find_in_sorted":
        if type(v) == int and (
            v == -1 and a[1] not in a[0] or 0 <= v < len(a[0]) and a[0][v] == a[1]
        ):
            return ["busqueda", True]
        return ["busqueda", False]
    if n == "longest_common_subsequence":
        if type(v) == str and all(subseq(v, s) for s in a):
            return ["longitud", len(v)]
        return ["invalida"]
    if n == "powerset":
        return ["conjuntos", sorted(sorted(t) for t in v)]
    return [type(v).__name__, v]


def independent(n, a):
    x = a[0]
    if n in ["bucketsort", "mergesort", "quicksort", "kheapsort"]:
        return sorted(x)
    if n == "max_sublist_sum":
        return max(sum(x[i:j]) for i in range(len(x) + 1) for j in range(i, len(x) + 1))
    if n == "lis":
        return max(len(s) for s in subsets(x) if list(s) == sorted(set(s)))
    if n == "powerset":
        return [list(t) for t in subsets(x)]
    if n == "kth":
        return sorted(x)[a[1]]
    if n.startswith("find_"):
        return x.index(a[1]) if a[1] in x else -1
    if n == "flatten":
        return [y for e in x for y in (e if isinstance(e, list) else [e])]
    if n == "next_permutation":
        for i in range(len(x) - 2, -1, -1):
            larger = [k for k in x[i + 1 :] if k > x[i]]
            if larger:
                z = min(larger)
                return x[:i] + [z] + sorted(set(x[i:]) - {z})
        return None
    if n == "is_valid_parenthesization":
        while "()" in x:
            x = x.replace("()", "")
        return not x
    y = a[1]
    if n == "longest_common_subsequence":
        return "".join(max((s for s in subsets(x) if subseq(s, y)), key=len))
    if n == "lcs_length":
        return max(
            j - i
            for i in range(len(x) + 1)
            for j in range(i, len(x) + 1)
            if x[i:j] in y
        )
    if n == "levenshtein":
        row = list(range(len(y) + 1))
        for i, l in enumerate(x, 1):
            prev = row
            row = [i]
            for j, r in enumerate(y, 1):
                row.append(min(row[-1] + 1, prev[j] + 1, prev[j - 1] + (l != r)))
        return row[-1]
    raise ValueError(n)


class Limit(Exception):
    pass


def call(fn, a, n):
    left = 50000

    def count(frame, event, arg):
        nonlocal left
        if event == "line":
            left -= 1
            if left < 0:
                raise Limit
        return count

    try:
        try:
            values = copy.deepcopy(a)
            sys.settrace(count)
            result = fn(*values)
            if isinstance(result, Iterator):
                result = list(result)
        finally:
            sys.settrace(None)
        return canonical(n, a, result)
    except Exception as e:
        return ["error", type(e).__name__]


def main():
    xs = json.load(sys.stdin)
    output = {}
    for n in LISTA + TEXTO:
        functions = [
            getattr(importlib.import_module(m + "." + n), n)
            for m in ["correct_python_programs", "python_programs"]
        ]
        output[n] = []
        for x in xs["lista" if n in LISTA else "texto"]:
            a = args(n, x)
            ref, got = [call(f, a, n) for f in functions]
            oracle = canonical(n, a, independent(n, a))
            if ref != oracle:
                raise RuntimeError((n, a, ref, oracle))
            output[n].append(
                dict(args=a, referencia=ref, observado=got, difiere=got != ref)
            )
    print(
        json.dumps(output, default=lambda v: {"tipo_no_serializable": type(v).__name__})
    )


if __name__ == "__main__":
    main()
