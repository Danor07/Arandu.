import json
import math
import sys
from pathlib import Path

from comun import NOMBRES, leer

root = Path(__file__).resolve().parent
out = Path(sys.argv[1])
datos = leer(root / "propuestas.json")
rows = [json.loads(x) for x in (out / "resultados.jsonl").read_text().splitlines()]
pub = leer(out / "publicas.json")
scores = leer(out / "evaluacion.json")
base = [p for p in rows if p["arm"] == "FRESH"]
assert len(base) == 10
acq = sum(datos["0-" + n]["seconds"] + pub["0-" + n]["seconds"] for n in NOMBRES)


def total(xs, k):
    return sum(p[k] for p in xs)


def tokens(xs):
    return total(xs, "input") + total(xs, "output")


lines = [
    "# Resultados de la Fase VIII",
    "",
    f"Se aceptaron en la biblioteca local {total(base, 'acquired')}/10 candidatos iniciales. Adquisición inicial de {acq:.2f} s incluyendo generación y comprobación pública. Los tiempos son locales, incluyen pausas internas del motor y excluyen esperas de enfriamiento entre tareas, arranque, escritura del catálogo y corrección independiente.",
    "",
]
for name, sub in [
    ("Versión 10.8.0", rows),
    ("Contrato estable", [r for r in rows if r["stable"]]),
    ("Firma o documentación modificada", [r for r in rows if not r["stable"]]),
]:
    ref = [p for p in sub if p["arm"] == "FRESH"]
    lines += [
        "## " + name,
        "",
        "| Política | Funciones | Pruebas | Reúsos | Regresiones | Recuperadas | Entrada | Salida | Ahorro tokens | Revalidar (s) | Marginal (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for arm in ["FRESH", "BLIND", "STRICT", "CHECKED"]:
        group = [p for p in sub if p["arm"] == arm]
        t = lambda k: total(group, k)
        lines.append(
            f"| {arm} | {t('ok')}/{len(group)} | {t('passed')}/{t('tests')} | {t('reuse')} | {t('regression')} | {t('rescue')} | {t('input')} | {t('output')} | {1 - tokens(group) / tokens(ref):.1%} | {t('maintenance_s'):.2f} | {t('marginal_s'):.2f} |"
        )
    lines += [""]
lines += [
    "## Amortización",
    "",
    "Si se necesitaba resolver también la primera versión, ambas alternativas pagan esa inferencia. Si se adquirió solo para alimentar memoria, se carga el coste inicial completo. Proyección a lotes idénticos con el mismo coste y tasa de reuso, sin asumir calidad equivalente.",
    "",
]
for arm in ["BLIND", "STRICT", "CHECKED"]:
    cost = total([p for p in rows if p["arm"] == arm], "marginal_s")
    delta = total(base, "marginal_s") - cost
    cycles = math.ceil(acq / delta) if delta > 0 else "sin retorno"
    lines.append(
        f"* {arm} suma {acq + cost:.2f} s con adquisición. Recuperaría el coste inicial en {cycles} lotes."
    )
lines += [
    "",
    "## Evidencia por función",
    "",
    "| Símbolo | Ejemplos 10.5 | Suite 10.5 | Revalidación pública | FRESH 10.8 | Reúso forzado 10.8 |",
    "|---|---|---|---|---|---|",
]


def fmt(r):
    return (
        (
            str(r["passed"]) + "/" + str(r["total"] - r["skipped"])
            if r["total"]
            else "error"
        )
        if r
        else "—"
    )


for n in NOMBRES:
    a = "0-" + n
    b = "1-" + n
    lines.append(
        f"| {n} | {fmt(pub[a])} | {fmt(scores[a]['fresh'])} | {fmt(pub.get('replay-' + n))} | {fmt(scores[b]['fresh'])} | {fmt(scores[b].get('old'))} |"
    )
lines += [
    "",
    "La suite 10.5 se ejecutó después de congelar decisiones. El guion indica que la política omitió esa prueba. El coste de revalidar solo incluye ejemplos ejecutados. El cálculo marginal imputa a cada política las mismas llamadas congeladas cuando corresponden. Las comparaciones de tiempo pueden verse afectadas por temperatura y orden.",
    "",
]
for k in ["cpu_temp_peak_c", "gpu_temp_peak_c", "vram_peak_mib", "engine_rss_peak_mib"]:
    lines.append(
        f"* Máximo {k} de {max(x['resources'][k] or 0 for x in datos.values()):.1f}"
    )
(out / "INFORME.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:12]))
