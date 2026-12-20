"""Corrector independiente de IV y V para las tareas sintéticas."""
from itertools import groupby


def ordered_cover(case, gap):
    # Encode gaps on a doubled lattice for overlaps-only. This differs from
    # the acquired greedy interval implementation.
    scale = 1 if gap else 2
    active = sorted({p for lo, hi in case for p in range(lo * scale, hi * scale + 1)})
    runs = [list(group) for _, group in groupby(enumerate(active), lambda item: item[1] - item[0])]
    return [[r[0][1] // scale, r[-1][1] // scale] for r in runs]


def oracle(task, case):
    op, policy = task.operation, task.policy
    if op == "interval":
        return ordered_cover(case, policy == "adjacent")
    if op in {"balance","compose"}:
        names = {item[0] for item in case}
        balances = {name: sum(row[1] for row in case if row[0] == name) for name in names}
        allowed = {"nonzero":lambda n:n!=0,"positive":lambda n:n>0,"threshold":lambda n:n>=3}[policy]
        if op == "balance":
            return {k:v for k,v in balances.items() if allowed(v)}
        return {k:[v,ordered_cover([(a,b) for name,_,a,b in case if name==k],False)]
                for k,v in balances.items() if allowed(v)}
    if op == "window":
        values, width = case
        prefix = [0]
        for elem in values:
            prefix.append(prefix[-1]+elem)
        sums = [prefix[j+width]-prefix[j] for j in range(len(values)-width+1)]
        return (max if policy=="max" else min)(sums)
    if op == "rank":
        groups = groupby(sorted(case,key=lambda pair:-pair[1]),key=lambda pair:pair[1])
        return [name for _,group in groups for name in sorted((item[0] for item in group),reverse=policy=="reverse")]
    if op == "graph":
        edges,start,end = case
        if policy == "undirected":
            edges = [*edges,*[[b,a] for a,b in edges]]
        distance = {start:0}
        remaining = {tuple(x) for x in edges}
        for _ in range(len(remaining)+1):
            if end in distance:
                return distance[end]
            reachable = {(b,distance[a]+1) for a,b in remaining if a in distance and b not in distance}
            if not reachable:
                break
            distance.update(dict(sorted(reachable,key=lambda p:-p[1])))
        return -1
    raise ValueError(op)


def transformed(task, sample):
    if task.operation == "window":
        return [list(reversed(sample[0])),sample[1]]
    if task.operation == "graph":
        return [list(reversed(sample[0])),sample[1],sample[2]]
    return list(reversed(sample))


DRIVER = """
if __name__ == "__main__":
    import json as _arandu_json
    import sys as _arandu_sys
    print(_arandu_json.dumps([solve(_arandu_case) for _arandu_case in _arandu_json.load(_arandu_sys.stdin)]))
"""


def publish_code(code):
    return (code.rstrip() + "\n\n" + DRIVER).encode()
