import hashlib
import json
import sys
import tempfile
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAB = ROOT.parent
sys.path[:0] = [

    str(LAB / "arandu-xiii"),
    str(LAB / "arandu-xii"),
    str(LAB),
]
from dataclasses import dataclass

import archivo as v
import tareas as tasks
import oraculo as vv
from biblioteca import assemble, options, sha

OLD = ROOT
STATE = {"caps": v.load(ROOT / "capacidades.json")}
for cap in STATE["caps"]:
    v.get(OLD, cap["sha256"])


def put(p, x):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(x, sort_keys=True, ensure_ascii=False) + "\n")
    tmp.replace(p)


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


@dataclass(frozen=True)
class Job:
    id: int
    operation: str
    policy: str
    wording: str = "explicit"
    version: str = "vigente"
    extra: str = ""

    @property
    def task(self):
        return tasks.Task(
            self.id, "evaluation", self.operation, self.policy, self.wording
        )

    @property
    def contract(self):
        if self.policy == "spread":
            return "Input is [list of signed integers, width]. Valid width. Return the maximum contiguous-window sum minus the minimum contiguous-window sum, both at that width."
        return tasks.public_contract(self.task) + (
            " " + ADD[self.extra] if self.extra else ""
        )


ADD = {
    "case": "Before grouping, normalize all names with str.casefold(). Return normalized keys.",
    "natural": "Names may contain uppercase letters. For ties compare names by (name.casefold(), name) ascending instead of raw name. Return unchanged names.",
    "amount": "Before summing, discard individual quantities with absolute value above 50.",
    "empty": "A list may also be empty. For empty input with width 0 return 0.",
    "loops": "Additionally, ignore every edge whose destination node is a negative integer.",
    "points": "Discard every zero-length interval before merging.",
}
JOBS = [
    Job(1, "interval", "strict"),
    Job(2, "balance", "nonzero", version="incierta"),
    Job(3, "rank", "alphabetic"),
    Job(4, "window", "max"),
    Job(5, "compose", "positive"),
    Job(6, "graph", "undirected", "ambiguous"),
    Job(7, "balance", "threshold", "ambiguous"),
    Job(8, "rank", "reverse", "conflict"),
    Job(9, "window", "spread"),
    Job(10, "balance", "positive", version="cambio", extra="case"),
    Job(11, "rank", "alphabetic", version="incierta", extra="natural"),
    Job(12, "balance", "nonzero", version="incierta", extra="amount"),
    Job(13, "window", "min", version="cambio", extra="empty"),
    Job(14, "graph", "directed", version="incierta", extra="loops"),
    Job(15, "interval", "adjacent", version="cambio", extra="points"),
]


def oracle(j, x):
    if j.policy == "spread":
        a, w = x
        vals = [sum(a[i : i + w]) for i in range(len(a) - w + 1)]
        return max(vals) - min(vals)
    if j.extra == "case":
        x = [[k.casefold(), a] for k, a in x]
    if j.extra == "natural":
        return [n for n, vv0 in sorted(x, key=lambda a: (-a[1], a[0].casefold(), a[0]))]
    if j.extra == "amount":
        x = [[k, vv0] for k, vv0 in x if abs(vv0) <= 50]
    if j.extra == "empty" and not x[0]:
        return 0
    if j.extra == "loops":
        x = [[e for e in x[0] if e[1] >= 0], x[1], x[2]]
    if j.extra == "points":
        x = [a for a in x if a[0] != a[1]]
    return vv.oracle(j.task, x)


def public(j):
    # IDs and seeds in a new namespace, identical format to V.
    data = {}
    seen = set()
    for k, seed, n, edge in [
        ("examples", 1411, 2, False),
        ("public_a", 1422, 8, True),
        ("public_b", 1433, 8, True),
    ]:
        data[k] = []
        for x in tasks.make_cases(j.task, seed, n, edge):
            if sha(json.dumps(x)) not in seen:
                data[k].append(x)
                seen.add(sha(json.dumps(x)))
    return data


def run(code, xs):
    """Solo se monta la solución sintética y el intérprete. Sin red ni repositorio."""
    if not code:
        return None, "missing_solution", 0.0
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "solution.py"
        path.write_bytes(vv.publish_code(code))
        cmd = [
            "bwrap", "--unshare-all", "--new-session", "--die-with-parent",
            "--ro-bind", "/usr", "/usr", "--ro-bind", "/lib", "/lib",
            "--ro-bind-try", "/lib64", "/lib64", "--dev", "/dev",
            "--tmpfs", "/tmp", "--clearenv", "--setenv", "PATH", "/usr/bin",
            "--ro-bind", str(path), "/solution.py", "--", "/usr/bin/prlimit",
            "--cpu=3:3", "--as=536870912:536870912", "--fsize=524288:524288",
            "--", "/usr/bin/python3", "-IBS", "/solution.py",
        ]
        with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
            proc = subprocess.run(cmd, input=json.dumps(xs).encode(), stdout=stdout,
                                  stderr=stderr, timeout=5)
            elapsed = time.monotonic() - start
            if proc.returncode:
                stderr.seek(0)
                error = stderr.read(2200).decode(errors="replace")
                if error.startswith(("bwrap:", "prlimit:")):
                    raise RuntimeError(error)
                return None, error, elapsed
            stdout.seek(0)
            raw = json.loads(stdout.read(524289))
            if not isinstance(raw, list) or len(raw) != len(xs):
                return None, "wrong_output_contract", elapsed
            return raw, None, elapsed


def check(j, code, xs, props=False):
    now = time.monotonic()
    batch = xs + ([vv.transformed(j.task, x) for x in xs[:4]] if props else [])
    raw, err, elapsed = run(code, batch)
    hit = (
        [False] * len(batch)
        if raw is None
        else [
            v.dumps(y) == v.dumps(oracle(j, x)) for y, x in zip(raw, batch, strict=True)
        ]
    )
    return dict(
        ok=all(hit),
        passed=sum(hit),
        total=len(hit),
        checks=hit,
        error=err,
        elapsed=time.monotonic() - now,
    )


def gate(j, code):
    d = public(j)
    a = check(j, code, d["examples"] + d["public_a"], True)
    b = check(j, code, d["public_b"], True) if a["ok"] else None
    return dict(
        ok=bool(b and b["ok"]),
        a=a,
        b=b,
        elapsed=a["elapsed"] + (b["elapsed"] if b else 0),
    )


def candidates(j):
    return {
        k: assemble(j.task, k, a, lambda s: v.get(OLD, s))
        for k, a in options(j.task, STATE).items()
    }
