"""Generación de sondeos y ejecución en copias efímeras."""

import ast
import doctest
import json
import random
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

from base import MODULE, dump, info, module, package


def ejemplos(src, k, n):
    return {
        e.source.strip(): e.want.strip()
        for e in doctest.DocTestParser().get_examples(info(src, k, n)["doc"])
    }


def proponer(doc, n, seed):
    rng = random.Random(seed)
    cases = set()
    for text in doc:
        call = ast.parse(text, mode="eval").body
        if (
            not isinstance(call, ast.Call)
            or not isinstance(call.func, ast.Name)
            or call.func.id != n
        ):
            continue
        try:
            x = ast.literal_eval(call.args[0])
        except ValueError:
            continue
        vals = []
        if type(x) in (float, int):
            vals = [-x, 0, 1, -1, x - 1, x + 1, str(x)]
            for _ in range(8):
                v = rng.randint(-99999, 99999)
                vals.extend([v, str(v), v / 100])
        if type(x) == list:
            vals = [[], x[::-1], x + x, x[:1]]
            for _ in range(30):
                vals.append([rng.randint(1, 15) for _ in range(rng.randint(2, 12))])
        if type(x) == str:
            vals = ["", x.upper(), x[::-1], x + x, " " + x + " ", x.encode(), x[:1]]
            for _ in range(30):
                j = rng.randrange(len(x) + 1)
                vals.append(x[:j] + rng.choice("012A é-.,") + x[j + 1 :])
        for v in vals:
            call.args[0] = (
                ast.Constant(v)
                if type(v) != list
                else ast.parse(repr(v), mode="eval").body
            )
            cases.add(ast.unparse(call))
    return sorted(cases - {ast.unparse(ast.parse(t, mode="eval").body) for t in doc})


def inyectar(src, n, body):
    if body is None:
        return src
    f = next(
        f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef) and f.name == n
    )
    lines = src.splitlines(True)
    return (
        "".join(lines[: f.body[0].end_lineno])
        + textwrap.indent(body or "raise NotImplementedError", "    ")
        + "\n"
        + "".join(lines[f.end_lineno :])
    )


RUN = """import sys,json,importlib
m=importlib.import_module(sys.argv[1])
def probe(expr):
    try:return repr(eval(expr,dict(vars(m))))
    except Exception as exc:return '!'+type(exc).__name__
print('DATA '+json.dumps([probe(s) for s in json.loads(sys.argv[2])]))
"""
TEST = """import sys,json
sys.path.append('/deps')
import pytest
class Report:
    def __init__(self):self.passed=[];self.failed=[];self.skipped=[]
    def pytest_runtest_logreport(self,report):
        if report.failed:self.failed.append(report.nodeid)
        elif report.skipped:self.skipped.append(report.nodeid)
        elif report.when=='call':self.passed.append(report.nodeid)
r=Report()
status=pytest.main(['-q','-p','no:cacheprovider','--tb=short','-k','test_'+sys.argv[1],'test_public.py'],plugins=[r])
print('DATA '+json.dumps(vars(r)))
sys.exit(int(status))
"""


def ejecutar(src, k, n, body, expr=None):
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        package_dir = package(src, k)
        target = work / package_dir.name
        shutil.copytree(
            package_dir, target, ignore=shutil.ignore_patterns("__pycache__")
        )
        path = target / module(k)
        path.write_text(inyectar(path.read_text(), n, body))
        if k == "h0":
            meta = work / "humanize-4.6.0.dist-info"
            meta.mkdir()
            (meta / "METADATA").write_text("Name: humanize\nVersion: 4.6.0\n")
        if k == "h1":
            (target / "_version.py").write_text('__version__="4.14.0"\n')
        cmd = [
            "bwrap",
            "--die-with-parent",
            "--unshare-all",
            "--new-session",
            "--dev",
            "/dev",
            "--proc",
            "/proc",
            "--tmpfs",
            "/tmp",
            "--ro-bind",
            temp,
            "/w",
            "--chdir",
            "/w",
        ]
        for p in ["/usr", "/bin", "/lib", "/lib64"]:
            if Path(p).exists():
                cmd += ["--ro-bind", p, p]
        if expr is None:
            shutil.copyfile(
                src / k / "tests" / ("test_" + module(k)), work / "test_public.py"
            )
            deps = (
                Path(sys.prefix)
                / "lib"
                / f"python{sys.version_info.major}.{sys.version_info.minor}"
                / "site-packages"
            )
            if not (deps / "pytest").is_dir():
                raise ValueError("Ejecutar desde el entorno temporal con pytest")
            cmd += ["--ro-bind", str(deps), "/deps"]
            args = [TEST, n]
        else:
            args = [RUN, MODULE[k[0]], dump(expr)]
        cmd += [
            "--",
            "prlimit",
            "--cpu=5:5",
            "--as=536870912:536870912",
            "--fsize=262144:262144",
            "--",
            "python3",
            "-BS",
            "-c",
            *args,
        ]
        with tempfile.TemporaryFile() as f:
            try:
                rc = subprocess.run(
                    cmd,
                    check=False,
                    env={
                        "PATH": "/usr/bin:/bin",
                        "LANG": "C.UTF-8",
                        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                        "PYTHONHASHSEED": "71",
                    },
                    stdout=f,
                    stderr=f,
                    timeout=9,
                ).returncode
            except subprocess.TimeoutExpired:
                rc = 124
            f.seek(0)
            log = f.read(262144).decode(errors="replace")
    if "bwrap:" in log:
        raise RuntimeError(log)
    data = next(
        (
            json.loads(l[5:])
            for l in reversed(log.splitlines())
            if l.startswith("DATA ")
        ),
        None,
    )
    return {
        "data": data,
        "rc": rc,
        "log": log if data is None or rc else "",
        "seconds": time.monotonic() - start,
    }


def generar(src, k, n, seed, exclude=()):
    docs = ejemplos(src, k, n)
    cases = [x for x in proponer(docs, n, seed) if x not in exclude]
    random.Random(seed).shuffle(cases)
    out = ejecutar(src, k, n, None, cases)
    if not out["data"]:
        raise RuntimeError(out)
    usable = [
        (x, y) for x, y in zip(cases, out["data"], strict=True) if not y.startswith("!")
    ]
    return dict(usable[:24]), out["seconds"]


def validar(src, k, n, code, checks):
    out = ejecutar(src, k, n, code, list(checks))
    actual = out["data"]
    if not actual:
        return {
            "ok": False,
            "errors": [{"execution": "invalid or incomplete body"}],
            "seconds": out["seconds"],
            "count": 0,
        }
    errors = [
        {"call": x, "want": checks[x], "got": y}
        for x, y in zip(checks, actual, strict=True)
        if y != checks[x]
    ]
    return {
        "ok": not errors and bool(checks),
        "errors": errors,
        "count": len(checks),
        "seconds": out["seconds"],
    }
