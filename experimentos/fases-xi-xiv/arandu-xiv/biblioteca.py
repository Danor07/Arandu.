"""Versioned operator routing. Reuse only frozen code obtained in a prior task."""
from hashlib import sha256



def sha(text):
    return sha256(text.encode()).hexdigest()


def options(task, state):
    # Derive availability by verified contract and publication, never by scorer.
    latest = {record["key"]:record for record in state["caps"]}
    out = {}
    if task.key in latest:
        out["exact"] = [latest[task.key]]
    if task.operation == "interval" and task.policy == "adjacent" and "interval:strict" in latest:
        out["parameter"] = [latest["interval:strict"]]
    if task.operation == "balance" and task.policy in {"positive","threshold"} and "balance:nonzero" in latest:
        out["adaptation"] = [latest["balance:nonzero"]]
    if task.operation == "compose" and "interval:strict" in latest and "balance:nonzero" in latest:
        out["composition"] = [latest["interval:strict"],latest["balance:nonzero"]]
    return out


def plan(task, state):
    available = options(task,state)
    if task.wording == "conflict":
        return "abstain","conflict_veto",available
    if not available:
        return "abstain","missing_dependency",available
    if task.wording == "ambiguous":
        return "abstain","needs_review",available
    return next(iter(available)),"verified_recipe",available


def assemble(task, route, dependencies, load_artifact, *, drop=None):
    code = [load_artifact(record["sha256"]) for record in dependencies]
    if route == "exact":
        return code[0]
    # The acquired solvers execute as isolated namespaces inside the candidate sandbox.
    declarations = []
    for i,source in enumerate(code):
        if route=="composition" and i==drop:
            continue
        declarations += [f"_ns{i} = {{}}",f"exec(compile({source!r}, '<frozen-{i}>', 'exec'), _ns{i})",
                         f"_cap{i} = _ns{i}['solve']"]
    if route == "parameter":
        body = """    merged = []
    for start, end in _cap0(case):
        if merged and start <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged"""
    elif route == "adaptation":
        test = "v > 0" if task.policy=="positive" else "v >= 3"
        body = f"    return {{k:v for k,v in _cap0(case).items() if {test}}}"
    elif route == "composition":
        balances = "_cap1([(name,quantity) for name,quantity,_,_ in case])"
        if drop==1:
            balances = "{name:quantity for name,quantity,_,_ in case}"
        ordered = "sorted(group)" if drop==0 else "_cap0(group)"
        test = {"nonzero":"value != 0","positive":"value > 0","threshold":"value >= 3"}[task.policy]
        body = f"""    balances = {balances}
    selected = {{name:value for name,value in balances.items() if {test}}}
    return {{name:[value,{ordered}] for name,value in selected.items()
            for group in [[[start,end] for other,_,start,end in case if other==name]]}}"""
    else:
        raise ValueError(route)
    return "\n".join(declarations) + "\n\ndef solve(case):\n" + body + "\n"


def notes_for(task, state):
    rank = lambda n:(n["key"]==task.key,n["operation"]==task.operation,n["task"])
    relevant = sorted(state["notes"],key=rank,reverse=True)
    return [n for n in relevant if n["operation"]==task.operation][:2]


def new_state():
    return {"notes":[],"caps":[],"streams":{},"invalidations":[]}
