import ast
import csv
import re
import sys
import textwrap
from pathlib import Path

from aislado import run
from guardas import transfer
from piloto import ARMS, CONTROLS, MOD, ROOT, TASKS, dump, read, save, verify


def parse(raw, name):
    fence = re.search(r"(?m)^```(?:python|py)?[ \t]*\n([\s\S]*?)^```[ \t]*$", raw)
    code = textwrap.dedent((fence[1] if fence else raw).strip("\n")).strip()
    try:
        nodes = ast.parse(code).body
        if (
            len(nodes) == 1
            and isinstance(nodes[0], ast.FunctionDef)
            and nodes[0].name == name
        ):
            code = "\n".join(ast.unparse(x) for x in nodes[0].body)
        compile(
            "def candidate():\n" + textwrap.indent(code, "    "), "candidate", "exec"
        )
        return code, True
    except SyntaxError:
        return "raise NotImplementedError", False


def table(p, rows):
    with p.with_suffix(".csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    p.with_suffix(".jsonl").write_text("".join(dump(r) + "\n" for r in rows))


def grade(src, plan, answers, out):
    verify(src)
    hashes = read(plan / "huellas.json")
    plans = read(plan / "planes.json")
    assert len(answers) == 24 and {k: v["prompt"] for k, v in answers.items()} == hashes
    out.mkdir()
    memory = read(ROOT / "memoria.json")
    all_code = {}
    guards = {}
    for n, k in TASKS.items():
        choice = transfer((src / k / MOD[k]).read_text(), n, memory[n])
        if choice:
            guards[n] = choice
        all_code[n] = {"REUSE": (memory[n], True)}
        for a in ARMS:
            all_code[n][a] = parse(answers[n + "-" + a]["answer"], n)
        if choice:
            all_code[n]["GUARD"] = (choice["code"], True)
    save(out / "candidatos.json", all_code)
    save(out / "guardas.json", guards)
    print("Guardas congeladas", list(guards), flush=True)
    rows = []
    logs = {}
    economic = []
    for n, candidates in all_code.items():
        ref = run(src, n, None)
        mask = run(src, n, "raise NotImplementedError")
        logs[n] = dict(ref=ref, mask=mask)
        if not (
            ref["rc"] == 0
            and ref["data"]
            and ref["data"][0] == ref["data"][1] > 0
            and mask["rc"] == 1
            and mask["data"]
            and mask["data"][1] == ref["data"][1]
        ):
            raise ValueError((n, ref, mask))
        for a, (code, syntax) in candidates.items():
            r = run(src, n, code)
            logs[n][a] = r
            passed = (r["data"] or [0])[0]
            m = answers.get(n + "-" + a, {})
            t = m.get("tokens", {})
            entry = dict(
                name=n,
                control=n in CONTROLS,
                arm=a,
                correct=syntax and r["rc"] == 0 and r["data"] == ref["data"],
                passed=passed,
                total=ref["data"][1],
                syntax=syntax,
                finish=m.get("finish"),
                input=t.get("input", 0),
                output=t.get("output", 0),
                inference_s=m.get("seconds", 0),
                grade_s=r["seconds"],
            )
            rows.append(entry)
        for penalty, d in plans[n]["decisions"].items():
            row = next(r for r in rows if r["name"] == n and r["arm"] == d["action"])
            economic.append(
                dict(
                    **row,
                    penalty=int(penalty),
                    loss=d["loss"][d["action"]],
                    probe_s=plans[n]["probe_s"],
                    retrieval_s=plans[n]["retrieval_s"],
                )
            )
        save(out / "logs.json", logs)
    table(out / "resultados", rows)
    table(out / "economia", economic)
    for row in rows:
        print(row["name"], row["arm"], row["passed"], row["total"])


if __name__ == "__main__":
    grade(
        Path(sys.argv[1]), Path(sys.argv[2]), read(Path(sys.argv[3])), Path(sys.argv[4])
    )
