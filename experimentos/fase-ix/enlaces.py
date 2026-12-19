import symtable
import sys
import textwrap
from pathlib import Path

from banco import ejecutar, ejemplos, validar
from base import TASKS, body, info, read, save, verify

TIPOS = {
    "str",
    "bytes",
    "float",
    "int",
    "bool",
    "list",
    "dict",
    "tuple",
    "set",
    "complex",
    "bytearray",
}


def usados(code, firma="def f():"):
    try:
        fn = next(
            t
            for t in symtable.symtable(
                firma + "\n" + textwrap.indent(code, "    "), "x", "exec"
            ).get_children()
            if t.get_name() == firma.split("(")[0][4:]
        )
    except (SyntaxError, StopIteration):
        return []
    return sorted(
        s.get_name()
        for s in fn.get_symbols()
        if s.is_global() and s.is_referenced() and s.get_name() in TIPOS
    )


def plan(src, answers):
    rows = []
    for k, n in TASKS:
        key = k + "0"
        code = body(answers[key + "-" + n]["answer"], n)
        names = usados(code, info(src, key, n)["signature"])
        expressions = [f"{x} is not __import__('builtins').{x}" for x in names]
        # El módulo enmascarado solo se carga para comprobar vinculaciones.
        vals = (
            ejecutar(src, key, n, "raise NotImplementedError", expressions)["data"]
            if names
            else []
        )
        missing = [x for x, v in zip(names, vals, strict=True) if v == "True"]
        if not missing:
            continue
        a, b = key, k + "1"
        original = validar(src, a, n, code, ejemplos(src, a, n))
        if original["ok"]:
            continue
        fix = "from builtins import " + ", ".join(missing) + "\n" + code
        accepted = validar(src, a, n, fix, ejemplos(src, a, n))["ok"]
        valid = (
            accepted
            and info(src, a, n)["signature"] == info(src, b, n)["signature"]
            and validar(src, b, n, fix, ejemplos(src, b, n))["ok"]
        )
        rows.append(
            {
                "repo": k,
                "name": n,
                "imports": missing,
                "source": accepted,
                "target": valid,
                "code": code,
                "fix": fix,
            }
        )
    return rows


def grade(src, out):
    rows = read(out / "enlaces-plan.json")
    for r in rows:
        for v in "01":
            for candidate in ["code", "fix"]:
                score = ejecutar(src, r["repo"] + v, r["name"], r[candidate])
                r[v + candidate] = bool(
                    score["data"] and score["data"]["passed"] and score["rc"] == 0
                )
        del r["code"], r["fix"]
    save(out / "enlaces.json", rows)
    print(rows)


if __name__ == "__main__":
    src, out = map(Path, sys.argv[1:3])
    verify(src)
    if sys.argv[3] == "plan":
        answers = (
            read(out / "respuestas.json")
            if (out / "respuestas.json").exists()
            else {
                k + "0-" + n: read(out / "initial" / (k + "0-" + n + ".json"))
                for k, n in TASKS
            }
        )
        p = plan(src, answers)
        save(out / "enlaces-plan.json", p)
        print([(r["name"], r["source"], r["target"]) for r in p])
    else:
        assert (out / "decisiones.json").exists()
        grade(src, out)
