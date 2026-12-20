"""Preparación independiente del corrector y enrutamiento previo."""

import ast
import hashlib
import json
import math
import random
import re
import subprocess
import sys
import textwrap
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TASKS = {
    "all_equal": "m",
    "apnumber": "h",
    "parse_int_list": "b",
    "tail": "m",
    "ordinal": "h",
    "sliding_window": "m",
    "strip_ansi": "b",
    "first_true": "m",
}
CONTROLS = {"tail", "strip_ansi", "first_true"}
MOD = {
    "m": "more_itertools/recipes.py",
    "h": "src/humanize/number.py",
    "b": "boltons/strutils.py",
}
COMMITS = {
    "m": "8c1a6ef241b51ff055e89219f050ccf4f15f37f6",
    "b": "4332b35a278d694f30c99881faa61cde695c7a96",
    "h": "fedf432b5bd7751b3417447b647e43aa2ac7507d",
}
ARMS = ["RETRY", "PROP", "SEARCH"]


def dump(x):
    return json.dumps(x, ensure_ascii=True, sort_keys=True)


def sha(x):
    return hashlib.sha256(x.encode()).hexdigest()


def save(path, x):
    t = path.with_suffix(".tmp")
    t.write_text(dump(x) + "\n")
    t.replace(path)


def read(p):
    return json.loads(p.read_text())


def verify(src):
    for k, h in COMMITS.items():
        if subprocess.check_output(
            ["git", "-C", src / k, "rev-parse", "HEAD"], text=True
        ).strip() != h or subprocess.check_output(
            ["git", "-C", src / k, "status", "--porcelain"]
        ):
            raise ValueError(k)


def extract(text, name):
    tree = ast.parse(text)
    target = next(
        x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == name
    )
    doc = ast.get_docstring(target)
    sig = f"def {name}({ast.unparse(target.args)}):"
    imports = "\n".join(
        ast.unparse(x) for x in tree.body if isinstance(x, (ast.Import, ast.ImportFrom))
    )
    tree.body = [
        x for x in tree.body if not (isinstance(x, ast.FunctionDef) and x.name in TASKS)
    ]
    return sig, doc, imports, tree


def research(root, name, tree, doc):
    funcs = [x for x in tree.body if isinstance(x, ast.FunctionDef)]
    calls = {}
    for f in funcs:
        for node in ast.walk(f):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                calls.setdefault(node.func.id, set()).add(f.name)
    choices = []
    for f in funcs:
        shared = len(calls.get(f.name, ()))
        prefix = f.name.startswith("_" + name + "_")
        mentioned = bool(re.search(r"\b" + re.escape(f.name) + r"\b", doc))
        score = (
            100 * prefix
            + 40 * mentioned
            + (min(20, shared) * 3 if f.name.startswith("_") and shared >= 2 else 0)
        )
        if not score:
            continue
        body = ast.unparse(f).splitlines()
        if ast.get_docstring(f):
            f.body = f.body[1:]
            body = ast.unparse(f).splitlines()
        snippet = "\n".join(body)
        if len(snippet) > 620:
            snippet = "\n".join(
                body[:1]
                + [
                    l
                    for l in body[1:]
                    if any(w in l for w in ["if ", "raise ", "min(", "max(", "return "])
                ]
            )[:620]
        choices.append(
            (score, f.name, f"# {shared} other callers in module\n" + snippet)
        )
    choices.sort(reverse=True)
    parts = [c[2] for c in choices[:2]]
    for filename in ("docs/versions.rst", "CHANGELOG.md"):
        if (root / filename).exists():
            lines = [
                s.strip()
                for s in (root / filename).read_text().splitlines()
                if re.search(r"\b" + name + r"\b", s) and "http" not in s
            ]
            parts += lines[:2]
    return "\n".join(parts)[:1500], [x[1] for x in choices[:2]]


