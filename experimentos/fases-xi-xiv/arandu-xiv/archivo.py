"""Adaptación local de V para releer los 13 artefactos sin abrir el motor."""
import json
from biblioteca import sha


def load(path):
    return json.loads(path.read_text())


def dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def get(root, digest):
    body = load(root / "artefactos.json")[digest]
    if sha(body) != digest:
        raise ValueError("Artefacto alterado")
    return body
