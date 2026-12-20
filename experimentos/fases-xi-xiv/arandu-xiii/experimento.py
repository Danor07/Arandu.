import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import mean

from caja import LISTA, QHASH, TEXTO
from reglas import batches, features, fit, prob, schedule, score

ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent / "arandu-xii"
sys.path.insert(0, str(PREV))
from laboratorio import acquire, dump, sha, writecsv


def quix(xs):
    repo = ROOT / "quix"

    def git(*argv):
        return subprocess.check_output(["git", "-C", repo, *argv])

    if git("rev-parse", "HEAD").decode().strip() != QHASH:
        raise RuntimeError("Revisión inesperada")
    with tempfile.TemporaryDirectory() as td:
        for pkg in ["python_programs", "correct_python_programs"]:
            path = Path(td) / pkg
            path.mkdir()
            (path / "__init__.py").touch()
            for func in LISTA + TEXTO:
                (path / (func + ".py")).write_bytes(
                    git("show", QHASH + ":" + pkg + "/" + func + ".py")
                )
        shutil.copy(ROOT / "caja.py", td)
        cmd = [
            "bwrap",
            "--unshare-all",
            "--new-session",
            "--die-with-parent",
            "--dev",
            "/dev",
            "--proc",
            "/proc",
            "--tmpfs",
            "/tmp",
        ]
        for d in ["/usr", "/bin", "/lib", "/lib64"]:
            if os.path.exists(d):
                cmd += ["--ro-bind", d, d]
        cmd += [
            "--ro-bind",
            td,
            "/w",
            "--chdir",
            "/w",
            "--",
            "prlimit",
            "--cpu=35:35",
            "--as=536870912:536870912",
            "--",
            "python3",
            "-BS",
            "caja.py",
        ]
        r = subprocess.run(
            cmd,
            input=json.dumps(xs),
            text=True,
            env={"LANG": "C.UTF-8", "PATH": "/usr/bin:/bin", "PYTHONHASHSEED": "71"},
            capture_output=True,
            timeout=45,
        )
        if r.returncode:
            raise RuntimeError(r.stderr)
        return json.loads(r.stdout)


def kind(f):
    return "texto" if f == "texto" else "lista"


def xy(inputs):
    xs = {f: inputs[kind(f)] for f in ["consulta", "grupos", "texto"]}
    altered = {
        f: [t.casefold() if f == "texto" else sorted(t) for t in v]
        for f, v in xs.items()
    }
    a, b = acquire(xs)
    other = acquire(altered)[1]
    return a, b, other


def compare(a, b, other):
    labels = {}
    for f, items in a.items():
        for name, row in items.items():
            for branch, op in [
                ("version", b[f][name]),
                ("parametro", b[f].get(name + "*")),
                ("entrada", other[f][name]),
            ]:
                if op is not None:
                    labels[f + "/" + name + "/" + branch] = [
                        x != y for x, y in zip(row, op, strict=True)
                    ]
    return labels


def analysis(label, xs, y):
    X = list(map(features, xs))
    cells = []
    for c in X[0]:
        counts = []
        for flag in [True, False]:
            selected = [v for x, v in zip(X, y, strict=True) if x[c] == flag]
            counts.extend(
                [len(selected), sum(selected), mean(selected) if selected else None]
            )
        n, s, p, m, t, q = counts
        cells.append(
            dict(
                caso=label,
                condicion=c,
                n_con=n,
                fallos_con=s,
                tasa_con=p,
                n_sin=m,
                fallos_sin=t,
                tasa_sin=q,
                delta=p - q if n * m else None,
            )
        )
    return dict(
        fallos=sum(y), simple=fit(X, y, 1), matriz=fit(X, y, 2), constante=fit(X, y, 0)
    ), cells


