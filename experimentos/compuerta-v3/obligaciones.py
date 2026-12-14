"""Identify scoped behavioral obligations in public docstrings and literal examples."""
import re

from extractor_v2 import coverage as earlier, normalized
from ejemplos import partition_examples


# Each entry has separate source and prompt witnesses. Headings and signatures
# do not establish that the prompt states the behavior of a branch.
PATTERNS = {
    "estricto_rechaza_fragmento": (
        r"(?:not divisible|shorter than).{0,130}\bstrict\b.{0,60}\btrue\b.{0,60}\bValueError\b",
        r"\bstrict\s*=\s*True\b[^.]{0,150}(?:shorter|divisible)[^.]{0,120}\braise ValueError\b"
        r"|\bshort\b[^.]{0,100}\bstrict\s+(?:is\s+)?True\b[^.]{0,85}\braise ValueError\b",
    ),
    "vacio_devuelve_default": (
        r"\b(?:return\s+\*?default|or\s+\*?default)[^.]{0,55}\b(?:empty|zero items)\b"
        r"|\b(?:empty|zero items)\b[^.]{0,55}\breturn\s+\*?default",
        r"\bempty\b[^.]{0,110}\b(?:explicit(?:ly)?\s+(?:supplied\s+)?default|default\s+is\s+(?:explicitly\s+)?supplied)"
        r"[^.]{0,70}\breturn (?:it|the default)\b",
    ),
    "none_relleno_indefinido": (
        r"\bif\s+\*?\w+\*?\s+is\s+`*None`*[^.]{0,100}\bindefinitely\b",
        r"\bif\s+\w+\s+is\s+None\b[^.]{0,100}\bindefinitely\b",
    ),
    "tope_de_divisiones": (
        r"\bat most\s+\*?maxsplit\*?\s+splits?\b",
        r"\bat most\s+maxsplit\s+(?:splits?|boundaries)\b",
    ),
    "excepcion_longitudes_distintas": (
        r"\braise\b.{0,85}\b(?P<exception>[A-Z]\w*Error)\b.{0,100}\b(?:same length|unequal|different lengths)\b",
        r"\b(?:unequal|different) lengths\b[^.]{0,100}\braise\b[^.]{0,65}\b{exception}\b",
    ),
}


def describe(identity,source,observed):
    return {"id": identity, "status": "covered" if observed else "unknown",
            "doc_witness": source, "prompt_witness": observed}


def coverage(prompt,doc,target):
    baseline=earlier(prompt,doc,target)
    source=normalized(doc)
    # Strip the Python signature, which can mention a default without saying
    # what happens when that default is used.
    text=normalized("\n".join(prompt.splitlines()[1:]))
    checks=baseline["checks"]
    for name,(pattern,probe) in PATTERNS.items():
        origin=re.search(pattern,source,re.I)
        if origin:
            if origin.groupdict():
                probe=probe.replace("{exception}",re.escape(origin.group("exception")))
            witness=re.search(probe,text,re.I)
            checks.append(describe(name,origin[0],witness[0] if witness else None))

    # Reuse the literal doctest evaluator with a different expected relation:
    # observe stride-based partitions independently of ticket or function name.
    cyclic=next(partition_examples(doc,target,mode="cyclic"),None)
    if cyclic:
        witness=re.search(r"\b(?:cyclically|round[- ]robin)\b",text,re.I)
        checks.append(describe("distribucion_ciclica",cyclic,witness[0] if witness else None))
    return baseline
