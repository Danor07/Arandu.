import sys
from pathlib import Path

from contraste import contrast, replay, separate
from datos import collect, csvout, read
from evaluar import COLS, concepts, evaluate, triage
from informe import report


def main(out):
    out.mkdir()
    m, b, a, c, p = read(out)
    rows = collect(out, m, b)
    csvout(
        out / "matriz.csv",
        [
            dict(lote=r["lote"], id=r["id"], **{k: r["properties"][k] for k in COLS})
            for r in rows
        ],
    )
    s, d = evaluate(out, rows)
    groups = list(concepts(rows))
    csvout(out / "grupos.csv", groups)
    risks = triage(out, m, b)
    costs = replay(out, c, p, a)
    test = out / "desafio"
    test.mkdir()
    new = collect(test, m, b, True)
    changes, pairs, scores = contrast(out, rows, new)
    witnesses = separate(out, m, b, rows, new, pairs)
    report(out, rows, groups, witnesses, s, d, risks, costs, scores)
    print(
        len(rows),
        len(new),
        len(groups),
        len(changes),
        len(pairs),
        sum(v["separados"] for v in pairs),
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
