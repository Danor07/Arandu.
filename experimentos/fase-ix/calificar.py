"""Solo se invoca una vez cerrada la selección. Nunca vuelve a la fase de aprendizaje."""

import sys
from pathlib import Path

from banco import ejecutar, generar, validar
from base import TASKS, body, read, save, verify
from fases import POLITICAS, tabla


def evaluar(src, out):
    verify(src)
    frozen = read(out / "decisiones.json")
    assert len(frozen) == len(TASKS) * len(POLITICAS)
    calls = read(out / "respuestas.json")
    training = read(out / "sondeos.json")
    tests = {}
    probes = {}
    control = {}
    rows = []
    fixes = []
    samples = {}
    for k, n in TASKS:
        for i in "01":
            key = k + i
            ref = ejecutar(src, key, n, None)
            mask = ejecutar(src, key, n, "raise NotImplementedError")
            count = lambda t: (
                len(set(t["data"]["passed"] + t["data"]["failed"])) if t["data"] else 0
            )
            valid = bool(
                ref["rc"] == 0
                and count(ref) > 0
                and mask["rc"] == 1
                and count(mask) == count(ref)
            )
            control[key + "-" + n] = {"ref": ref, "mask": mask, "ok": valid}
            if not valid:
                print("Control excluido", key, n, ref["log"][-300:], mask["log"][-300:])
            if i == "1":
                unseen, _ = generar(src, key, n, 15817, training[n])
                assert not (set(unseen) & set(training[n]))
                samples[n] = unseen

            def medir(ident, key=key, n=n, i=i):
                tag = key + "-" + ident
                if tag not in tests:
                    code = body(calls[ident]["answer"], n)
                    tests[tag] = ejecutar(src, key, n, code)
                    if i == "1":
                        probes[tag] = validar(src, key, n, code, samples[n])
                return tests[tag]

            def aprobado(r, count=count, ref=ref):
                return bool(r["rc"] == 0 and count(r) == count(ref))

            initial = key + "-" + n
            base = aprobado(medir(initial))
            for p in frozen:
                if p["name"] != n:
                    continue
                fix = (
                    p["train_fix"]
                    if i == "0"
                    else p["target_call"]
                    if p["action"] in ("repair", "abstain")
                    else None
                )
                if fix:
                    before = initial if i == "0" else p["prior"]
                    fixes.append(
                        {
                            "name": n,
                            "repo": k,
                            "version": i,
                            "policy": p["policy"],
                            "id": fix,
                            "valid": valid,
                            "before": aprobado(medir(before)),
                            "after": aprobado(medir(fix)),
                            "accepted": (p["prior"] if i == "0" else p["chosen"])
                            == fix,
                        }
                    )
                if i == "0":
                    if p["prior"]:
                        medir(p["prior"])
                    continue
                chosen = p["chosen"]
                result = medir(chosen) if chosen else None
                success = bool(result and aprobado(result))
                probe = probes[key + "-" + chosen] if chosen else None
                rows.append(
                    dict(
                        **p,
                        valid=valid,
                        correct=success,
                        passed=len(result["data"]["passed"])
                        if result and result["data"]
                        else 0,
                        total=count(ref),
                        lost=base and not success,
                        gained=success and not base,
                        probe_passed=probe["count"] - len(probe["errors"])
                        if probe and probe["count"]
                        else 0,
                        probe_total=len(unseen),
                        probe_ok=bool(probe and probe["ok"]),
                    )
                )
    for name, values in [
        ("control", control),
        ("tests", tests),
        ("extras", probes),
        ("reservados", samples),
    ]:
        save(out / (name + ".json"), values)
    tabla(out / "resultados", rows)
    tabla(out / "reparaciones", fixes)
    return rows, fixes


if __name__ == "__main__":
    evaluar(Path(sys.argv[1]), Path(sys.argv[2]))
