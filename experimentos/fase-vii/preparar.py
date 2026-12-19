import ast
import csv
import hashlib
import json
import random
import sys
import time
from pathlib import Path

root = Path(__file__).resolve().parent
rules = root.parent / "compuerta-v3"
sys.path.insert(0, str(rules))
for line in (rules / "REGLAS.sha256").read_text().splitlines():
    h, n = line.split()
    assert hashlib.sha256((rules / n).read_bytes()).hexdigest() == h
from compuertas import decide


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"))


def digest(x):
    return hashlib.sha256(dump(x).encode()).hexdigest()


def save(p, x):
    p.write_text(dump(x) + "\n")


def table(path, rows):
    path.with_suffix(".jsonl").write_text("".join(dump(r) + "\n" for r in rows))
    with path.with_suffix(".csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def create(repo):
    jobs = []
    for i, seed in enumerate([71, 83, 97]):
        rng = random.Random(seed)
        for j, mode in enumerate(["missing", "changed", "full", "unavailable"]):
            name = f"p{i}{j}"
            kind = (i + j) % 3
            limit = rng.randint(2, 5)
            key = ["minimum", "maxLength", "minItems"][kind]
            typ = ["integer", "string", "array"][kind]
            vals = [
                [n, "x" * n, [0] * n][kind]
                for n in [limit - 2, limit - 1, limit, limit + 1, limit + 2]
            ] + [None]
            rng.shuffle(vals)
            current = {"type": typ, key: limit}
            legacy = {"type": typ, key: limit + 2}
            shown = [{"type": typ}, legacy, current, {"type": typ}][j]
            files = [("old", 1, legacy)]
            if j != 3:
                files.append(("new", 2, current))
            for suffix, v, s in files:
                (repo / f"{name}{suffix}.py").write_text(
                    f"def rules_{name}{suffix}():\n    return {repr(dict(target=name, version=v, schema=s))}\n"
                )
            imports = "".join(
                f"from {name}{k} import rules_{name}{k}\n" for k, *_ in files
            )
            calls = ", ".join(f"rules_{name}{k}()" for k, *_ in files)
            (repo / f"{name}bindings.py").write_text(
                imports + f"def load_{name}():\n    return [{calls}]\n"
            )
            (repo / f"{name}.py").write_text(
                f"from {name}bindings import load_{name}\ndef use_{name}():\n    return load_{name}()\n"
            )
            jobs.append(
                dict(
                    name=name,
                    seed=seed,
                    mode=mode,
                    inputs=vals,
                    visible=shown,
                    version=2,
                    manifest={k: digest(v) for k, v in current.items()},
                )
            )
    return jobs


def retrieve(repo, adj, name):
    files = {name + ".py"}
    if adj is None:
        files = {p.name for p in repo.glob("*.py")}
    else:
        for _ in range(2):
            files = files.union(*(adj.get(f, set()) for f in files))
    result = []
    for f in sorted(files):
        for node in ast.walk(ast.parse((repo / f).read_text())):
            if isinstance(node, ast.Return) and isinstance(node.value, ast.Dict):
                record = ast.literal_eval(node.value)
                if record["target"] == name:
                    result.append(record)
    return result


env = "Use JSON Schema Draft 7. Validate each input independently. Use version 2 evidence over the visible schema if available."
form = "Return only a JSON array of booleans in input order."


def prompt(t, s, refs):
    return "\n".join(
        [
            env,
            form,
            "Target: " + t["name"],
            "Visible: " + dump(s),
            "Evidence: " + dump(refs),
            "Inputs: " + dump(t["inputs"]),
        ]
    )


def gate(t, s):
    raw = prompt(t, s, []).encode()
    facts = json.loads(raw.decode().splitlines()[3][9:])
    checks = [
        dict(
            id=k,
            status="unknown"
            if k not in facts
            else "covered"
            if digest(facts[k]) == t["manifest"].get(k)
            else "contradicted",
        )
        for k in sorted(set(facts) | set(t["manifest"]))
    ]
    audit = dict(
        prompt_sha256=hashlib.sha256(raw).hexdigest(),
        runtime={
            k: [dict(id=k, source="ticket", evidence=[v])]
            for k, v in [("forma_transporte", form), ("entorno_alcance", env)]
        },
        cases=[
            dict(
                case="classification",
                predicate=env in raw.decode(),
                code=form in raw.decode(),
                scope_verified=True,
            )
        ],
    )
    return decide(
        audit, raw, "codigo", "json", dict(checks=checks, exhaustiveness="unknown")
    )


def plan(t, arm, repo, adj):
    start = time.monotonic()
    s = t["visible"].copy()
    refs = []
    before = after = None
    found = []
    changed = []
    if arm == "GRAPHIFY":
        refs = retrieve(repo, adj, t["name"])
    if arm in ("SELF-REPAIR", "GATED"):
        before = after = gate(t, s)
        if arm == "SELF-REPAIR" and before["state"] != "OPEN":
            found = retrieve(repo, adj, t["name"])
            for c in before["coverage"]["checks"]:
                if c["status"] == "covered":
                    continue
                k = c["id"]
                for r in found:
                    if (
                        r["version"] == t["version"]
                        and k in r["schema"]
                        and digest(r["schema"][k]) == t["manifest"].get(k)
                    ):
                        s[k] = r["schema"][k]
                        changed.append(k)
                        break
            after = gate(t, s)
    text = prompt(t, s, refs) if after is None or after["state"] == "OPEN" else None
    return dict(
        id=t["name"] + "-" + arm,
        arm=arm,
        name=t["name"],
        before=before,
        after=after,
        schema=s,
        changed=changed,
        refs=refs or found,
        prompt=text,
        seconds=time.monotonic() - start,
    )
