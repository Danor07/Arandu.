import csv
import json
import sys
import unittest
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from laboratorio import sha
from selector import paths, separation


def data(f):
    return json.loads((ROOT / f).read_text())


def read(f):
    with (ROOT / f).open() as fp:
        return list(csv.DictReader(fp))


class TestXII(unittest.TestCase):
    def test_huella(self):
        for folder, seal in [("resultados", "congelado"), ("contraste", "cierre")]:
            for name, h in data(f"{folder}/{seal}.json").items():
                self.assertEqual(sha(ROOT / folder / name), h)
        for name, h in data("resultados/protocolo.json")["huellas"].items():
            self.assertEqual(sha(ROOT / name), h)
        for name, h in data("contraste/previo.json").items():
            self.assertEqual(sha(ROOT / "extension" / name), h)

    def test_entradas(self):
        for f in ("consulta", "grupos", "texto"):
            examples = [
                data("resultados/publicas.json")[0][f],
                data("resultados/auditoria.json")[0][f],
                data("contraste/reserva.json")[0][f],
            ]
            self.assertEqual([len(batch) for batch in examples], [16, 128, 128])
            self.assertEqual(
                len({json.dumps(x) for batch in examples for x in batch}), 272
            )

    def test_empate(self):
        base = {"a": [1, 2], "b": [1, 2]}
        for policy in ["ACTIVA", "FIJA", "CONFIRMA", "AZAR"]:
            for r in paths(base, [[], [1]], [1, 2].__getitem__, policy, 2):
                self.assertIsNone(r["elegido"])

    def test_consulta(self):
        base = {"a": [0, 2, 1], "b": [0, 1, 0], "c": [1, 0, 1]}
        self.assertEqual(separation(base, 1), 3)
        asked = []

        def ask(i):
            asked.append(i)
            return base["b"][i]

        (r,) = paths(base, [[], [1], [2]], ask, "ACTIVA", 2)
        self.assertEqual(asked, [1])
        self.assertEqual(r["elegido"], "b")
        (s,) = paths(base, [[], [1], [2]], ask, "CONFIRMA", 1)
        self.assertIsNone(s["elegido"])

    def test_azar(self):
        base = {"a": [1, 1, 0], "b": [1, 1, 2]}
        d = list(paths(base, [[0], [1], [2]], [1, 1, 0].__getitem__, "AZAR", 2))
        self.assertEqual(
            sum(Fraction(*r["peso"]) for r in d if r["elegido"]), Fraction(2, 3)
        )

    def test_trazas(self):
        xs, old, new = data("resultados/publicas.json")
        masses = Counter()
        with (ROOT / "resultados/decisiones.jsonl").open() as f:
            for line in f:
                r = json.loads(line)
                b, fam, t, p, h = (
                    r[k] for k in ("bloque", "familia", "tarea", "politica", "tope")
                )
                seen = r["indices"]
                assert len(set(seen)) == len(seen) <= h
                surviving = {
                    n
                    for n, v in old[fam].items()
                    if not (b == "retirada" and n == t)
                    and all(v[j] == new[fam][t][j] for j in seen)
                }
                self.assertEqual(surviving, set(r["restantes"]))
                if r["elegido"]:
                    self.assertEqual(surviving, {r["elegido"]})
                masses[b, fam, t, p, h] += Fraction(*r["peso"])
        self.assertEqual(len(masses), 1027)
        self.assertEqual(set(masses.values()), {1})

    def test_frontera(self):
        xs, a, b = data("resultados/publicas.json")
        _, c, d = data("resultados/auditoria.json")
        self.assertEqual(a["texto"]["pluralize"], b["texto"]["pluralize"])
        self.assertNotEqual(c["texto"]["pluralize"], d["texto"]["pluralize"])
        self.assertEqual(b["texto"]["unwrap_text*"], a["texto"]["unwrap_text"])
        self.assertNotEqual(c["texto"]["unwrap_text"], d["texto"]["unwrap_text*"])

    def test_falsacion(self):
        rows = read("contraste/casos.csv")
        self.assertEqual(len(rows), 327)
        for b in ["completa", "retirada", "cambio", "previo"]:
            q = [
                {
                    r["tarea"]: r["consultas"]
                    for r in rows
                    if r["bloque"] == b and r["politica"] == p
                }
                for p in ["CONFIRMA", "REFUTA", "SIN_PESO"]
            ]
            self.assertEqual(q[0], q[1])
            self.assertEqual(q[0], q[2])
        self.assertEqual(
            len(
                [
                    r
                    for r in rows
                    if r["bloque"] == "cambio"
                    and r["politica"] == "REFUTA"
                    and r["resultado"] == "falso_positivo"
                ]
            ),
            2,
        )


if __name__ == "__main__":
    unittest.main()
