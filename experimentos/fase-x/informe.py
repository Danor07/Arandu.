import json
import sys
from pathlib import Path

from piloto import ARMS, CONTROLS, ROOT, TASKS, read


def items(p):
    return [json.loads(l) for l in p.read_text().splitlines()]


def stable(rows):
    return [{k: v for k, v in r.items() if not k.endswith("_s")} for r in rows]


def compare(out, plan):
    if {n: p["decisions"] for n, p in read(plan / "planes.json").items()} != read(
        ROOT / "decisiones.json"
    ):
        raise ValueError("Rutas distintas")
    for f in ["resultados.jsonl", "economia.jsonl"]:
        if stable(items(out / f)) != stable(items(ROOT / f)):
            raise ValueError(f)
    for k, v in read(ROOT / "preservar.json").items():
        other = read(out / "preservar.json")[k]
        assert (v["reject"], v["broken"]) == (other["reject"], other["broken"])


def report(out):
    by = {(r["name"], r["arm"]): r for r in items(out / "resultados.jsonl")}
    econ = items(out / "economia.jsonl")
    check = read(out / "preservar.json")
    lines = [
        "# Resultados de la investigación dirigida",
        "",
        "| Política | Recuperadas / 5 | Controles correctos / 3 | Pruebas / 54 | Entrada | Salida | Tokens | Inferencia (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    def add(label, g):
        assert len(g) == 8 and len({r["name"] for r in g}) == 8

        def total(k):
            return sum(r[k] for r in g)

        score = sum(r["correct"] for r in g if not r["control"])
        lines.append(
            f"| {label} | {score} | {total('correct') - score} | {total('passed')} | {total('input')} | {total('output')} | {total('input') + total('output')} | {total('inference_s'):.2f} |"
        )

    for arm in ["REUSE", *ARMS]:
        add(arm, [by[n, arm] for n in TASKS])
    for penalty in [1000, 5000, 10000]:
        add("ECON " + str(penalty), [r for r in econ if r["penalty"] == penalty])
    lines += [
        "",
        "## Diagnósticos posteriores",
        "",
        "Se conservan los costes de las llamadas descartadas. La protección restaura la memoria original al detectar sintaxis inválida o pérdida de una propiedad previamente superada. GUARD introduce la guarda compartida solo cuando existe y conserva la memoria en las demás funciones.",
        "",
        "| Política | Recuperadas / 5 | Controles correctos / 3 | Pruebas / 54 | Entrada | Salida | Tokens | Inferencia (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for a in ARMS:
        group = []
        for n in TASKS:
            r = by[n, a].copy()
            if check[n + "-" + a]["reject"]:
                for field in ["passed", "correct"]:
                    r[field] = by[n, "REUSE"][field]
            group.append(r)
        add(a + " protegida", group)
    add("GUARD", [by.get((n, "GUARD"), by[n, "REUSE"]) for n in TASKS])
    lines += [
        "",
        "## Pruebas por función",
        "",
        "| Función | Reúso | Reintento | Propiedades | Investigación | Guarda | ECON 5000 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for n in TASKS:
        cells = [
            f"{by[n, a]['passed']}/{by[n, a]['total']}" if (n, a) in by else "—"
            for a in ["REUSE", *ARMS, "GUARD"]
        ]
        econ_arm = next(
            r["arm"] for r in econ if r["name"] == n and r["penalty"] == 5000
        )
        lines.append(
            "| "
            + n
            + (" (control)" if n in CONTROLS else "")
            + " | "
            + " | ".join(cells + [econ_arm])
            + " |"
        )
    lines += [
        "",
        "Los tokens son de llamadas marginales. Se excluyen adquisición histórica, carga, sondeos, recuperación y evaluación. Los tiempos de inferencia proceden de las respuestas congeladas. El coste en segundos de los sondeos y la extracción para ECON se desglosa en economia.csv. Los correctores cuentan métodos unittest o casos pytest según proyecto. Una función completa requiere que pase toda su suite. Una propuesta sin código compilable recibe cero pruebas aprobadas.",
    ]
    (out / "INFORME.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    out = Path(sys.argv[1])
    if len(sys.argv) > 2:
        compare(out, Path(sys.argv[2]))
    report(out)
