"""Reproducción con propuestas congeladas. Requiere Linux y Bubblewrap."""

import argparse
import ast
import csv
import json
import re
import shutil
import subprocess
import tempfile
import textwrap
import time
from pathlib import Path

from comun import (
    COMMITS,
    MOD,
    NOMBRES,
    contrato,
    cuerpo,
    guardar,
    huella,
    leer,
    mensaje,
    verificar,
)

PUBLICO = """import sys,doctest
import more_itertools.recipes as r
f=getattr(r,sys.argv[1])
t=doctest.DocTestParser().get_doctest(f.__doc__,vars(r),f.__name__,'recipes.py',0)
res=doctest.DocTestRunner().run(t)
print('PUBLICO',res.attempted,res.failed)
sys.exit(int(res.failed>0 or not res.attempted))
"""
PRIVADO = """import unittest,sys,random
random.seed(71)
s=unittest.defaultTestLoader.loadTestsFromName('tests.test_recipes.'+sys.argv[1])
class Contador(unittest.TextTestResult):
    passed=0
    def addSuccess(self,test):
        super().addSuccess(test)
        self.passed+=1
r=unittest.TextTestRunner(resultclass=Contador).run(s)
print('SUITE',r.testsRun,r.testsRun-r.passed-len(r.skipped),len(r.skipped))
sys.exit(int(not r.wasSuccessful() or r.testsRun==len(r.skipped)))
"""


def insertar(src, n, body):
    if body is None:
        return src
    fn = next(
        f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef) and f.name == n
    )
    lines = src.splitlines(True)
    return (
        "".join(lines[: fn.body[0].end_lineno])
        + textwrap.indent(body or "raise NotImplementedError", "    ")
        + "\n"
        + "".join(lines[fn.end_lineno :])
    )


