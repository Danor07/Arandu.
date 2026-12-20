"""Reconstruye las decisiones del bloque A en una copia temporal."""
import json
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import laboratorio
from banco import CAMBIOS, FAMILIAS


def lecturas(nombre):
    def responder(entradas):
        xs, viejas, nuevas = json.loads((ROOT / "resultados" / nombre).read_text())
        assert entradas == xs
        # El orden original deshace la ordenación de claves al guardar JSON.
        for familia, claves in FAMILIAS.items():
            nuevas_claves = claves + [k + "*" for k in CAMBIOS[familia]]
            viejas[familia] = {k: viejas[familia][k] for k in claves}
            nuevas[familia] = {k: nuevas[familia][k] for k in nuevas_claves}
        return viejas, nuevas
    return responder


if __name__ == "__main__":
    out = ROOT / "repeticion"
    with patch.object(laboratorio, "acquire", lecturas("publicas.json")):
        laboratorio.decide(out)
    with patch.object(laboratorio, "acquire", lecturas("auditoria.json")):
        laboratorio.grade(out)
    for name in ["decisiones.jsonl", "resumen.csv", "casos.csv", "contratos.csv"]:
        src = ROOT / "resultados"
        if name == "decisiones.jsonl":
            assert laboratorio.sha(out / name) == json.loads(
                (src / "congelado.json").read_text()
            )[name]
            (out / name).rename(src / name)
        else:
            assert (src / name).read_bytes() == (out / name).read_bytes(), name
