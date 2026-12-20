import ast
import csv
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAB = ROOT.parent
SOURCES = {
    "V": ("arandu-v/runs/longitudinal", "task", "arm", "operational_s"),
    "VI": ("arandu-vi/runs/piloto", "task", "arm", "operational_s"),
    "VII": ("arandu-vii", "name", "arm", "total_s"),
    "VIII": ("arandu-viii/validado", "symbol", "arm", "marginal_s"),
    "IX": ("arandu-ix", "name", "policy", "target_s"),
    "X": ("arandu-x/dirigida/final", "name", "arm", "inference_s"),
}
REPOS = {
    "more_itertools": (
        "arandu-x/dirigida/src/m",
        "8c1a6ef241b51ff055e89219f050ccf4f15f37f6",
    ),
    "boltons": ("arandu-x/dirigida/src/b", "4332b35a278d694f30c99881faa61cde695c7a96"),
    "toolz": ("arandu-xi/toolz-publico", "07f30a9c75e07a4b7095d0ec93ba4e963504f259"),
}


def csvout(file, rows):
    with file.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def jsonl(file, rows):
    with file.open("x") as f:
        for r in rows:
            print(json.dumps(r, ensure_ascii=False, sort_keys=True), file=f)


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def read(out):
    hashes = {}

    def source(path):
        file = LAB / path
        hashes[path] = digest(file)
        return file.read_text()

    def load(p):
        return list(map(json.loads, source(p).splitlines()))

    archive = []
    for phase, (folder, task, arm, time) in SOURCES.items():
        matrix = {}
        for num, r in enumerate(load(folder + "/resultados.jsonl"), 1):
            t = str(r[task])
            a = r[arm]
            tokens = r.get("tokens", r)
            ok = r.get("correct", r.get("ok")) if r.get("attempted", True) else None
            row = matrix.setdefault(t, {})
            assert a not in row and (ok is None or type(ok) == bool)
            row[a] = "?" if ok is None else ("1" if ok else "-1")
            archive.append(
                dict(
                    fase=phase,
                    linea=num,
                    tarea=t,
                    politica=a,
                    correcta=ok,
                    superadas=r.get("passed"),
                    total=r.get("checks", r.get("tests", r.get("total"))),
                    entrada=tokens.get("input"),
                    salida=tokens.get("output"),
                    tiempo=r.get(time),
                    medida=time,
                    adquisicion_tokens=r.get("train_tokens"),
                    candidato=r.get("chosen"),
                    grupo=r.get("phase", r.get("training", r.get("control"))),
                )
            )
        arms = sorted({k for v in matrix.values() for k in v})
        csvout(
            out / f"politicas-{phase}.csv",
            [
                dict(tarea=t, **{k: v.get(k, "?") for k in arms})
                for t, v in matrix.items()
            ],
        )
    jsonl(out / "historico.jsonl", archive)
    csvout(out / "historico.csv", archive)
    plans = json.loads(source("arandu-x/dirigida/plan/planes.json"))
    cases = {}
    logs = []
    for name, p in plans.items():
        row = cases[name] = {}
        for (expr, expect), got in zip(p["examples"], p["outputs"], strict=True):
            tree = ast.parse(expr, mode="eval")
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and node.id == name:
                    node.id = "F"
            prop = (
                "(" + ast.unparse(tree) + ") == " + repr(expect)
                if expect is not None
                else None
            )
            value = "?" if prop is None else ("1" if got == str(expect) else "-1")
            if prop:
                row[prop] = value
            logs.append(
                dict(
                    nombre=name,
                    expresion=expr,
                    esperado=expect,
                    observado=got,
                    propiedad=prop,
                    valor=value,
                )
            )
        assert sum(v == "-1" for v in row.values()) == len(p["fails"])
    cols = sorted(set().union(*cases.values()))
    csvout(
        out / "propiedades-X.csv",
        [dict(nombre=n, **{p: r.get(p, "?") for p in cols}) for n, r in cases.items()],
    )
    jsonl(out / "observaciones-X.jsonl", logs)
    m = [r for r in load("arandu-viii/historia/historico.jsonl") if not r["reason"]]
    b = load("arandu-x/muestra/nuevas.jsonl")
    (out / "fuentes.json").write_text(
        json.dumps(
            dict(
                insumos=hashes,
                versiones=REPOS,
                metodo={
                    p.name: digest(p)
                    for p in sorted(ROOT.glob("*.py"))
                    + [ROOT / "PROTOCOLO.md", ROOT / "EXTENSION.md"]
                },
            ),
            indent=2,
        )
    )
    return m, b, archive, cases, plans