def validar(repo, n, body, publico=True, suite=None):
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as d:
        w = Path(d)
        shutil.copytree(
            repo / "more_itertools",
            w / "more_itertools",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        (w / MOD).write_text(insertar((repo / MOD).read_text(), n, body))
        arg = n
        if not publico:
            (w / "tests").mkdir()
            (w / "tests/__init__.py").touch()
            shutil.copyfile(repo / "tests/test_recipes.py", w / "tests/test_recipes.py")
            arg = suite or "".join(s.capitalize() for s in n.split("_")) + "Tests"
        cmd = [
            "bwrap",
            "--unshare-all",
            "--die-with-parent",
            "--new-session",
            "--proc",
            "/proc",
            "--dev",
            "/dev",
            "--tmpfs",
            "/tmp",
            "--ro-bind",
            d,
            "/work",
            "--chdir",
            "/work",
        ]
        for p in ("/usr", "/bin", "/lib", "/lib64"):
            if Path(p).exists():
                cmd += ["--ro-bind", p, p]
        cmd += [
            "--",
            "prlimit",
            "--cpu=3:3",
            "--as=402653184:402653184",
            "--fsize=131072:131072",
            "--",
            "python3",
            "-BS",
            "-c",
            PUBLICO if publico else PRIVADO,
            arg,
        ]
        with tempfile.TemporaryFile() as log:
            try:
                rc = subprocess.run(
                    cmd,
                    env={
                        "PATH": "/usr/bin:/bin",
                        "LANG": "C.UTF-8",
                        "PYTHONHASHSEED": "71",
                    },
                    stdout=log,
                    stderr=log,
                    timeout=7,
                ).returncode
            except subprocess.TimeoutExpired:
                rc = 124
            log.seek(0)
            raw = log.read(131072).decode(errors="replace")
    if "bwrap:" in raw:
        raise RuntimeError(raw)
    mark = "PUBLICO" if publico else "SUITE"
    m = re.search(r"^" + mark + r" (\d+) (\d+)(?: (\d+))?$", raw, re.M)
    total, bad, skip = map(int, (v or 0 for v in m.groups())) if m else (0, 0, 0)
    assert 0 <= bad + skip <= total
    return dict(
        ok=rc == 0 and bool(m),
        total=total,
        passed=total - bad - skip,
        skipped=skip,
        seconds=time.monotonic() - start,
        rc=rc,
        log=raw,
    )


def tabla(out, rows):
    out.with_suffix(".jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    )
    with out.with_suffix(".csv").open("w") as file:
        w = csv.DictWriter(file, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def evaluar(repos, datos, out):
    for i, r in enumerate(repos):
        verificar(r, i)
    out.mkdir()
    pub = {}
    bodies = {}
    plans = []
    lib = out / "biblioteca"
    lib.mkdir()

    def publicar(i, n, body):
        path = lib / f"{i}-{n}-{huella(body)}.json"
        guardar(
            path,
            dict(
                symbol=n,
                commit=COMMITS[i],
                body=body,
                signature=contrato(repos[i], n)[0],
            ),
        )

    for i, r in enumerate(repos):
        for n in NOMBRES:
            k = f"{i}-{n}"
            row = datos[k]
            assert row["prompt"] == huella(str(mensaje(r, n)))
            bodies[k] = cuerpo(row["answer"], n)
            pub[k] = validar(r, n, bodies[k])
            if pub[k]["ok"]:
                publicar(i, n, bodies[k])
    for n in NOMBRES:
        old = "0-" + n
        new = "1-" + n
        a, b = (contrato(r, n) for r in repos)
        prior = pub[old]["ok"]
        same = a[:2] == b[:2]
        check = "replay-" + n
        if prior and a[0] == b[0]:
            pub[check] = validar(repos[1], n, bodies[old])
        for arm in ("FRESH", "BLIND", "STRICT", "CHECKED"):
            audit = check in pub and (arm == "CHECKED" or arm == "STRICT" and same)
            reuse = prior and (arm == "BLIND" or audit and pub[check]["ok"])
            chosen = old if reuse else new
            cost = datos[old]["seconds"] + pub[old]["seconds"]
            maintenance = pub[check]["seconds"] if audit else 0
            marginal = maintenance + (
                0 if reuse else datos[new]["seconds"] + pub[new]["seconds"]
            )
            plans.append(
                dict(
                    symbol=n,
                    arm=arm,
                    stable=same,
                    acquired=prior,
                    reuse=reuse,
                    chosen=chosen,
                    signature_changed=a[0] != b[0],
                    public_ok=pub[chosen]["ok"]
                    if not audit or not reuse
                    else pub[check]["ok"],
                    maintenance_s=maintenance,
                    acquisition_s=cost if arm != "FRESH" else 0,
                    marginal_s=marginal,
                    input=0 if reuse else datos[new]["tokens"]["input"],
                    output=0 if reuse else datos[new]["tokens"]["output"],
                )
            )
    guardar(out / "publicas.json", pub)
    guardar(out / "decisiones.json", plans)
    # El evaluador entra solo después de congelar todas las políticas.
    scores = {}
    for i, r in enumerate(repos):
        for n in NOMBRES:
            k = f"{i}-{n}"
            ref = validar(r, n, None, False)
            mask = validar(r, n, "raise NotImplementedError", False)
            if not ref["ok"] or mask["ok"] or ref["total"] != mask["total"]:
                raise RuntimeError((k, ref, mask))
            scores[k] = dict(
                original=ref, mask=mask, fresh=validar(r, n, bodies[k], False)
            )
            if i and pub["0-" + n]["ok"]:
                scores[k]["old"] = validar(r, n, bodies["0-" + n], False)
    guardar(out / "evaluacion.json", scores)
    for p in plans:
        s = scores["1-" + p["symbol"]]
        result = s["old" if p["reuse"] else "fresh"]
        p.update(
            ok=result["ok"],
            passed=result["passed"],
            tests=s["original"]["total"] - s["original"]["skipped"],
            regression=s["fresh"]["ok"] and not result["ok"],
            rescue=not s["fresh"]["ok"] and result["ok"],
            grade_s=result["seconds"],
        )
    tabla(out / "resultados", plans)
    return plans


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    for k in ("old", "new", "datos", "out"):
        parser.add_argument(k, type=Path)
    a = parser.parse_args()
    for p in evaluar([a.old, a.new], leer(a.datos), a.out):
        print(p["symbol"], p["arm"], p["reuse"], p["passed"], p["tests"])
