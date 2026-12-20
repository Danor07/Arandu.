import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

from banco import FAMILIAS, PUBLICAS
from selector import POLICIES, paths

ROOT = Path(__file__).resolve().parent
LAB = ROOT.parent
SOURCES = [
    (
        "more_itertools",
        False,
        "arandu-compuerta-more-itertools/upstream",
        "4998a257373f36e91edef7324572ed8df10f39d1",
    ),
    (
        "more_itertools",
        True,
        "arandu-viii/upstream",
        "8c1a6ef241b51ff055e89219f050ccf4f15f37f6",
    ),
    ("boltons", False, "arandu-ix/src/b0", "2adf15c735396b10e5050072babba0c319766726"),
    ("boltons", True, "arandu-ix/src/b1", "4332b35a278d694f30c99881faa61cde695c7a96"),
]


def dump(file, v):
    file.write_text(json.dumps(v, ensure_ascii=False, sort_keys=True) + "\n")


def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def writecsv(file, rows):
    with file.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def acquire(inputs):
    outputs = [{}, {}]
    for pkg, new, repo, commit in SOURCES:

        def git(*args):
            return subprocess.check_output(["git", "-C", LAB / repo, *args])

        if git("rev-parse", "HEAD").decode().strip() != commit:
            raise ValueError(repo)
        with tempfile.TemporaryDirectory() as td:
            for rel in git("ls-files", "--", pkg).decode().splitlines():
                if not rel.endswith(".py") or "tests" in Path(rel).parts:
                    continue
                p = Path(td) / rel
                p.parent.mkdir(exist_ok=True, parents=True)
                p.write_bytes(git("show", commit + ":" + rel))
            shutil.copy(ROOT / "banco.py", td)
            cmd = [
                "bwrap",
                "--die-with-parent",
                "--new-session",
                "--unshare-all",
                "--dev",
                "/dev",
                "--proc",
                "/proc",
                "--tmpfs",
                "/tmp",
            ]
            for root in ("/usr", "/bin", "/lib", "/lib64"):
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
                "--cpu=10:10",
                "--as=536870912:536870912",
                "--",
                "python3",
                "-BS",
                "banco.py",
            ]
            res = subprocess.run(
                cmd,
                env={
                    "LANG": "C.UTF-8",
                    "PATH": "/usr/bin:/bin",
                    "PYTHONHASHSEED": "71",
                },
                input=json.dumps([pkg, new, inputs]),
                text=True,
                capture_output=True,
                timeout=20,
            )
            if res.returncode:
                raise RuntimeError(res.stderr)
            outputs[new].update(json.loads(res.stdout))
    return outputs


def decide(out):
    out.mkdir()
    prior = LAB / "arandu-xi/resultados/matriz.csv"
    with prior.open() as f:
        seen = {r["id"] for r in csv.DictReader(f)}
    for fam, names in FAMILIAS.items():
        mod = "boltons.strutils." if fam == "texto" else "more_itertools.more."
        assert all(mod + n not in seen for n in names)
    assert {k.split(".")[-1] for k in seen}.intersection(
        sum(FAMILIAS.values(), [])
    ) == {"first", "last", "chunked", "windowed"}
    freeze = {
        p.name: sha(p) for p in sorted(ROOT.glob("*.py")) + [ROOT / "PROTOCOLO.md"]
    }
    dump(
        out / "protocolo.json",
        dict(huellas=freeze, xi=sha(prior), fuentes=SOURCES, python=sys.version),
    )
    old, new = acquire(PUBLICAS)
    dump(out / "publicas.json", [PUBLICAS, old, new])
    with (out / "decisiones.jsonl").open("x") as log:
        for fam, xs in PUBLICAS.items():
            for target, answers in new[fam].items():
                for block in (
                    ["cambio"] if target.endswith("*") else ["completa", "retirada"]
                ):
                    pool = {
                        k: v
                        for k, v in old[fam].items()
                        if block != "retirada" or k != target
                    }
                    for policy, maximum in [
                        (p, b) for b in (1, 2, 3) for p in POLICIES
                    ] + [("EXHAUSTIVA", len(xs))]:
                        mass = Fraction()
                        for row in paths(
                            pool, xs, answers.__getitem__, policy, maximum
                        ):
                            mass += Fraction(*row["peso"])
                            print(
                                json.dumps(
                                    dict(
                                        bloque=block,
                                        familia=fam,
                                        tarea=target,
                                        politica=policy,
                                        tope=maximum,
                                        **row,
                                    ),
                                    sort_keys=True,
                                    separators=(",", ":"),
                                ),
                                file=log,
                            )
                        assert mass == 1
    dump(
        out / "congelado.json",
        {
            k: sha(out / k)
            for k in ("publicas.json", "decisiones.jsonl", "protocolo.json")
        },
    )


