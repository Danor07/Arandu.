import csv
import json
import unittest

from contraste import route, witness
from datos import ROOT, digest
from evaluar import COLS, agreement, probability, weights
from sondas import sample


class Pruebas(unittest.TestCase):
    def test_empates(self):
        self.assertEqual(weights(dict(a=2, b=1, c=1, d=0), 2), dict(a=1, b=0.5, c=0.5))
        self.assertEqual(probability({}, dict(a=1), 0.6), (0.6, {}))

    def test_mascara(self):
        a = dict.fromkeys(COLS, "?")
        b = dict.fromkeys(COLS, "0")
        for c in COLS[:3]:
            a[c] = b[c] = "1"
        self.assertIsNone(agreement(a, b, COLS[:1]))
        self.assertEqual(agreement(a, b, []), 1)
        b[COLS[3]] = "-1"
        a[COLS[3]] = "1"
        self.assertEqual(agreement(a, b, COLS[3:4]), 1)

    def test_diferido(self):
        r, _ = sample(iter, [1, 2, 3])
        self.assertEqual((r["diferido"], r["parcial"]), ("1", "1"))
        r, _ = sample(list, [1, 2, 3])
        self.assertEqual((r["diferido"], r["parcial"]), ("-1", "-1"))

    def test_error_no_es_testigo(self):
        self.assertFalse(
            witness(
                "a",
                "b",
                [
                    (
                        "prueba",
                        {
                            "a": [dict(input=[], error="Error")],
                            "b": [dict(input=[], value=0)],
                        },
                    )
                ],
            )
        )

    def test_prioridad(self):
        data = {"a": {"p": "-1"}, "b": {"p": "1"}, "c": {}}
        plan = {k: dict(observations=[1] if k != "c" else []) for k in data}
        self.assertEqual(
            route(data, plan, "incognitas"), dict(a="PROP", b="SEARCH", c="REUSE")
        )

    def test_integridad(self):
        out = ROOT / "resultados"
        src = json.loads((out / "fuentes.json").read_text())
        # Edición pública. Los insumos V–X se publican como filas normalizadas.
        for name, h in src["metodo"].items():
            if name != "test_fase.py":  # la huella histórica corresponde al test local
                self.assertEqual(digest(ROOT / name), h)
        archive = list(
            map(json.loads, (out / "historico.jsonl").read_text().splitlines())
        )
        self.assertEqual(len(archive), 338)
        self.assertTrue(any(r["correcta"] is None for r in archive))
        self.assertEqual(
            digest(out / "predicciones.jsonl"),
            "7698db6d86b312f46df8a46ba9fe61e3eb492e27b8dae57dfd943ce2bc2d6837",
        )

    def test_separacion(self):
        out = ROOT / "resultados"
        names = {
            r["name"]
            for r in map(json.loads, (out / "trazas.jsonl").read_text().splitlines())
            if r["lote"] == "externo" and "properties" in r
        }
        pred = list(
            map(json.loads, (out / "predicciones.jsonl").read_text().splitlines())
        )
        self.assertEqual(len(pred), 642)
        for r in pred:
            for k in ["vecinos_texto", "vecinos_incidencia"]:
                for n in r[k]:
                    self.assertNotEqual(n, r["id"])
                    self.assertFalse(n.startswith("toolz."))
                    if r["lote"] == "externo":
                        self.assertNotIn(n.split(".")[-1], names)

    def test_recalcular(self):
        import tempfile
        from pathlib import Path
        from evaluar import evaluate
        src = ROOT / "resultados"
        rows = [json.loads(line) for line in (src / "trazas.jsonl").read_text().splitlines()]
        with tempfile.TemporaryDirectory() as td:
            evaluate(Path(td), [r for r in rows if "properties" in r])
            for name in ("predicciones.jsonl", "metricas.csv", "diferencias.csv"):
                self.assertEqual(digest(Path(td) / name), digest(src / name))

    def test_colisiones(self):
        out = ROOT / "resultados"
        with (out / "matriz.csv").open() as f:
            matrix = {r["id"]: tuple(r[c] for c in COLS) for r in csv.DictReader(f)}
        for w in map(json.loads, (out / "testigos.jsonl").read_text().splitlines()):
            self.assertEqual(matrix[w["a"]], matrix[w["b"]])
            if w["testigo"]:
                self.assertNotEqual(w["testigo"]["salida_a"], w["testigo"]["salida_b"])


if __name__ == "__main__":
    unittest.main()
