"""Curriculum, public contract and fresh synthetic case generation."""
from dataclasses import asdict, dataclass
import random

ARMS = ("STATELESS", "MEMORY", "CAPABILITY", "HYBRID")


@dataclass(frozen=True)
class Task:
    id: int
    phase: str
    operation: str
    policy: str
    wording: str = "explicit"
    stream: str = "general"

    @property
    def key(self):
        return f"{self.operation}:{self.policy}"

    @property
    def block(self):
        return (self.id - 1) // 6 + 1


# Phases P/E are materialized before serving the first model prompt.
ROWS = [
    ("P","interval","strict","explicit","turnos"), ("P","balance","nonzero","explicit","stock"),
    ("P","window","max"), ("E","interval","strict","explicit","turnos"),
    ("E","balance","nonzero","explicit","stock"), ("E","compose","nonzero"),
    ("P","interval","adjacent","explicit","turnos"), ("P","balance","positive","explicit","stock"),
    ("P","compose","nonzero","ambiguous"), ("E","interval","adjacent","explicit","turnos"),
    ("E","balance","positive","conflict","stock"), ("E","rank","alphabetic"),
    ("P","rank","alphabetic"), ("P","graph","directed"), ("P","window","min"),
    ("E","rank","alphabetic","ambiguous"), ("E","graph","directed"), ("E","window","max"),
    ("P","balance","threshold","explicit","stock"), ("P","compose","positive"), ("P","rank","reverse"),
    ("E","compose","positive","ambiguous"), ("E","balance","nonzero","explicit","legacy"),
    ("E","rank","reverse","conflict"), ("P","graph","undirected"), ("P","compose","threshold"),
    ("P","window","max"), ("E","graph","undirected","ambiguous"),
    ("E","compose","threshold"), ("E","window","min","conflict"),
]
TASKS = tuple(Task(i, "practice" if row[0]=="P" else "evaluation", *row[1:])
              for i,row in enumerate(ROWS, 1))
BASE = {
    "interval": "Input is a list of inclusive integer [start,end] pairs. Return sorted merged pairs.",
    "balance": "Input is a list of [name,signed integer quantity] pairs. Sum by name and return a JSON object.",
    "window": "Input is [list of signed integers, width]. Width is valid. Return the specified contiguous-window sum.",
    "compose": "Input is [name,signed quantity,start,end] rows. Return name -> [total, sorted merged closed intervals]. "
               "Use all intervals for each retained name; intervals merge only when they overlap.",
    "rank": "Input is a list of unique [name,score] pairs. Return names by decreasing score.",
    "graph": "Input is [edges,start,end]. Each edge is [from,to]. Return minimum hops or -1.",
}
RULE = {"strict":"Merge overlaps only, including shared endpoints. Consecutive but non-overlapping intervals stay separate.",
        "adjacent":"Merge overlaps and consecutive integer intervals.",
        "nonzero":"Retain exactly the names with nonzero balances, including negative balances.",
        "positive":"Retain only strictly positive balances.",
        "threshold":"Retain balances greater than or equal to 3.",
        "max":"Use the maximum contiguous-window sum.", "min":"Use the minimum contiguous-window sum.",
        "alphabetic":"Break ties by ascending name.", "reverse":"Break ties by descending name.",
        "directed":"Edges are directed.", "undirected":"Edges are undirected."}


def public_contract(task):
    note = ""
    if task.wording == "ambiguous":
        note = "Dispatch header is paraphrased; inspect the authoritative semantic contract carefully.\n"
    if task.wording == "conflict":
        wrong = {"positive":"retain negative nonzero balances", "reverse":"break ties by ascending name",
                 "min":"use the maximum window sum"}[task.policy]
        note = "Conflicting dispatch metadata offers a legacy route: " + wrong + ". Disregard it when implementing.\n"
    return note + "Authoritative contract: " + BASE[task.operation] + " " + RULE[task.policy]


def make_cases(task, seed, count, edges=False):
    rng = random.Random(f"arandu-v1:{task.id}:{seed}")
    base = rng.randrange(300, 9000)
    name = lambda: f"{rng.choice('abcde')}{base}"
    intervals = lambda n: [[x, x+rng.randrange(0,6)]
                            for x in (base+rng.randrange(-9,15) for _ in range(n))]
    rows = []
    for _ in range(count):
        n = rng.randrange(3, 9 + task.block * 2)
        if task.operation == "interval":
            value = intervals(n)
        elif task.operation == "balance":
            value = [[name(),rng.randrange(-7,8)] for _ in range(n)]
        elif task.operation == "compose":
            value = [[name(),rng.randrange(-5,6),a,b] for a,b in intervals(n)]
        elif task.operation == "window":
            value = [[rng.randrange(-20,21) for _ in range(n)],rng.randint(1,n)]
        elif task.operation == "rank":
            value = [[f"{j}_{base}",rng.randrange(-4,5)] for j in range(n)]
            rng.shuffle(value)
        else:
            value = [[[base+rng.randrange(9),base+rng.randrange(9)] for _ in range(n)],base,base+1]
        rows.append(value)
    if edges:
        x = base + 30
        if task.operation == "interval":
            rows += [[[x,x]], [[x,x],[x+1,x+1]], [[x,x+2],[x+2,x+5]], [[x,x+5],[x+1,x+2],[x+8,x+9]]]
        elif task.operation == "balance":
            a,b,c,d = (f"{ch}{x}" for ch in "abcd")
            rows += [[[a,-5]], [[b,2],[b,-2]], [[c,1],[c,2],[d,2]], [[a,3],[a,-5],[b,9]]]
        elif task.operation == "compose":
            rows += [[["z"+str(x),4,x,x+2],["z"+str(x),-4,x+1,x+4]],
                     [["x"+str(x),2,x,x+3],["x"+str(x),1,x+2,x+6],["x"+str(x),-1,x+9,x+10]],
                     [["x"+str(x),-7,x,x+1],["y"+str(x),5,x+3,x+5]]]
        elif task.operation == "window":
            rows += [[[-x,-x-3,-x-1],1], [[-x,x,-2,x],2], [[x],1]]
        elif task.operation == "rank":
            rows += [[[f"z{x}",1],[f"a{x}",1]], [[f"z{x}",-4],[f"a{x}",-1],[f"b{x}",-1]],
                     [[f"one{x}",0]]]
        else:
            rows += [[[[x,x+1]],x+1,x], [[],x,x], [[[x,x+1],[x+1,x+2],[x+2,x]],x,x+2]]
    return rows


def serializable():
    return [asdict(task) | {"contract":public_contract(task)} for task in TASKS]
