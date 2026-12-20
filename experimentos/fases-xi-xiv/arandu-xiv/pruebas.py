import json
import unittest
from casos import ROOT, JOBS, v, public, STATE
from decidir import ARMS
from auditar import validate
from matrices import confidence, action


class Test(unittest.TestCase):
    def test_version(self):
        for a in ["DISCRETA", "CONTINUA"]:
            self.assertEqual(action(a, "cambio", False, 100, True), "investigar")
        for ver in ["vigente", "incierta"]:
            self.assertEqual(confidence(ver, False, 1, True, False), 0)
            self.assertEqual(confidence(ver, False, 1, False, True), 0)

    def test_ambiguity(self):
        self.assertEqual(action("DISCRETA", "vigente", True, 90), "verificar")
        self.assertEqual(action("DISCRETA", "vigente", True, 90, True), "reutilizar")
        self.assertEqual(action("DISCRETA", "incierta", False, 83, True), "investigar")

    def test_levels(self):
        for score, extra, expected in [
            (54, True, "investigar"),
            (55, None, "verificar"),
            (74, True, "investigar"),
            (75, True, "reutilizar"),
            (79, False, "investigar"),
            (80, None, "reutilizar"),
        ]:
            self.assertEqual(
                action("CONTINUA", "incierta", False, score, extra), expected
            )

    def test_integrity(self):
        self.assertEqual(len(STATE["caps"]), 13)
        self.assertEqual(len(validate(ROOT / "sellado")), 75)
        self.assertEqual(
            v.load(ROOT / "perfil/matrices.json"),
            v.load(ROOT / "replica-perfil/matrices.json"),
        )

    def test_disjoint(self):
        data = v.load(ROOT / "evaluacion/reservados.json")
        bank = v.load(ROOT / "perfil/matrices.json")
        for j in JOBS:
            seen = {
                v.dumps(x)
                for group in [*public(j).values(), bank[j.operation]["entradas"]]
                for x in group
            }
            fresh = {v.dumps(x) for x in data[str(j.id)]}
            self.assertEqual(len(fresh), 24)
            self.assertFalse(seen & fresh)

    def test_budget(self):
        for r in validate(ROOT / "sellado"):
            self.assertLessEqual(r["output"], 768)
            self.assertLessEqual(r["inference_s"], 100)
            if r["autonoma"]:
                self.assertTrue(
                    r["reuso"] and not r["calls"] and not r["input"] and not r["output"]
                )
            if r["tarea"] in [8, 9]:
                self.assertFalse(r["reuso"])

    def test_shared(self):
        rows = validate(ROOT / "sellado")
        for j in JOBS:
            sub = [r for r in rows if r["tarea"] == j.id]
            self.assertEqual([r["brazo"] for r in sub], ARMS)
            self.assertEqual(len({r["code"] for r in sub if not r["reuso"]}), 1)
            self.assertLessEqual(len({r["code"] for r in sub if r["reuso"]}), 1)

    def test_audit(self):
        def stripped(folder):
            return [
                {
                    k: v
                    for k, v in json.loads(r).items()
                    if k not in ["total_s", "seleccion_s", "validacion_s"]
                }
                for r in (ROOT / folder / "resultados.jsonl").read_text().splitlines()
            ]

        self.assertEqual(stripped("evaluacion"), stripped("replica-eval"))
        self.assertEqual(
            v.load(ROOT / "evaluacion/reservados.json"),
            v.load(ROOT / "replica-eval/reservados.json"),
        )

    def test_pressure(self):
        rows = validate(ROOT / "sellado")
        for r in rows:
            if r["brazo"] in ["DISCRETA", "CONTINUA"] and r["version"] == "cambio":
                self.assertFalse(r["reuso"])


if __name__ == "__main__":
    unittest.main()
