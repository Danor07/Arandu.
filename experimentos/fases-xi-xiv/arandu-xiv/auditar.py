"""Calificar solo decisiones selladas. No modifica respuestas ni políticas."""

import sys
import csv
import json
import math
from casos import ROOT, LAB, JOBS, public, check, digest, put, v, tasks, sha
from decidir import ARMS


def write(file, rows):
    with file.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def reserve(j, bank):
    used = {
        v.dumps(x)
        for a in [*public(j).values(), bank[j.operation]["entradas"]]
        for x in a
    }
    samples = []

    def add(x):
        key = v.dumps(x)
        if key not in used:
            samples.append(x)
            used.add(key)

    for x in tasks.make_cases(j.task, 144290, 18, False):
        add(x)
        if len(samples) == 12:
            break
    for i in range(12):
        n = 91100 + j.id * 100 + i
        a, b = "z" + str(n), "A" + str(n)
        if j.operation == "interval":
            x = [[n + 8, n + 11], [n, n], [n + 1, n + 3], [n + 2, n + 5]]
        elif j.operation == "balance":
            x = [[a, 4], [a.upper(), -2], [b, 57 + i], [b, -1]]
        elif j.operation == "window":
            x = [[-i - 1, n, -n, n + 3, -4], i % 5 + 1]
        elif j.operation == "compose":
            x = [
                [a, 4, n, n + 2],
                [a, i - 4, n + 1, n + 3],
                [b, -1, n + 5, n + 6],
                [a, 2, n + 7, n + 8],
            ]
        elif j.operation == "rank":
            x = [[a, i], [b, i], ["B" + str(n), i + 1], ["a" + str(n), i + 1]]
            x[1][0] = "Z" + str(n + 1)
        elif j.operation == "graph":
            x = [[[n, -n], [-n, n + 1], [n + 1, n + 2], [n + 3, n]], n, n + 2]
        add(x)
    assert len(samples) == 24
    return samples


def validate(out):
    for k, h in v.load(out / "sello.json").items():
        if digest(out / k) != h:
            raise ValueError(k)
    for k, h in v.load(out / "fuentes.json").items():
        if digest(LAB / k) != h:
            raise ValueError(k)
    return v.load(out / "decisiones.json")


