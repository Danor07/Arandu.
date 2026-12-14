"""Reproduce archived static decisions against the pinned public module."""
import argparse
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from compuertas import decide
from extractor_v2 import coverage as coverage_v2
from obligaciones import coverage as coverage_v3

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path, help="Pinned More Itertools checkout")
    args = parser.parse_args()
    pin = json.loads((HERE / "referencia.json").read_text())
    for line in (HERE / "REGLAS.sha256").read_text().splitlines():
        expected, name = line.split()
        if sha256((HERE / name).read_bytes()).hexdigest() != expected:
            raise SystemExit(f"Reglas modificadas: {name}")
    commit = subprocess.check_output(
        ["git", "-C", str(args.upstream), "rev-parse", "HEAD"], text=True
    ).strip()
    module = (args.upstream / "more_itertools" / "more.py").read_bytes()
    if commit != pin["commit"] or sha256(module).hexdigest() != pin["module_sha256"]:
        raise SystemExit("La revisión o el contenido de More Itertools no coincide.")
    docs = {
        node.name: ast.get_docstring(node) or ""
        for node in ast.parse(module).body
        if isinstance(node, ast.FunctionDef)
    }
    cases = json.loads((HERE / "casos.json").read_text())
    counts = Counter()
    for case in cases:
        prompt = case["prompt"]
        doc = docs[case["symbol"]]
        for version, get_coverage in (("v2", coverage_v2), ("v3", coverage_v3)):
            coverage = get_coverage(prompt, doc, case["symbol"])
            actual = decide(case["audit"], prompt.encode(), "codigo", "python", coverage)
            if actual["state"] != case["expected"][version]:
                raise SystemExit(
                    f"{case['id']} {version}: {actual['state']} "
                    f"(esperado {case['expected'][version]})"
                )
            label = "suficiente" if case["sufficient_by_design"] else "omisión"
            counts[(case["group"], version, label, actual["state"])] += 1
    print(f"{len(cases)} contextos, {sum(counts.values())} decisiones reproducidas.")
    for key, count in sorted(counts.items()):
        print(" · ".join(key), count)


if __name__ == "__main__":
    main()