def learn(out):
    out.mkdir()
    sources = [
        PREV / s
        for s in [
            "laboratorio.py",
            "banco.py",
            "resultados/publicas.json",
            "contraste/transformadas.json",
        ]
    ]
    sources += sorted(ROOT.glob("*.py")) + [ROOT / "PROTOCOLO.md"]
    dump(
        out / "previo.json",
        dict(
            quix=QHASH,
            python=sys.version,
            fuentes={str(s.relative_to(ROOT.parent)): sha(s) for s in sources},
        ),
    )
    xs, a, b = json.loads((PREV / "resultados/publicas.json").read_text())
    alt = json.loads((PREV / "contraste/transformadas.json").read_text())
    labels = compare(
        a, b, {f: {k[:-1]: v for k, v in d.items()} for f, d in alt.items()}
    )
    parts = {
        k: batches(k, xs[f]) for k, f in [("lista", "consulta"), ("texto", "texto")]
    }
    assert xs["consulta"] == xs["grupos"]
    fresh = xy({k: p[1] for k, p in parts.items()})
    dump(out / "adquisicion.json", fresh)
    extra = compare(*fresh)
    models = {}
    cells = []
    history = {}
    for l, v in labels.items():
        base, addition, *_ = parts[kind(l.split("/")[0])]
        history[l] = v + extra[l]
        models[l], c = analysis(l, base + addition, history[l])
        cells += c
    dump(out / "modelos.json", models)
    dump(out / "historial.json", history)
    writecsv(out / "matriz.csv", cells)
    wide = defaultdict(dict)
    for r in cells:
        wide[r["caso"]][r["condicion"]] = r["delta"]
    cols = sorted({r["condicion"] for r in cells})
    writecsv(
        out / "incidencia.csv",
        [dict(caso=l, **{k: r.get(k) for k in cols}) for l, r in wide.items()],
    )
    config = {}
    for domain, p in parts.items():
        pool = [(l, r) for l, r in models.items() if kind(l.split("/")[0]) == domain]
        for omit in sorted({l.split("/")[1] for l, _ in pool} | {"externo"}):
            group = [r for l, r in pool if l.split("/")[1] != omit]
            config[domain + "/" + omit] = {
                bank: schedule(xx, group)
                for bank, xx in [("base", p[0]), ("amplio", p[0] + p[2])]
            }
    dump(out / "entradas.json", parts)
    dump(out / "orden.json", config)
    dump(out / "sello.json", {f.name: sha(f) for f in sorted(out.iterdir())})


def verify(out):
    assert all(
        sha(out / k) == v
        for k, v in json.loads((out / "sello.json").read_text()).items()
    )
    assert all(
        sha(ROOT.parent / k) == v
        for k, v in json.loads((out / "previo.json").read_text())["fuentes"].items()
    )


def evaluate(out):
    verify(out)

    def load(key):
        return json.loads((out / (key + ".json")).read_text())

    parts, models, history, order = map(
        load, ("entradas", "modelos", "historial", "orden")
    )
    reserve = xy({k: p[2] + p[3] for k, p in parts.items()})
    dump(out / "evaluacion.json", reserve)
    extra = compare(*reserve)
    rows = []
    pred = []
    avail = []

    def evaluate_case(origin, case, domain, omit, y):
        assert len(y) == 208
        avail.append(
            dict(
                origen=origin,
                caso=case,
                base=sum(y[:16]),
                adicional=sum(y[16:80]),
                reserva=sum(y[80:]),
            )
        )
        for bank, plans in order[domain + "/" + omit].items():
            n = 16 if bank == "base" else 80
            for policy, seq in (plans | {"AZAR": None}).items():
                for budget in (1, 3, 5):
                    hits, cost = score(y[:n], seq, budget)
                    rows.append(
                        dict(
                            origen=origin,
                            caso=case,
                            banco=bank,
                            politica=policy,
                            tope=budget,
                            detectado=hits,
                            consultas=cost,
                        )
                    )

    for l, r in models.items():
        fam, name, change = l.split("/")
        domain = kind(fam)
        target = extra[l][64:]
        X = list(map(features, parts[domain][3]))
        pred.append(
            dict(
                caso=l,
                entrenamiento=r["fallos"],
                reserva=sum(target),
                **{
                    m: mean(
                        (prob(r[m], x) - y) ** 2 for x, y in zip(X, target, strict=True)
                    )
                    for m in ("constante", "simple", "matriz")
                },
            )
        )
        evaluate_case("XII", l, domain, name, history[l][:16] + extra[l])
    responses = quix({k: p[0] + p[2] + p[3] for k, p in parts.items()})
    dump(out / "quix.json", responses)
    for name, trace in responses.items():
        evaluate_case(
            "QuixBugs",
            name,
            "lista" if name in LISTA else "texto",
            "externo",
            [v["difiere"] for v in trace],
        )
    writecsv(out / "prediccion.csv", pred)
    writecsv(out / "resultados.csv", rows)
    writecsv(out / "cobertura.csv", avail)
    groups = defaultdict(list)
    for row in rows:
        groups[row["origen"], row["banco"], row["politica"], row["tope"]].append(row)
    summary = [
        dict(
            origen=o,
            banco=b,
            politica=p,
            tope=h,
            casos=len(rs),
            detectados=sum(v["detectado"] for v in rs),
            consultas=sum(v["consultas"] for v in rs),
        )
        for (o, b, p, h), rs in sorted(groups.items())
    ]
    writecsv(out / "resumen.csv", summary)
    for r in summary:
        if r["tope"] == 3 and r["banco"] == "amplio":
            print(r)


if __name__ == "__main__":
    {"aprender": learn, "evaluar": evaluate}[sys.argv[1]](Path(sys.argv[2]))
