"""Análisis emparejado de decisiones, sin volver a invocar al motor."""

import json
import sys
from pathlib import Path

from base import TASKS, read
from fases import POLITICAS


def informe(out):
    rows = [json.loads(l) for l in (out / "resultados.jsonl").read_text().splitlines()]
    fixes = [
        json.loads(l) for l in (out / "reparaciones.jsonl").read_text().splitlines()
    ]
    states = read(out / "congelado.json")
    calls = read(out / "respuestas.json")
    tests = read(out / "tests.json")
    controls = read(out / "control.json")
    probes = read(out / "sondeos.json")
    hold = read(out / "reservados.json")
    for n in probes:
        assert not set(probes[n]) & set(hold[n])
    assert len(rows) == 48 and len({(r["name"], r["policy"]) for r in rows}) == 48
    lines = [
        "# Fase IX · Resultados",
        "",
        f"{len(calls)} propuestas locales distintas, incluidas {len(calls) - 16} reparaciones. Se congelaron 48 decisiones emparejadas. Hubo {sum(len(x) for x in probes.values())} sondeos adicionales de adquisición y {sum(len(x) for x in hold.values())} de destino. Los grupos solo se comparan dentro de la misma versión.",
        "",
    ]
    invalid = [k for k, v in controls.items() if not v["ok"]]
    lines += [
        "Controles de referencia y máscara excluidos por inconsistencias en "
        + ", ".join(invalid)
        if invalid
        else "Pasaron los 16 controles de referencia y máscara.",
        "",
    ]
    for repo, label in [(None, "Total"), ("b", "boltons"), ("h", "humanize")]:
        valid = [r for r in rows if r["valid"] and (repo is None or r["repo"] == repo)]
        lines += [
            "## " + label,
            "",
            "| Política | Funciones | Pruebas | Reúsos | Abstenciones | Pérdidas | Ganancias | Sondeos nuevos | Tokens destino | Ahorro destino | Tokens origen | Tokens totales |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        ]
        for policy in POLITICAS:
            g = [p for p in valid if p["policy"] == policy]
            if not g:
                continue
            tot = lambda k, g=g: sum(r[k] for r in g)
            acts = lambda a, g=g: sum(x["action"] == a for x in g)
            target = tot("input") + tot("output")
            if policy == "FRESH":
                base = target
            lines.append(
                f"| {policy} | {tot('correct')}/{len(g)} | {tot('passed')}/{tot('total')} | {acts('reuse')} | {acts('abstain')} | {tot('lost')} | {tot('gained')} | {tot('probe_passed')}/{tot('probe_total')} | {target} | {1 - target / base:.1%} | {tot('train_tokens')} | {target + tot('train_tokens')} |"
            )
        lines += [""]
    lines += [
        "## Publicación y reparación en origen",
        "",
        "| Política | Iniciales admitidos | Intentos de reparación | Pasan validación tras reparación | Mejoras de suite | Regresiones de suite | Admitidos finales | Admitidos que fallan la suite |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for policy in ["DOC", "DIFF"]:
        g = [
            x
            for x in fixes
            if x["policy"] == policy and x["version"] == "0" and x["valid"]
        ]
        count = published = false = 0
        for k, n in TASKS:
            key = k + "0-" + n
            if not controls[key]["ok"]:
                continue
            v = states[n + "-" + policy]
            count += v["first"]
            if v["acquired"]:
                published += 1
                false += tests[k + "0-" + v["acquired"]]["rc"] != 0
        lines.append(
            f"| {policy} | {count} | {len(g)} | {sum(r['accepted'] for r in g)} | {sum(not r['before'] and r['after'] for r in g)} | {sum(r['before'] and not r['after'] for r in g)} | {published} | {false} |"
        )
    lines += [
        "",
        "El mismo intento puede compartirse entre DOC y DIFF. La mejora compara la suite antes y después del parche aun si el validador lo rechaza. Las abstenciones puntúan cero. Los sondeos son casos anidados dentro de funciones, sin independencia estadística.",
        "",
        "## Detalle de destino",
        "",
        "| Función | FRESH | BLIND | DOC0 | DIFF0 | DOC | DIFF |",
        "|---|---|---|---|---|---|---|",
    ]
    for k, n in TASKS:
        cells = []
        for arm in POLITICAS:
            p = next(x for x in rows if x["name"] == n and x["policy"] == arm)
            cells.append(
                f"{p['action']} {p['passed']}/{p['total']}"
                if p["valid"]
                else "excluida"
            )
        lines.append("| " + n + " | " + " | ".join(cells) + " |")
    lines += [
        "",
        "## Costes y amortización",
        "",
        "| Política | Tokens de reparación en origen | Inferencia origen (s) | Validación origen (s) | Inferencia destino (s) | Validación destino (s) | Lotes para amortizar |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for policy in POLITICAS:
        g = [r for r in rows if r["valid"] and r["policy"] == policy]
        tot = lambda k, g=g: sum(r[k] for r in g)
        tokens = tot("input") + tot("output")
        if policy == "FRESH":
            ref = tokens
        delta = ref - tokens
        ret = (tot("train_tokens") + delta - 1) // delta if delta > 0 else "—"
        lines.append(
            f"| {policy} | {tot('repair_tokens')} | {tot('train_s'):.2f} | {tot('train_validation_s'):.2f} | {tot('target_s'):.2f} | {tot('validation_s'):.2f} | {ret} |"
        )
    lines += [
        "",
        "Proyección aritmética en tokens contra lotes FRESH idénticos, cargando toda la adquisición a la memoria. No ajusta por calidad. Se excluyen arranque, pausas térmicas, escritura, selección y corrector. Las validaciones incluyen arranque de los procesos aislados y, en DIFF, consultas de adquisición a la referencia. Las consultas al modelo y sus tiempos se imputan a cada política que las necesita.",
        "",
        "## Motor",
        "",
    ]
    for key in [
        "cpu_temp_peak_c",
        "gpu_temp_peak_c",
        "engine_rss_peak_mib",
        "vram_peak_mib",
    ]:
        lines.append(
            f"* {key} máximo de {max(x['resources'][key] or 0 for x in calls.values())}"
        )
    lines += [
        "* Llamadas con aumento del contador térmico de CPU "
        + str(
            sum(
                any((x["resources"]["cpu_package_throttle_delta"] or {}).values())
                for x in calls.values()
            )
        ),
        "* Finalizaciones por límite de tokens "
        + str(sum(x["finish"] == "length" for x in calls.values())),
    ]
    (out / "INFORME.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[:15]))


if __name__ == "__main__":
    informe(Path(sys.argv[1]))
