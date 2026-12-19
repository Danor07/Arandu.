"""Control posterior estático. Dos fuentes locales, todos los fragmentos de propiedades con tipo explícito, deduplicados por fuente. Se comprueba igualdad estructural, no equivalencia semántica. Sobre cada fragmento se omite type y su huella. Contrastamos inventario parcial, huella completa vigente con y sin fuente, y huella antigua que coincide con el fragmento dañado. Criterio fijado antes de ejecutar: restaurar todos con fuente íntegra y abstenerse en todos sin ella si la huella es vigente."""

import hashlib
import json
from pathlib import Path

from preparar import digest, gate, root, table

sources = [
    (
        "/usr/share/kf6/jsonschema/kpluginmetadata.schema.json",
        "2771586540292ff37fad720e4412b100d3e7dba33c16b00170cbaec56e54902d",
    ),
    (
        "/usr/lib/python3/dist-packages/setuptools/config/setuptools.schema.json",
        "759051b921276646ada1596dd645701bca1c4de45d3bb043d31bce58a1f9e0f6",
    ),
]


def visit(x, path=()):
    if isinstance(x, dict):
        if len(path) >= 2 and path[-2] == "properties" and "type" in x:
            yield path, x
        for k, v in x.items():
            yield from visit(v, path + (k,))
    if isinstance(x, list):
        for i, v in enumerate(x):
            yield from visit(v, path + (i,))


def resolve(shown, stamp, available):
    if digest(shown) == stamp:
        return shown
    return next((s for s in available if digest(s) == stamp), None)


rows = []
for file, h in sources:
    raw = Path(file).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == h
    fragments = {digest(x): (p, x) for p, x in visit(json.loads(raw))}
    pool = [x for p, x in fragments.values()]
    for stamp, (path, s) in fragments.items():
        visible = {k: v for k, v in s.items() if k != "type"}
        t = dict(
            inputs=[],
            name=str(path),
            manifest={k: digest(v) for k, v in visible.items()},
        )
        rows.append(
            dict(
                file=Path(file).name,
                path=list(path),
                partial_open=gate(t, visible)["state"] == "OPEN",
                restored=resolve(visible, stamp, pool) == s,
                abstained=resolve(visible, stamp, []) is None,
                stale_open=resolve(visible, digest(visible), pool) == visible,
            )
        )
table(root / "transferencia", rows)
lines = [
    "# Control adicional de integridad",
    "",
    __doc__,
    "",
    "| Fuente | Fragmentos | Aperturas con inventario parcial | Restaurados | Abstenciones sin fuente | Aperturas con huella obsoleta |",
    "|---|---:|---:|---:|---:|---:|",
]
for f, h in sources:
    sub = [r for r in rows if r["file"] == Path(f).name]
    lines.append(
        "| "
        + Path(f).name
        + " | "
        + str(len(sub))
        + " | "
        + " | ".join(
            str(sum(r[k] for r in sub))
            for k in ("partial_open", "restored", "abstained", "stale_open")
        )
        + " |"
    )
lines += [
    "",
    "La referencia se generó antes de la omisión. Se busca por contenido sobre una colección que contiene el original. La prueba verifica integridad de fragmentos y no resuelve referencias externas ni autentica la vigencia del inventario. No se invocó a Qwen.",
]
(root / "TRANSFERENCIA.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines[4:8]))
