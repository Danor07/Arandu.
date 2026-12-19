import ast
import builtins
import symtable
import sys
from pathlib import Path

from comun import MOD, NOMBRES, contrato, guardar, verificar
from evaluar import insertar, tabla, validar


def funciones(r):
    return {
        f.name: f
        for f in ast.parse((r / MOD).read_text()).body
        if isinstance(f, ast.FunctionDef) and not f.name.startswith(("_", "random_"))
    }


def faltantes(src, n):
    tabla = symtable.symtable(src, "recipes.py", "exec")
    disponibles = (
        {
            s.get_name()
            for s in tabla.get_symbols()
            if s.is_assigned() or s.is_imported()
        }
        | set(dir(builtins))
        | {"__name__"}
    )

    def referencias(t):
        v = {
            s.get_name() for s in t.get_symbols() if s.is_referenced() and s.is_global()
        }
        for child in t.get_children():
            v.update(referencias(child))
        return v

    return sorted(
        referencias(next(f for f in tabla.get_children() if f.get_name() == n))
        - disponibles
    )


def historico(old, new, out):
    verificar(old, 0)
    verificar(new, 1)
    out.mkdir()
    fs = funciones(old)
    bodies = {}
    rows = []
    logs = {}
    for n in sorted(fs.keys() & funciones(new).keys()):
        a = contrato(old, n)
        b = contrato(new, n)
        body = "\n".join(ast.unparse(s) for s in fs[n].body[1:])
        bodies[n] = body
        source = validar(old, n, body)
        dest = validar(new, n, body)
        missing = faltantes(insertar((new / MOD).read_text(), n, body), n)
        checked = source["ok"] and a[0] == b[0] and dest["ok"]
        rows.append(
            dict(
                name=n,
                pilot=n in NOMBRES,
                acquired=source["ok"],
                missing=missing,
                signature=a[0] == b[0],
                examples=dest["ok"],
                BLIND=source["ok"],
                STRICT=checked and a[1] == b[1],
                CHECKED=checked,
                STATIC=checked and not missing,
            )
        )
        logs[n] = dict(source=source, dest=dest)
    guardar(out / "decisiones.json", rows)
    clases = {
        f.name.lower(): f.name
        for f in ast.parse((new / "tests/test_recipes.py").read_text()).body
        if isinstance(f, ast.ClassDef)
    }
    for p in rows:
        n = p["name"]
        suite = clases.get(n.replace("_", "") + "tests")
        p.update(reason="", correct=None)
        if not p["acquired"]:
            p["reason"] = "ejemplos de origen"
            continue
        if not suite:
            p["reason"] = "sin clase"
            continue
        ref = validar(new, n, None, False, suite)
        mask = validar(new, n, "raise NotImplementedError", False, suite)
        logs[n].update(ref=ref, mask=mask)
        if not ref["ok"] or mask["ok"] or ref["total"] != mask["total"]:
            p["reason"] = "referencia o máscara"
            continue
        logs[n]["evaluation"] = validar(new, n, bodies[n], False, suite)
        p["correct"] = logs[n]["evaluation"]["ok"]
    guardar(out / "trazas.json", logs)
    tabla(out / "historico", rows)
    for pilot in [True, False]:
        group = [r for r in rows if r["pilot"] == pilot and not r["reason"]]
        print("Piloto" if pilot else "Adicionales", len(group))
        for k in ["BLIND", "STRICT", "CHECKED", "STATIC"]:
            print(
                k,
                "acepta bien, acepta mal, rechaza bien, rechaza mal",
                *[
                    sum(r[k] == accept and r["correct"] == valid for r in group)
                    for accept, valid in [
                        (True, True),
                        (True, False),
                        (False, False),
                        (False, True),
                    ]
                ],
            )


if __name__ == "__main__":
    historico(*map(Path, sys.argv[1:]))
