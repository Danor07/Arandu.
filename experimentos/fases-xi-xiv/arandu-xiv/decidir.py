"""Rutas a partir de evidencia pública, antes de la auditoría."""

import sys
import time
from casos import (
    ROOT,
    LAB,
    JOBS,
    STATE,
    candidates,
    check,
    gate,
    v,
    put,
    public,
    digest,
)
from biblioteca import plan, options
from matrices import action, confidence, coverage

ARMS = ["STATELESS", "HYBRID", "MATRICES", "DISCRETA", "CONTINUA"]


def aggregate(calls):
    def total(k):
        vals = [r["tokens"][k] for r in calls]
        return None if None in vals else sum(vals)

    def peak(k):
        return max(
            (r["resources"][k] for r in calls if k in r["resources"]), default=None
        )

    return dict(
        calls=len(calls),
        **{
            k: total(k)
            for k in ["input", "output", "cached", "prefill", "decode", "reasoning"]
        },
        **{
            k: peak(k)
            for k in [
                "engine_rss_peak_mib",
                "cpu_temp_peak_c",
                "vram_peak_mib",
                "gpu_temp_peak_c",
            ]
        },
        inference_s=sum(r["wall_s"] for r in calls),
        errors=[r["error"] for r in calls if r["error"]],
    )


def process(j, bank, res):
    start = time.perf_counter()
    decision = res["decision"]
    route = decision["route"]
    strategy, reason, _ = plan(j.task, STATE)
    assert strategy == route or reason == "needs_review"
    direct = candidates(j).get(route)
    select_s = time.perf_counter() - start
    entry = bank[j.operation]
    tests = []
    verified = False
    cov = 0.0
    common = None
    score = 0
    cost_eval = 0.0
    if direct:
        common = gate(j, direct)
        t = time.perf_counter()
        verified = all(a["verified_public"] for a in options(j.task, STATE)[route])
        cov = coverage(j.operation, public(j)["examples"], entry)
        batches = [
            [entry["entradas"][i] for i in indices]
            for indices in (entry["orden"][:3], entry["orden"][3:])
        ]
        cost_eval = time.perf_counter() - t
        for batch in batches:
            tests.append(check(j, direct, batch))
        score = confidence(
            j.version,
            j.wording == "ambiguous",
            cov,
            verified,
            common["ok"] and tests[0]["ok"],
        )
    evidence = dict(
        tarea=j.id,
        contrato=j.contract,
        previo=direct,
        prior=reason,
        route=route,
        verified=verified,
        coverage=cov,
        gate=common,
        probes=tests,
        score=score,
    )
    rows = []
    for arm in ARMS:
        control = arm == "STATELESS"
        conf = arm in ["DISCRETA", "CONTINUA"]
        matrix = conf or arm == "MATRICES"
        pick = bool(direct) and not control
        calls = [] if control else list(decision["calls"])
        selection = 0 if control else select_s
        validation = 0.0
        additional = 0
        probes = 0
        initial = "investigar"
        why = "control" if control else reason
        if pick and conf and j.version == "cambio":
            pick = False
            why = "version_incompatible"
        if pick:
            validation += common["elapsed"]
            pick = common["ok"]
            if not pick:
                why = "rechazo_publico"
        if pick and matrix:
            selection += cost_eval
            probes = 3
            validation += tests[0]["elapsed"]
            pick = tests[0]["ok"]
            if not pick:
                why = "refutacion"
        if pick:
            initial = "reutilizar"
            if conf:
                t = time.perf_counter()
                initial = action(arm, j.version, j.wording == "ambiguous", score)
                result = initial
                if initial == "verificar":
                    validation += tests[1]["elapsed"]
                    probes += 3
                    result = action(
                        arm, j.version, j.wording == "ambiguous", score, tests[1]["ok"]
                    )
                    if arm == "CONTINUA" and tests[1]["ok"]:
                        additional = 5
                pick = result == "reutilizar"
                selection += time.perf_counter() - t
                why = "evidencia_suficiente" if pick else "revision_sin_resolver"
        code = direct if pick else None
        if not pick:
            generation = res["limited"] if calls else res["base"]
            if generation is None:
                raise RuntimeError(f"falta generación acotada {j.id}")
            code = generation["code"]
            calls += generation["calls"]
            validation += sum(
                t["gate"]["elapsed"] for t in generation["traces"] if t["gate"]
            )
        details = aggregate(calls)
        total_s = selection + validation + details["inference_s"]
        row = dict(
            tarea=j.id,
            familia=j.operation,
            politica=j.policy,
            cambio=j.extra,
            version=j.version,
            brazo=arm,
            accion=initial,
            motivo=why,
            reuso=pick,
            autonoma=pick and not calls,
            revision=bool(direct) and not pick and not control,
            sondeos=probes,
            indice=round(score + additional, 5) if arm == "CONTINUA" else None,
            seleccion_s=selection,
            validacion_s=validation,
            total_s=total_s,
            code=code,
            **details,
        )
        if row["output"] is not None:
            assert row["output"] <= 768
        if row["inference_s"] > 100 and code:
            raise RuntimeError("presupuesto excedido")
        rows.append(row)
    return evidence, rows


def main(out, src, profile):
    out.mkdir()
    bank = v.load(profile / "matrices.json")
    paths = [
        ROOT / p
        for p in [
            "decidir.py",
            "matrices.py",
            "archivo.py",
            "biblioteca.py",
            "tareas.py",
            "oraculo.py",
            "capacidades.json",
            "artefactos.json",
            "casos.py",
            "PROTOCOLO.md",
            "auditar.py",
        ]
    ] + [
        profile / "matrices.json",
        profile / "adquisicion.json",
        src / "configuracion.json",
        LAB / "arandu-xiii/reglas.py",
        LAB / "arandu-xii/selector.py",
    ]
    paths += [src / f"t{j.id:02d}/respuestas.json" for j in JOBS]
    put(out / "fuentes.json", {str(p.relative_to(LAB)): digest(p) for p in paths})
    data = []
    details = []
    for j in JOBS:
        e, rows = process(j, bank, v.load(src / f"t{j.id:02d}/respuestas.json"))
        data += rows
        details.append(e)
    put(out / "evidencia.json", details)
    put(out / "decisiones.json", data)
    put(out / "sello.json", {f.name: digest(f) for f in out.glob("*.json")})


if __name__ == "__main__":
    main(*(ROOT / p for p in sys.argv[1:]))
