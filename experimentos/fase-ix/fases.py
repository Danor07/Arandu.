"""Las fases no acceden a suites. La puntuación se realiza en otro proceso."""

import csv
import sys
from pathlib import Path

from banco import ejemplos, generar, validar
from base import REVS, TASKS, body, digest, dump, info, messages, read, save, verify

POLITICAS = ["FRESH", "BLIND", "DOC0", "DIFF0", "DOC", "DIFF"]


def registrar(p, x):
    if p.exists():
        if read(p) != x:
            raise RuntimeError("Artefacto distinto " + str(p))
    else:
        save(p, x)


def tabla(path, rows):
    path.with_suffix(".jsonl").write_text("".join(dump(r) + "\n" for r in rows))
    with path.with_suffix(".csv").open("w") as f:
        if not rows:
            return
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


class Experimento:
    def __init__(self, src, out, respuestas=None):
        self.src, self.out, self.respuestas = src, out, respuestas
        verify(src)
        self.out.mkdir(exist_ok=True)
        self.calls = {}
        self.pending = {}
        self.checks = {}
        self.logs = {}
        self.cost = {}
        self.used = set()

    def pedir(self, key, n, stage, repair=None):
        msg = messages(self.src, key, n, repair)
        h = digest(dump(msg))
        ident = key + "-" + n + ("-" + h[:16] if repair else "")
        if self.respuestas is None:
            file = self.out / stage / (ident + ".json")
            if not file.exists():
                self.pending[ident] = msg
                return None
            r = read(file)
            record = {
                "prompt": r["prompt"],
                "answer": r["answer"],
                "seconds": r["seconds"],
                "tokens": r["call"]["tokens"],
                "ttft": r["call"]["ttft_s"],
                "finish": r["call"]["finish"],
                "error": r["call"]["error"],
                "resources": {
                    k: r["resources"].get(k)
                    for k in (
                        "cpu_temp_peak_c",
                        "gpu_temp_peak_c",
                        "engine_rss_peak_mib",
                        "vram_peak_mib",
                        "cpu_package_throttle_delta",
                    )
                },
            }
        else:
            record = self.respuestas[ident]
        if record["prompt"] != h:
            raise RuntimeError("Huella distinta " + ident)
        self.calls[ident] = record
        self.used.add(ident)
        return ident

    def code(self, ident, n):
        return body(self.calls[ident]["answer"], n)

    def exam(self, key, n, ident, mode):
        code = self.code(ident, n)
        label = key + "-" + ident + "-" + mode
        if label not in self.logs:
            checks = ejemplos(self.src, key, n)
            if mode == "DIFF":
                assert key.endswith("0")
                if n not in self.checks:
                    self.checks[n], self.cost[n] = generar(self.src, key, n, 71231)
                checks.update(self.checks[n])
            self.logs[label] = validar(self.src, key, n, code, checks)
        return self.logs[label]

    def repair(self, key, n, ident, exam, stage):
        return self.pedir(key, n, stage, (self.code(ident, n), exam["errors"]))

    def publicar(self, n, key, ident):
        path = self.out / "biblioteca"
        path.mkdir(exist_ok=True)
        code = self.code(ident, n)
        registrar(
            path / (n + "-" + digest(code) + ".json"),
            {
                "code": code,
                "name": n,
                "version": REVS[key],
                "signature": info(self.src, key, n)["signature"],
            },
        )

    def adquirir(self):
        states = {}
        for k, n in TASKS:
            key = k + "0"
            init = self.pedir(key, n, "initial")
            if not init:
                raise ValueError("Falta inferencia inicial " + n)
            for mode in ["DOC", "DIFF"]:
                test = self.exam(key, n, init, mode)
                item = {
                    "first": test["ok"],
                    "acquired": init if test["ok"] else None,
                    "repair": None,
                    "public_s": test["seconds"]
                    + self.cost.get(n, 0) * (mode == "DIFF"),
                }
                if not test["ok"]:
                    fix = self.repair(key, n, init, test, "adquirir")
                    if fix:
                        retry = self.exam(key, n, fix, mode)
                        item.update(
                            repair=fix,
                            acquired=fix if retry["ok"] else None,
                            public_s=item["public_s"] + retry["seconds"],
                        )
                if item["acquired"]:
                    self.publicar(n, key, item["acquired"])
                states[n + "-" + mode] = item
        if self.pending:
            return self.esperar("adquirir")
        snapshot = {
            k: {field: v for field, v in state.items() if field != "public_s"}
            for k, state in states.items()
        }
        registrar(self.out / "congelado.json", snapshot)
        self.states = states
        return True

    def esperar(self, stage):
        registrar(self.out / (stage + ".json"), self.pending)
        print("Pendientes", stage, len(self.pending), flush=True)
        return False

    def destino(self):
        rows = []
        for k, n in TASKS[::-1]:
            key = k + "1"
            new = self.pedir(key, n, "initial")
            if not new:
                raise ValueError("Falta propuesta de destino " + n)
            old = k + "0-" + n
            for policy in POLITICAS:
                mode = "DIFF" if policy.startswith("DIFF") else "DOC"
                state = self.states[n + "-" + mode]
                extra = state["repair"] if policy in ["DOC", "DIFF"] else None
                prior = (
                    state["acquired"]
                    if policy in ["DOC", "DIFF"]
                    else old
                    if state["first"]
                    else None
                )
                if policy == "FRESH":
                    prior = None
                chosen = new
                action = "fresh"
                s = 0
                target_call = new
                if prior:
                    if policy == "BLIND":
                        chosen = prior
                        action = "reuse"
                        target_call = None
                    else:
                        v = self.exam(key, n, prior, "DOC")
                        s += v["seconds"]
                        same = (
                            info(self.src, key, n)["signature"]
                            == info(self.src, k + "0", n)["signature"]
                        )
                        if same and v["ok"]:
                            chosen = prior
                            action = "reuse"
                            target_call = None
                        elif policy in ["DOC", "DIFF"]:
                            changes = (
                                v
                                if v["errors"]
                                else {
                                    "errors": [
                                        {
                                            "previous": info(self.src, k + "0", n)[
                                                "signature"
                                            ],
                                            "current": info(self.src, key, n)[
                                                "signature"
                                            ],
                                        }
                                    ]
                                }
                            )
                            fix = self.repair(key, n, prior, changes, "adaptar")
                            if not fix:
                                continue
                            test = self.exam(key, n, fix, "DOC")
                            s += test["seconds"]
                            target_call = fix
                            chosen = fix if test["ok"] else None
                            action = "repair" if chosen else "abstain"
                train = [] if policy == "FRESH" else [old] + ([extra] if extra else [])
                marginal = [target_call] if target_call else []

                def count(ids, t):
                    return sum(self.calls[id]["tokens"][t] for id in ids)

                def seconds(ids):
                    return sum(self.calls[id]["seconds"] for id in ids)

                vs = (
                    0
                    if not train
                    else state["public_s"]
                    if policy in ["DOC", "DIFF"]
                    else self.exam(k + "0", n, old, mode)["seconds"]
                    + (self.cost[n] if mode == "DIFF" else 0)
                )
                rows.append(
                    {
                        "repo": k,
                        "name": n,
                        "policy": policy,
                        "prior": prior,
                        "chosen": chosen,
                        "action": action,
                        "train_fix": extra,
                        "target_call": target_call,
                        "train_tokens": count(train, "input") + count(train, "output"),
                        "repair_tokens": count([extra], "input")
                        + count([extra], "output")
                        if extra
                        else 0,
                        "input": count(marginal, "input"),
                        "output": count(marginal, "output"),
                        "train_s": seconds(train),
                        "train_validation_s": vs,
                        "target_s": seconds(marginal),
                        "validation_s": s,
                    }
                )
        if self.pending:
            return self.esperar("adaptar")
        assert len(rows) == len(POLITICAS) * len(TASKS)
        if self.respuestas is not None:
            assert self.used == set(self.respuestas)
        registrar(self.out / "respuestas.json", self.calls)
        registrar(self.out / "sondeos.json", self.checks)
        save(self.out / "validaciones.json", self.logs)
        save(self.out / "decisiones.json", rows)
        print("Congeladas", len(rows), "decisiones de", len(self.calls), "llamadas")
        return True


if __name__ == "__main__":
    exp = Experimento(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        read(Path(sys.argv[3])) if len(sys.argv) > 3 else None,
    )
    if exp.adquirir():
        exp.destino()
