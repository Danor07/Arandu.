import csv
import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from caja import canonical, independent
from experimento import sha, verify
from reglas import features, fit, key, prob, score


def read(file):
    return json.loads((ROOT / file).read_text())


class TestMatriz(unittest.TestCase):
    def test_order(self):
        verify(ROOT / "final")
        self.assertEqual(read("piloto/orden.json"), read("final/orden.json"))
        self.assertEqual(read("resultados/orden.json"), read("final/orden.json"))
        for d in ["contraste", "recurrencia"]:
            self.assertIn(
                sha(ROOT / d / "planes.json"), read(d + "/sello.json").values()
            )

    def test_disjoint(self):
        plans = read("contraste/planes.json")
        for kind, sets in read("final/entradas.json").items():
            all_sets = sets + [b[kind]["entradas"] for b in plans.values()]
            self.assertEqual(len(set(key(x) for v in all_sets for x in v)), 944)

    def test_denominator(self):
        rows = read("final/historial.json")
        self.assertEqual(len(rows), 79)
        with (ROOT / "final/matriz.csv").open() as f:
            for r in csv.DictReader(f):
                self.assertEqual(int(r["n_con"]) + int(r["n_sin"]), 112)
                self.assertEqual(
                    int(r["fallos_con"]) + int(r["fallos_sin"]), sum(rows[r["caso"]])
                )

    def test_expectation(self):
        h, q = score([0, 0, 1], None, 2)
        self.assertAlmostEqual(h, 2 / 3)
        self.assertAlmostEqual(q, 5 / 3)
        self.assertEqual(score([0, 1, 1], [1, 0, 2], 3), (1, 1))

    def test_fit(self):
        t = fit(
            [features(x) for x in [[0], [1], [2], [1, 3], [2, 3], [1, 0]]],
            [1, 1, 1, 0, 0, 0],
            1,
        )
        self.assertGreater(prob(t, features([2])), prob(t, features([2, 3])))

    def test_oracle(self):
        cases = read("final/quix.json")
        self.assertEqual(len(cases), 16)
        for n, rs in cases.items():
            self.assertEqual(len(rs), 208)
            for r in rs:
                a = r["args"]
                self.assertEqual(canonical(n, a, independent(n, a)), r["referencia"])
                self.assertEqual(r["referencia"] != r["observado"], r["difiere"])

    def test_selection(self):
        rows = read("final/orden.json")
        for plan in rows.values():
            for bank, strategies in plan.items():
                for order in strategies.values():
                    self.assertEqual(len(set(order)), 5)
                    self.assertTrue(
                        all(0 <= i < (16 if bank == "base" else 80) for i in order)
                    )

    def test_factor(self):
        x = read("final/entradas.json")["lista"][3]
        b = read("final/evaluacion.json")[1]["consulta"]
        self.assertEqual(
            [sorted(t) == t and len(set(t)) < len(t) for t in x],
            [u != v for u, v in zip(b["is_sorted"][64:], b["is_sorted*"][64:])],
        )

    def test_map(self):
        class Check(HTMLParser):
            count = 0

            def handle_starttag(self, tag, attrs):
                if tag == "button":
                    self.count += 1

        check = Check()
        check.feed((ROOT / "mapa.html").read_text())
        self.assertEqual(check.count, 79 * 17)


if __name__ == "__main__":
    unittest.main()
