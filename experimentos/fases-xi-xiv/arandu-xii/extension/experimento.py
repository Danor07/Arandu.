import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aislar import acquire as variants

from banco import PUBLICAS
from laboratorio import acquire, compare, dump, sha, writecsv
from selector import choose, paths, separation


def normalize(xs):
    return {
        f: [x.casefold() if isinstance(x, str) else sorted(x) for x in items]
        for f, items in xs.items()
    }


def added(xs):
    dest = acquire(normalize(xs))[1]
    return {
        f: {n + "!": v for n, v in names.items() if not n.endswith("*")}
        for f, names in dest.items()
    }


def masks(row, mutants):
    return {
        tuple(i for i, (a, b) in enumerate(zip(row, v, strict=True)) if a != b)
        for v in mutants.values()
        if v != row
    }


def pick(pool, remaining, used, xs, mutants, mode):
    k = next(iter(remaining))
    old = pool[k]
    unseen = sorted(m for m in masks(old, mutants[k]) if set(m).isdisjoint(used))

    def key(i):
        weight = sum((1 / len(m) if mode == "REFUTA" else 1) for m in unseen if i in m)
        return (
            weight,
            all(old[i] != old[j] for j in used),
            separation(pool, i),
            -len(xs[i]),
            -i,
        )

    return max((i for i in range(len(xs)) if i not in used), key=key)


def route(pool, xs, ask, mutants, mode):
    current = pool
    used = []
    while current and len(used) < 3:
        confirming = len(current) == 1
        if confirming and mode != "CONFIRMA":
            i = pick(pool, current, used, xs, mutants, mode)
        else:
            i = choose("CONFIRMA", pool, current, xs, used)
        val = ask(i)
        used.append(i)
        current = {n: v for n, v in current.items() if v[i] == val}
        if confirming:
            return used, next(iter(current), None)
    return used, None


def run(out, baseline):
    out.mkdir()
    frozen = json.loads((baseline / "congelado.json").read_text())
    assert all(sha(baseline / k) == v for k, v in frozen.items())
    dump(
        out / "previo.json",
        {
            p.name: sha(p)
            for p in Path(__file__).parent.iterdir()
            if p.suffix in (".md", ".py")
        },
    )
    xs, old, new = json.loads((baseline / "publicas.json").read_text())
    assert xs == PUBLICAS
    extra = added(xs)
    mutants = variants(xs)
    dump(out / "variantes.json", mutants)
    dump(out / "transformadas.json", extra)
    records = []
    for f, inputs in xs.items():
        for t, target in (new[f] | extra[f]).items():
            for block in (
                ["previo"]
                if t.endswith("!")
                else ["cambio"]
                if t.endswith("*")
                else ["completa", "retirada"]
            ):
                pool = {
                    k: v for k, v in old[f].items() if block != "retirada" or k != t
                }
                for mode in ["CONFIRMA", "SIN_PESO", "REFUTA"]:
                    used, k = route(pool, inputs, target.__getitem__, mutants[f], mode)
                    if mode == "CONFIRMA":
                        (original,) = paths(pool, inputs, target.__getitem__, mode, 3)
                        assert (used, k) == (original["indices"], original["elegido"])
                    records.append(
                        dict(
                            bloque=block,
                            familia=f,
                            tarea=t,
                            politica=mode,
                            indices=used,
                            elegido=k,
                            consultas=len(used),
                        )
                    )
    dump(out / "decisiones.json", records)
    dump(out / "cierre.json", {p.name: sha(p) for p in out.glob("*.json")})
    grade(out, records, old, new, extra)


def grade(out, records, old, new, extra):
    from ocultas import reservadas

    assert all(
        sha(out / k) == v
        for k, v in json.loads((out / "cierre.json").read_text()).items()
    )
    xs = reservadas()
    o, n = acquire(xs)
    ex = added(xs)
    dump(out / "reserva.json", [xs, o, n, ex])
    pub = compare(old, {f: new[f] | extra[f] for f in old})
    audit = compare(o, {f: n[f] | ex[f] for f in o})
    summary = {}
    for r in records:
        b, f, t, p, k = [
            r[key] for key in ("bloque", "familia", "tarea", "politica", "elegido")
        ]
        good = [
            m
            for m in old[f]
            if not (b == "retirada" and t == m)
            and not pub[f, t, m]
            and not audit[f, t, m]
        ]
        result = (
            "acierto"
            if k in good
            else "falso_positivo"
            if k
            else "falso_negativo"
            if good
            else "abstencion_correcta"
        )
        r.update(validas=good, resultado=result)
        row = summary.setdefault(
            (b, p),
            dict(
                bloque=b,
                politica=p,
                acierto=0,
                falso_positivo=0,
                falso_negativo=0,
                abstencion_correcta=0,
                consultas=0,
            ),
        )
        row[result] += 1
        row["consultas"] += r["consultas"]
    writecsv(out / "casos.csv", records)
    writecsv(out / "resumen.csv", list(summary.values()))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
