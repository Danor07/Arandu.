"""Datos públicos y extracción sin cargar el cuerpo objetivo en los mensajes."""

import ast
import hashlib
import json
import re
import subprocess
import textwrap
from pathlib import Path

VERSION_REGLAS = 1
COMMITS = [
    "4998a257373f36e91edef7324572ed8df10f39d1",
    "8c1a6ef241b51ff055e89219f050ccf4f15f37f6",
]
NOMBRES = "tail nth all_equal first_true sliding_window take dotproduct reshape polynomial_eval totient".split()
MOD = Path("more_itertools/recipes.py")
SISTEMA = "Complete the masked Python function in more_itertools.recipes. Return only the Python statements inside its body, without a docstring, markdown or explanation. Use only the standard library. Preserve public behavior and iterator semantics. Never import more_itertools."


def huella(x):
    return hashlib.sha256(x.encode()).hexdigest()


def guardar(p, x):
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(x, ensure_ascii=False, sort_keys=True) + "\n")
    tmp.replace(p)


def leer(p):
    return json.loads(p.read_text())


def verificar(repo, i):
    ref = subprocess.check_output(
        ["git", "-C", repo, "rev-parse", "HEAD"], text=True
    ).strip()
    if ref != COMMITS[i] or subprocess.check_output(
        ["git", "-C", repo, "status", "--porcelain", "--", "more_itertools", "tests"]
    ):
        raise ValueError("Se requiere la versión limpia " + COMMITS[i])


def contrato(repo, n):
    m = ast.parse((repo / MOD).read_text())
    fn = next(x for x in m.body if isinstance(x, ast.FunctionDef) and x.name == n)
    firma = f"def {n}({ast.unparse(fn.args)}):"
    doc = ast.get_docstring(fn)
    imports = "\n".join(
        ast.unparse(x) for x in m.body if isinstance(x, (ast.Import, ast.ImportFrom))
    )
    return firma, doc, imports


def mensaje(repo, n):
    f, d, i = contrato(repo, n)
    return [
        {"role": "system", "content": SISTEMA},
        {
            "role": "user",
            "content": f'Module imports:\n{i}\n\n{f}\n    """{d}"""\n    # implement here',
        },
    ]


def cuerpo(raw, n):
    fence = re.search(r"```(?:python|py)?[ \t]*\n([\s\S]*?)```", raw)
    code = textwrap.dedent((fence[1] if fence else raw).strip("\n")).strip()
    try:
        nodes = ast.parse(code).body
        if (
            len(nodes) == 1
            and isinstance(nodes[0], ast.FunctionDef)
            and nodes[0].name == n
        ):
            code = "\n".join(ast.unparse(x) for x in nodes[0].body)
    except SyntaxError:
        pass
    return code