def collect(out, m, b, desafio=False, ids=None):
    jobs = {
        "more_itertools": {"more_itertools.recipes": [r["name"] for r in m]},
        "boltons": {
            "boltons." + mod: [r["name"] for r in b if r["mod"] == mod]
            for mod in sorted({r["mod"] for r in b})
        },
        "toolz": {"toolz.itertoolz": None},
    }
    if ids is not None:
        for modules in jobs.values():
            for mod in modules:
                modules[mod] = sorted(
                    n.split(".")[-1] for n in ids if n.rsplit(".", 1)[0] == mod
                )
    results = []
    for pkg, (folder, sha) in REPOS.items():
        repo = (LAB / folder).resolve()

        def git(*args):
            return subprocess.check_output(
                ["git", "-C", repo, *args], text=True
            ).strip()

        if git("rev-parse", "HEAD") != sha or git("status", "--porcelain"):
            raise ValueError(folder)
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)
            # Copy only tracked Python modules from the pinned revision.
            for rel in git("ls-files", "--", pkg).splitlines():
                if not rel.endswith(".py") or "tests" in Path(rel).parts:
                    continue
                dest = path / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(
                    subprocess.check_output(
                        ["git", "-C", repo, "show", sha + ":" + rel]
                    )
                )
            shutil.copy(ROOT / "sondas.py", path)
            cmd = [
                "bwrap",
                "--unshare-all",
                "--die-with-parent",
                "--new-session",
                "--dev",
                "/dev",
                "--proc",
                "/proc",
                "--tmpfs",
                "/tmp",
            ]
            for root in ["/usr", "/bin", "/lib", "/lib64"]:
                if os.path.exists(root):
                    cmd += ["--ro-bind", root, root]
            cmd += [
                "--ro-bind",
                td,
                "/w",
                "--chdir",
                "/w",
                "--",
                "prlimit",
                "--cpu=8:8",
                "--as=536870912:536870912",
                "--",
                "python3",
                "-BS",
                "sondas.py",
            ]
            run = subprocess.run(
                cmd,
                input=json.dumps([jobs[pkg], desafio]),
                text=True,
                env={
                    "PATH": "/usr/bin:/bin",
                    "LANG": "C.UTF-8",
                    "PYTHONHASHSEED": "71",
                },
                capture_output=True,
                timeout=20,
            )
            if run.returncode:
                raise RuntimeError(run.stderr)
            group = json.loads(run.stdout)
            for mod, names in jobs[pkg].items():
                if names is None:
                    continue
                for name in sorted(
                    set(names) - {r["name"] for r in group if r["module"] == mod}
                ):
                    group.append(
                        dict(module=mod, name=name, reason="sin definición directa")
                    )
            results += group
    for r in results:
        r["id"] = r["module"] + "." + r["name"]
        r["lote"] = "externo" if r["module"].startswith("toolz.") else "desarrollo"
    jsonl(out / "trazas.jsonl", results)
    if desafio == "testigos":
        return results
    csvout(
        out / "exclusiones.csv",
        [dict(id=r["id"], motivo=r["reason"]) for r in results if "reason" in r],
    )
    return [r for r in results if "properties" in r]
