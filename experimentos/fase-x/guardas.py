import ast
import builtins
import collections
import sys
import textwrap

from piloto import extract


def transfer(text, name, old):
    sig, _, _, tree = extract(text, name)
    fn = ast.parse(sig + "\n    pass").body[0]
    first = fn.args.args[0].arg
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    patterns = collections.defaultdict(set)
    for n, f in functions.items():
        if n.startswith("_") or not f.args.args or f.args.args[0].arg != first:
            continue
        for node in ast.walk(f):
            if (
                not isinstance(node, ast.If)
                or len(node.body) != 1
                or not isinstance(node.body[0], ast.Return)
            ):
                continue
            v = node.body[0].value
            if not (
                isinstance(v, ast.Call)
                and isinstance(v.func, ast.Name)
                and v.func.id.startswith("_")
                and v.func.id in functions
            ):
                continue
            branch = ast.If(test=node.test, body=node.body, orelse=[])
            ids = {x.id for x in ast.walk(branch) if isinstance(x, ast.Name)}
            imports = ids - {first, v.func.id} - set(dir(builtins))
            names = {
                a.name
                for stmt in f.body
                if isinstance(stmt, ast.Import)
                for a in stmt.names
                if not a.asname
            }
            if first not in ids or not imports <= (sys.stdlib_module_names & names):
                continue
            prefix = "".join("import " + x + "\n" for x in sorted(imports))
            code = (
                prefix
                + "try:\n"
                + textwrap.indent(ast.unparse(branch), "    ")
                + "\nexcept (TypeError, ValueError, OverflowError):\n    pass\n"
            )
            patterns[code].add(n)
    candidates = [
        (code, sorted(sources))
        for code, sources in patterns.items()
        if len(sources) >= 3
    ]
    if len(candidates) != 1:
        return None
    code, sources = candidates[0]
    return dict(code=code + old, sources=sources)
