"""Diagnóstico posterior. Solo compara sondeos previos, sin leer calificaciones."""

import sys
from pathlib import Path

from aislado import run
from piloto import TASKS, read, save, verify


def preservar(src, plan, out):
    verify(src)
    plans = read(plan / "planes.json")
    code = read(out / "candidatos.json")
    result = {}
    for n in TASKS:
        p = plans[n]
        checks = p["examples"]
        for arm, (body, syntax) in code[n].items():
            if arm == "REUSE":
                continue
            r = run(src, n, body, checks)
            vals = r["data"] or [None] * len(checks)
            broken = [
                expr
                for (expr, want), old, new in zip(
                    checks, p["outputs"], vals, strict=True
                )
                if want is not None and old == repr(want) and new != old
            ]
            result[n + "-" + arm] = dict(
                reject=not syntax or bool(broken) or not r["data"],
                broken=broken,
                seconds=r["seconds"],
            )
    save(out / "preservar.json", result)


if __name__ == "__main__":
    preservar(*map(Path, sys.argv[1:]))
