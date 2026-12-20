import ast
import json
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

from piloto import MOD, TASKS, dump

PROBE = """import sys,importlib,json
m=importlib.import_module(sys.argv[1])
def probe(expr):
    try:return repr(eval(expr,dict(vars(m))))[:200]
    except Exception as exc:return '!'+type(exc).__name__
print('DATA '+json.dumps([probe(e) for e,_ in json.loads(sys.argv[2])]))
"""
MORE = """import sys,json,unittest
class Result(unittest.TextTestResult):
    passed=0
    def addSuccess(self,t):
        self.passed+=1
        super().addSuccess(t)
suite=unittest.defaultTestLoader.loadTestsFromName('tests.test_recipes.'+''.join(s.capitalize() for s in sys.argv[1].split('_'))+'Tests')
r=unittest.TextTestRunner(resultclass=Result).run(suite)
print('DATA '+json.dumps([r.passed,r.testsRun-len(r.skipped)]))
sys.exit(int(not r.wasSuccessful()))
"""
PYTEST = """import sys,json
sys.path.append('/deps')
import pytest
class Report:
    def __init__(self):self.passed=set();self.failed=set()
    def pytest_runtest_logreport(self,report):
        r=report
        if r.failed:self.failed.add(r.nodeid)
        elif r.when=='call' and r.passed:self.passed.add(r.nodeid)
r=Report()
rc=pytest.main(['-q','-p','no:cacheprovider','--tb=short','-k','test_'+sys.argv[1],'test_public.py'],plugins=[r])
print('DATA '+json.dumps([len(r.passed-r.failed),len(r.passed|r.failed)]))
sys.exit(int(rc))
"""


def replace(text, name, body):
    fn = next(
        x
        for x in ast.parse(text).body
        if isinstance(x, ast.FunctionDef) and x.name == name
    )
    lines = text.splitlines(True)
    return (
        "".join(lines[: fn.body[0].end_lineno])
        + textwrap.indent(body or "raise NotImplementedError", "    ")
        + "\n"
        + "".join(lines[fn.end_lineno :])
    )


def run(src, name, body, checks=None):
    k = TASKS[name]
    file = src / k / MOD[k]
    package = file.parent.name
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as td:
        w = Path(td)
        dest = w / package
        shutil.copytree(file.parent, dest, ignore=shutil.ignore_patterns("__pycache__"))
        if body is not None:
            (dest / file.name).write_text(replace(file.read_text(), name, body))
        if k == "h":
            (dest / "_version.py").write_text('__version__="4.14.0"\n')
        cmd = [
            "bwrap",
            "--die-with-parent",
            "--new-session",
            "--unshare-all",
            "--proc",
            "/proc",
            "--dev",
            "/dev",
            "--tmpfs",
            "/tmp",
            "--ro-bind",
            td,
            "/w",
            "--chdir",
            "/w",
        ]
        for p in ["/usr", "/bin", "/lib", "/lib64"]:
            if Path(p).exists():
                cmd += ["--ro-bind", p, p]
        if checks is not None:
            args = [PROBE, package + "." + file.stem, dump(checks)]
        elif k == "m":
            (w / "tests").mkdir()
            (w / "tests/__init__.py").touch()
            shutil.copyfile(
                src / k / "tests/test_recipes.py", w / "tests/test_recipes.py"
            )
            args = [MORE, name]
        else:
            shutil.copyfile(
                src / k / "tests" / ("test_" + file.name), w / "test_public.py"
            )
            deps = (
                Path(sys.prefix)
                / "lib"
                / f"python{sys.version_info.major}.{sys.version_info.minor}"
                / "site-packages"
            )
            if not (deps / "pytest").is_dir():
                raise ValueError("Se requiere pytest en un entorno virtual")
            cmd += ["--ro-bind", str(deps), "/deps"]
            args = [PYTEST, name]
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
        with tempfile.TemporaryFile() as log:
            try:
                rc = subprocess.run(
                    cmd,
                    stdout=log,
                    stderr=log,
                    timeout=9,
                    check=False,
                    env={
                        "PATH": "/usr/bin:/bin",
                        "LANG": "C.UTF-8",
                        "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                        "PYTHONHASHSEED": "71",
                    },
                ).returncode
            except subprocess.TimeoutExpired:
                rc = 124
            log.seek(0)
            text = log.read(262144).decode(errors="replace")
    if "bwrap:" in text:
        raise RuntimeError(text)
    data = next(
        (
            json.loads(l[5:])
            for l in reversed(text.splitlines())
            if l.startswith("DATA ")
        ),
        None,
    )
    return dict(
        data=data,
        rc=rc,
        seconds=time.monotonic() - start,
        log=text if rc or not data else "",
    )