def compare(old, new):
    matrix = []
    for fam, targets in new.items():
        for t, labels in targets.items():
            for n, answers in old[fam].items():
                bad = [
                    i
                    for i, (a, b) in enumerate(zip(answers, labels, strict=True))
                    if a != b
                ]
                matrix.append((fam, t, n, bad))
    return {(fam, t, n): bad for fam, t, n, bad in matrix}


def grade(out):
    frozen = json.loads((out / "congelado.json").read_text())
    assert all(sha(out / k) == v for k, v in frozen.items())
    hashes = json.loads((out / "protocolo.json").read_text())["huellas"]
    assert all(sha(ROOT / k) == v for k, v in hashes.items())
    from reserva import audit_inputs

    xs = audit_inputs()
    assert all(not any(x in PUBLICAS[f] for x in entries) for f, entries in xs.items())
    o, n = acquire(xs)
    dump(out / "auditoria.json", [xs, o, n])
    hidden = compare(o, n)
    public = compare(*json.loads((out / "publicas.json").read_text())[1:])
    writecsv(
        out / "contratos.csv",
        [
            dict(
                familia=f,
                tarea=t,
                alternativa=k,
                diferencias_publicas=public[f, t, k],
                diferencias_reservadas=hidden[f, t, k],
            )
            for f, t, k in sorted(public)
        ],
    )
    valid = defaultdict(set)
    for (fam, t, k), err in public.items():
        if not err and not hidden[fam, t, k]:
            valid[fam, t].add(k)
    agg = defaultdict(lambda: defaultdict(Fraction))
    with (out / "decisiones.jsonl").open() as log:
        for line in log:
            r = json.loads(line)
            b, f, t, p, budget = [
                r[k] for k in ("bloque", "familia", "tarea", "politica", "tope")
            ]
            selected = r["elegido"]
            w = Fraction(*r["peso"])
            opts = valid[f, t] - ({t} if b == "retirada" else set())
            outcome = (
                "acierto"
                if selected in opts
                else "falso_positivo"
                if selected
                else "falso_negativo"
                if opts
                else "abstencion_correcta"
            )
            a = agg[b, f, t, p, budget]
            a["consultas"] += w * len(r["indices"])
            a[outcome] += w
            a["solo_reserva"] += w * bool(
                selected and selected not in opts and not public[f, t, selected]
            )
            a["disponible"] += w * bool(opts)
    cases = []
    totals = defaultdict(lambda: defaultdict(Fraction))
    fields = [
        "disponible",
        "acierto",
        "falso_positivo",
        "solo_reserva",
        "falso_negativo",
        "abstencion_correcta",
        "consultas",
    ]
    for (b, f, t, p, h), a in sorted(agg.items()):
        assert (
            sum(
                a[k]
                for k in [
                    "acierto",
                    "falso_positivo",
                    "falso_negativo",
                    "abstencion_correcta",
                ]
            )
            == 1
        )
        cases.append(
            dict(
                bloque=b,
                familia=f,
                tarea=t,
                politica=p,
                tope=h,
                **{k: float(a[k]) for k in fields},
            )
        )
        s = totals[b, p, h]
        s["tareas"] += 1
        for k in fields:
            s[k] += a[k]
    report = []
    for (b, p, h), a in sorted(totals.items()):
        row = dict(
            bloque=b,
            politica=p,
            tope=h,
            tareas=int(a["tareas"]),
            **{k: float(a[k]) for k in fields},
        )
        for cost in [5, 20, 100]:
            row["coste_" + str(cost)] = float(
                a["consultas"]
                + 4 * (a["falso_negativo"] + a["abstencion_correcta"])
                + cost * a["falso_positivo"]
            )
        report.append(row)
    writecsv(out / "casos.csv", cases)
    writecsv(out / "resumen.csv", report)
    print(len(cases), "decisiones agregadas")


if __name__ == "__main__":
    {"decidir": decide, "auditar": grade}[sys.argv[1]](Path(sys.argv[2]))
