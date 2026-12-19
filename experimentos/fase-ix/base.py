import ast
import hashlib
import json
import re
import subprocess
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REVS = {
    "b0": "2adf15c735396b10e5050072babba0c319766726",
    "b1": "4332b35a278d694f30c99881faa61cde695c7a96",
    "h0": "a759dd9ca8fbd6366eff09ab7a45d3104a8e548c",
    "h1": "fedf432b5bd7751b3417447b647e43aa2ac7507d",
}
TASKS = list(
    zip(
        "bhbhbhbh",
        [
            "strip_ansi",
            "ordinal",
            "is_uuid",
            "intcomma",
            "parse_int_list",
            "apnumber",
            "format_int_list",
            "fractional",
        ],
    )
)
MODULE = {"b": "boltons.strutils", "h": "humanize.number"}


def dump(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True)


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def save(p, x):
    tmp = p.with_suffix(".tmp")
    tmp.write_text(dump(x) + "\n")
    tmp.replace(p)


def read(p):
    return json.loads(p.read_text())


def verify(src):
    for k, v in REVS.items():
        if subprocess.check_output(
            ["git", "-C", src / k, "rev-parse", "HEAD"], text=True
        ).strip() != v or subprocess.check_output(
            ["git", "-C", src / k, "status", "--porcelain"]
        ):
            raise ValueError(k)


def package(src, k):
    return src / k / ("src" if k[0] == "h" else "") / MODULE[k[0]].split(".")[0]


def module(k):
    return MODULE[k[0]].split(".")[1] + ".py"


def info(src, k, n):
    tree = ast.parse((package(src, k) / module(k)).read_text())
    f = next(f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == n)
    imports = "\n".join(
        ast.unparse(t) for t in tree.body if isinstance(t, (ast.Import, ast.ImportFrom))
    )
    doc = ast.get_docstring(f)
    for a in f.args.args + f.args.kwonlyargs + f.args.posonlyargs:
        a.annotation = None
    return {
        "signature": f"def {n}({ast.unparse(f.args)}):",
        "doc": doc,
        "imports": imports,
    }


def messages(src, k, n, repair=None):
    data = info(src, k, n)
    user = f'Module {MODULE[k[0]]}, Python 3.14. Available imports:\n{data["imports"]}\n\n{data["signature"]}\n    """{data["doc"]}"""'
    if repair:
        body, failures = repair
        user += (
            "\nFix the previous implementation. Preserve the public contract. Previous body:\n"
            + body
            + "\nPublic counterexamples (expected vs observed):\n"
            + dump(failures[:4])[:1400]
        )
    return [
        {
            "role": "system",
            "content": "Complete a single masked function. Output only Python statements for its body, no docstring, no markdown. You may import standard library modules inside the function. Never import the target package. Respect exact result types and edge cases.",
        },
        {"role": "user", "content": user},
    ]


def initial(src):
    return {
        k + str(i) + "-" + n: messages(src, k + str(i), n)
        for i in range(2)
        for k, n in (TASKS if i == 0 else TASKS[::-1])
    }


def body(raw, n):
    block = re.search(r"```(?:python|py)?[ \t]*\n([\s\S]*?)```", raw)
    code = textwrap.dedent((block[1] if block else raw).strip("\n")).strip()
    try:
        nodes = ast.parse(code).body
        if (
            len(nodes) == 1
            and isinstance(nodes[0], ast.FunctionDef)
            and nodes[0].name == n
        ):
            code = "\n".join(ast.unparse(t) for t in nodes[0].body)
    except SyntaxError:
        pass
    return code