def properties(name):
    rng = random.Random(71231)
    cases = []

    def add(expr, expected=None):
        cases.append([expr, expected])

    if name in ("ordinal", "apnumber"):
        for x in [
            "0",
            "-1",
            "9",
            "10",
            "1001",
            "float('inf')",
            "float('-inf')",
            "float('nan')",
            "'abc'",
            "None",
        ]:
            add(f"isinstance({name}({x}), str)", True)
        for x in [1, 10, -1]:
            add(f"{name}({x}) == {name}('{x}')", True)
    if name == "parse_int_list":
        for i in range(10):
            a, b = rng.sample(range(1, 15), 2)
            add(
                f"parse_int_list('{a}-{b}') == list(range({min(a, b)},{max(a, b) + 1}))",
                True,
            )
        add("parse_int_list('')")
        add("parse_int_list('3,3,1')")
    if name == "all_equal":
        for a in [[], [1], [1, 1], [1, 2], [2, 4, 6], [0, 1, 0]]:
            add(
                f"all_equal(iter({a}), key=lambda x:x%2) == (len(set(x%2 for x in {a})) <= 1)",
                True,
            )
        add("all_equal(iter([1,2]))", False)
    if name == "sliding_window":
        for i in [1, 2, 4, 7]:
            add(
                f"list(sliding_window(iter(range(5)),{i})) == [tuple(range(x,x+{i})) for x in range({6 - i})]",
                True,
            )
        for i in [0, -1]:
            add(f"list(sliding_window(range(4),{i}))")
    if name == "tail":
        for i in [0, 1, 3, 7]:
            add(
                f"list(tail({i},iter(range(5)))) == list(range(5))[{max(0, 5 - i)}:]",
                True,
            )
    if name == "first_true":
        for v in [[], [0, 0], [0, 1, 2], [-1, 0]]:
            add(
                f"first_true(iter({v}),default=None)==next(filter(bool,{v}),None)", True
            )
    if name == "strip_ansi":
        for v in ["abc", "Ω", "", chr(27) + "[31mX" + chr(27) + "[0m"]:
            add(f"strip_ansi(strip_ansi({v!r}))==strip_ansi({v!r})", True)
    return cases


def choose(messages, bad, helpers, penalty):
    probs = [0.15, 0.55, 0.8 if helpers else 0.58] if bad else [0.8, 0.60, 0.65]
    costs = [0] + [
        200 + math.ceil(sum(len(x["content"]) for x in messages[k]) / 3.5)
        for k in ARMS[1:]
    ]
    loss = {
        a: round(c + (1 - p) * penalty, 2)
        for a, c, p in zip(["REUSE", "PROP", "SEARCH"], costs, probs)
    }
    return dict(action=min(loss, key=loss.get), loss=loss)


def prepare(src, out):
    from aislado import run

    verify(src)
    out.mkdir()
    old = read(ROOT / "memoria.json")
    jobs = {}
    meta = {}
    for idx, (name, k) in enumerate(TASKS.items()):
        sig, doc, imports, tree = extract((src / k / MOD[k]).read_text(), name)
        code = old[name]
        checks = properties(name)
        result = run(src, name, code, checks)
        if not result["data"]:
            raise RuntimeError(result)
        fails = []
        observed = []
        for (expr, want), actual in zip(checks, result["data"], strict=True):
            if want is None:
                observed.append([expr, actual])
            elif repr(want) != actual:
                fails.append([expr, want, actual])
        start = time.monotonic()
        evidence, helpers = research(src / k, name, tree, doc)
        retrieval = time.monotonic() - start
        base = (
            f'Python 3.14. Review and correct this previous implementation. Keep correct behavior and handle edge cases.\n{imports}\n{sig}\n    """{doc}"""\n'
            + textwrap.indent(code, "    ")
        )
        props = f"\nCandidate property checks: {len(checks) - len(observed)}. Discrepancies [expression, hypothesized expected, actual]: {dump(fails[:4])}. Additional observations with unspecified expected result: {dump(observed)}. Treat these as clues, not guaranteed requirements."
        extra = (
            "\nRetrieved public evidence in the same repository. Helpers shown are in scope. Fragments may be partial. Use only when applicable.\n"
            + (evidence or "(none)")
        )
        system = "Return only Python statements inside the function body. No markdown, explanations or docstring. Only standard library imports. Do not import the target package."
        msg = {
            a: [
                dict(role="system", content=system),
                dict(role="user", content=base + suffix),
            ]
            for a, suffix in zip(ARMS, ["", props, props + extra])
        }
        meta[name] = dict(
            helpers=helpers,
            examples=checks,
            outputs=result["data"],
            fails=fails,
            observations=observed,
            probe_s=result["seconds"],
            retrieval_s=retrieval,
            decisions={
                str(p): choose(msg, bool(fails), helpers, p)
                for p in [1000, 5000, 10000]
            },
        )
        for a in ARMS[idx % 3 :] + ARMS[: idx % 3]:
            jobs[name + "-" + a] = msg[a]
    save(out / "planes.json", meta)
    save(out / "mensajes.json", list(jobs.items()))
    save(out / "huellas.json", {n: sha(dump(m)) for n, m in jobs.items()})
    for n, v in meta.items():
        print(n, len(v["fails"]), v["helpers"], v["decisions"]["5000"]["action"])


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), Path(sys.argv[2]))