def audit(out, profile, target):
    rows = validate(out)
    assert len(rows) == 75 and len({(r["tarea"], r["brazo"]) for r in rows}) == 75
    bank = v.load(profile / "matrices.json")
    evidence = v.load(out / "evidencia.json")
    target.mkdir()
    corpus = {str(j.id): reserve(j, bank) for j in JOBS}
    put(target / "reservados.json", corpus)
    traces = {}
    for j in JOBS:
        cases = corpus[str(j.id)]

        def evaluate(code):
            key = str(j.id) + "-" + (sha(code) if code else "sin_entrega")
            if key not in traces:
                result = check(j, code, cases)
                border = check(j, code, [[[], 0]]) if j.extra == "empty" else None
                traces[key] = dict(
                    reservado=result,
                    borde_publico=border,
                    valido=result["ok"] and (border is None or border["ok"]),
                )
            return traces[key]

        direct = evidence[j.id - 1]["previo"]
        before = evaluate(direct) if direct else None
        for r in rows:
            if r["tarea"] != j.id:
                continue
            code = r.pop("code")
            current = evaluate(code)
            r.update(
                sha256=sha(code) if code else None,
                correcta=current["valido"],
                reserva_ok=current["reservado"]["ok"],
                pruebas=current["reservado"]["passed"],
                total_pruebas=len(cases),
                borde_ok=current["borde_publico"]["ok"]
                if current["borde_publico"]
                else None,
                directa_ok=before["valido"] if before else None,
                revision_evitable=bool(r["revision"] and before["valido"]),
                rescate=bool(
                    r["revision"] and not before["valido"] and current["valido"]
                ),
                perdida=bool(
                    r["revision"] and before["valido"] and not current["valido"]
                ),
                error_autonomo=bool(r["autonoma"] and not current["valido"]),
                error_alta=bool(
                    r["brazo"] in ["CONTINUA", "DISCRETA"]
                    and r["reuso"]
                    and not current["valido"]
                ),
                tokens=None
                if None in [r["input"], r["output"]]
                else r["input"] + r["output"],
            )
    put(target / "auditoria.json", traces)
    base = {r["tarea"]: r["correcta"] for r in rows if r["brazo"] == "HYBRID"}
    for r in rows:
        r["regresion"] = base[r["tarea"]] and not r["correcta"]
        r["ganancia"] = not base[r["tarea"]] and r["correcta"]
        r["autonoma_ok"] = r["correcta"] and r["autonoma"]
    write(target / "resultados.csv", rows)
    (target / "resultados.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)
    )
    summary = []
    for a in ARMS:
        subset = [r for r in rows if r["brazo"] == a]
        metrics = [
            "correcta",
            "reserva_ok",
            "pruebas",
            "reuso",
            "autonoma",
            "autonoma_ok",
            "error_autonomo",
            "error_alta",
            "revision",
            "revision_evitable",
            "rescate",
            "perdida",
            "ganancia",
            "regresion",
            "calls",
            "input",
            "output",
            "tokens",
            "cached",
            "prefill",
            "decode",
            "reasoning",
            "sondeos",
            "seleccion_s",
            "validacion_s",
            "inference_s",
            "total_s",
        ]
        t = {
            k: sum(r[k] for r in subset) if all(r[k] != None for r in subset) else None
            for k in metrics
        }
        for k in [
            "cpu_temp_peak_c",
            "gpu_temp_peak_c",
            "engine_rss_peak_mib",
            "vram_peak_mib",
        ]:
            t[k] = max((r[k] for r in subset if r[k] != None), default=None)
        summary.append(dict(brazo=a, **t))
    h = summary[1]
    for r in summary:
        r["criterio"] = bool(
            r["correcta"] >= h["correcta"]
            and not r["error_autonomo"]
            and not r["regresion"]
            and (
                r["autonoma_ok"] > h["autonoma_ok"]
                or r["tokens"] is not None
                and h["tokens"] is not None
                and r["tokens"] < h["tokens"]
                and r["autonoma_ok"] >= h["autonoma_ok"]
            )
        )
    write(target / "resumen.csv", summary)
    for r in summary:
        print(
            r["brazo"],
            r["correcta"],
            r["autonoma_ok"],
            r["error_autonomo"],
            r["tokens"],
            r["criterio"],
        )
    # Conditional observed risk of admitting proposals. Thresholds screen the same frozen proposals.
    curve = []
    for h in [55, 60, 65, 70, 75, 80, 82, 84, 85, 90, 95, 100]:
        sub = [
            r
            for r in rows
            if r["brazo"] == "CONTINUA"
            and r["indice"] >= h
            and r["directa_ok"] is not None
            and not (
                r["sondeos"] == 6 and not evidence[r["tarea"] - 1]["probes"][1]["ok"]
            )
        ]
        n = len(sub)
        err = sum(not r["directa_ok"] for r in sub)
        auto = [
            r for r in sub if not evidence[r["tarea"] - 1]["prior"] == "needs_review"
        ]
        bad = sum(not r["directa_ok"] for r in auto)
        z = 1.96
        upper = (
            (
                (err + z * z / 2 + z * math.sqrt(err * (1 - err / n) + z * z / 4))
                / (n + z * z)
            )
            if n
            else None
        )
        curve.append(
            dict(
                corte=h,
                aceptadas=n,
                errores=err,
                riesgo=err / n if n else None,
                limite_wilson=upper,
                autonomas=len(auto),
                error_autonomo=bad,
                cobertura=len(auto) / len(JOBS),
                **{
                    "tolerancia_" + str(x): bool(auto and bad / len(auto) <= x / 100)
                    for x in (0, 5, 10)
                },
            )
        )
    write(target / "umbrales.csv", curve)
    bands = []
    for lo, hi in [(0, 55), (55, 80), (80, 90), (90, 101)]:
        sub = [
            r
            for r in rows
            if r["brazo"] == "CONTINUA"
            and lo <= r["indice"] < hi
            and r["directa_ok"] != None
        ]
        bands.append(
            dict(
                desde=lo,
                hasta_exclusivo=hi,
                propuestas=len(sub),
                correctas=sum(r["directa_ok"] for r in sub),
                aceptadas=sum(r["reuso"] for r in sub),
                mal_aceptadas=sum(r["error_alta"] for r in sub),
            )
        )
    write(target / "bandas.csv", bands)


if __name__ == "__main__":
    audit(*(ROOT / s for s in sys.argv[1:]))
