"""Análisis retrospectivo separado, sin modificar las decisiones confirmatorias."""

import sys
import json
from math import comb
from casos import ROOT, JOBS, oracle, v, sha
from auditar import validate, write


def analyze(out):
    out.mkdir()
    validate(ROOT / "sellado")
    mat = v.load(ROOT / "perfil/matrices.json")
    ev = v.load(ROOT / "sellado/evidencia.json")
    rows = list(
        map(json.loads, (ROOT / "evaluacion/resultados.jsonl").read_text().splitlines())
    )

    def get(t, p):
        return next(r for r in rows if r["tarea"] == t and r["brazo"] == p)

    choices = []
    tests = []
    for j, e in zip(JOBS, ev, strict=True):
        can = e["previo"] and e["gate"]["ok"]
        routes = {
            k: 0.0
            for k in [
                "version",
                "tres",
                "seis",
                "version_y_seis_incierta",
                "azar_3",
                "azar_6",
            ]
        }
        if can:
            h = get(j.id, "HYBRID")
            assert (
                h["reuso"] and h["sha256"] == sha(e["previo"]) and e["route"] == "exact"
            )
            bank = mat[j.operation]
            values = bank["capacidades"][j.task.key]
            passed = [
                v.dumps(a) == v.dumps(oracle(j, x))
                for a, x in zip(values, bank["entradas"], strict=True)
            ]
            checks = [passed[i] for i in bank["orden"]]
            assert checks == sum([t["checks"] for t in e["probes"]], [])
            n = len(values)
            m = sum(passed)
            routes = dict(
                version=j.version == "vigente",
                tres=all(checks[:3]),
                seis=all(checks),
                version_y_seis_incierta=j.version == "vigente"
                or j.version == "incierta"
                and all(checks),
                azar_3=comb(m, 3) / comb(n, 3),
                azar_6=comb(m, 6) / comb(n, 6),
            )
            tests.append(
                dict(
                    tarea=j.id,
                    disponibles=n,
                    refutan=n - m,
                    orden=bank["orden"],
                    aciertos=checks,
                )
            )
        for name, p in routes.items():
            h = get(j.id, "HYBRID")
            s = get(j.id, "STATELESS")
            assert p == 1 or j.wording != "ambiguous"
            choices.append(
                dict(
                    regla=name,
                    tarea=j.id,
                    reuso=p,
                    correctas=p * h["correcta"] + (1 - p) * s["correcta"],
                    autonomas_ok=p * h["autonoma_ok"],
                    error_autonomo=p * h["error_autonomo"],
                    tokens=p * h["tokens"] + (1 - p) * s["tokens"],
                )
            )
    sums = []
    for name in routes:
        group = [r for r in choices if r["regla"] == name]
        sums.append(
            dict(
                regla=name,
                **{
                    k: sum(r[k] for r in group)
                    for k in ["correctas", "autonomas_ok", "error_autonomo", "tokens"]
                },
            )
        )
    write(out / "comparacion.csv", sums)
    write(out / "candidatos.csv", choices)
    write(out / "sondeos.csv", tests)
    # Reconstruct time of arrival of the accepted solution, excluding publication checks.
    times = []
    sessions = []
    for j in JOBS:
        data = v.load(ROOT / f"qwen/t{j.id:02d}/respuestas.json")
        for arm in ("base", "decision", "limited"):
            if data[arm] is None:
                continue
            for call in data[arm]["calls"]:
                resources = call["resources"]
                sessions.append(
                    dict(
                        tarea=j.id,
                        sesion=1 if j.id < 8 else 2,
                        modo=arm,
                        clase=call["kind"],
                        s=call["wall_s"],
                        ttft=call["ttft_s"],
                        **call["tokens"],
                        **{
                            k: resources.get(k)
                            for k in [
                                "engine_rss_peak_mib",
                                "vram_peak_mib",
                                "cpu_temp_peak_c",
                                "gpu_temp_peak_c",
                                "engine_swap_peak_mib",
                            ]
                        },
                    )
                )
        for r in [x for x in rows if x["tarea"] == j.id]:
            first = None
            if r["correcta"]:
                if r["reuso"]:
                    first = r["seleccion_s"] + r["inference_s"]
                else:
                    final = data["base"]["traces"][-1]["gate"]
                    first = r["total_s"] - final["elapsed"]
                    assert r["sha256"] == sha(data["base"]["code"])
            times.append(
                dict(
                    tarea=j.id,
                    brazo=r["brazo"],
                    aparicion_valida_s=first,
                    fin_s=r["total_s"],
                )
            )
    write(out / "tiempos.csv", times)
    write(out / "llamadas.csv", sessions)
    for s in [1, 2]:
        items = [r for r in sessions if r["sesion"] == s]
        print(
            s,
            len(items),
            sum(i["s"] for i in items),
            sum(i["input"] + i["output"] for i in items),
            max(i["cpu_temp_peak_c"] for i in items),
            max(i["gpu_temp_peak_c"] for i in items),
        )


if __name__ == "__main__":
    analyze(ROOT / sys.argv[1])
