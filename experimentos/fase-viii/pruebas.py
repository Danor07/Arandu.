"""Regresiones del banco sin inferencia."""

import tempfile
import unittest
from pathlib import Path

from comun import MOD, cuerpo, mensaje
from evaluar import insertar, validar


class Banco(unittest.TestCase):
    def test_mascara(self):
        src = 'def f(x):\n    """doc"""\n    return 1234\n\ndef g(): pass\n'
        r = insertar(src, "f", "return x")
        self.assertNotIn("1234", r)
        self.assertIn("def g(): pass", r)
        self.assertIn("doc", r)

    def test_mensaje_sin_cuerpo(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / MOD
            p.parent.mkdir()
            p.write_text(
                'import math\ndef f(n=0):\n    """public"""\n    return 754239'
            )
            t = str(mensaje(Path(d), "f"))
            self.assertNotIn("754239", t)
            self.assertIn("public", t)

    def test_extraccion(self):
        for k in range(30):
            statement = f"return {k}"
            for code in [
                statement,
                "```python\n    " + statement + "\n```",
                "def f():\n    " + statement,
            ]:
                self.assertEqual(cuerpo(code, "f"), statement)

    def test_imports(self):
        from reparar import restaurar

        self.assertEqual(
            restaurar("import operator", ["operator"]), ["import operator"]
        )
        self.assertEqual(restaurar("from privado import x", ["x"]), [])
        self.assertEqual(restaurar("import math as x\nimport operator as x", ["x"]), [])

    def test_subcasos(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p / "tests").mkdir()
            (p / "more_itertools").mkdir()
            (p / MOD).write_text('def f():\n    "doc"\n    pass')
            (p / "tests/test_recipes.py").write_text("""import unittest
class FTests(unittest.TestCase):
    def test_bien(self):pass
    def test_mal(self):
        for i in range(5):
            with self.subTest(i=i):self.fail()
""")
            r = validar(p, "f", None, False)
            self.assertEqual((r["passed"], r["total"], r["ok"]), (1, 2, False))


if __name__ == "__main__":
    unittest.main()
