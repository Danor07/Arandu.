"""Controles del banco sin modelos ni conocimiento de los fallos de las suites."""

import tempfile
import unittest
from pathlib import Path

from banco import ejecutar, inyectar, proponer
from base import body, messages
from enlaces import usados
from fases import registrar


class Validacion(unittest.TestCase):
    def test_enmascarado(self):
        src = (
            'def upper(t):\n    """public"""\n    return "OCULTO"\n\ndef another():pass'
        )
        code = inyectar(src, "upper", "return t")
        self.assertNotIn("OCULTO", code)
        self.assertIn("def another", code)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "b0/boltons"
            p.mkdir(parents=True)
            (p / "strutils.py").write_text(src)
            msg = messages(Path(d), "b0", "upper")
            self.assertNotIn("OCULTO", str(msg))
            self.assertIn("public", str(msg))

    def test_anotaciones_y_argumentos(self):
        self.assertEqual(usados("return str(x)"), ["str"])
        self.assertEqual(usados("return str(x)", "def g(str,x):"), [])
        self.assertEqual(usados("return value"), [])

    def test_registro_inmutable(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "dato.json"
            registrar(path, {"v": 1})
            registrar(path, {"v": 1})
            with self.assertRaises(RuntimeError):
                registrar(path, {"v": 2})

    def test_propuestas(self):
        for n in range(30):
            msg = f"return {n}"
            for text in [
                msg,
                "```python\n    " + msg + "\n```",
                "def f():\n    " + msg,
            ]:
                self.assertEqual(body(text, "f"), msg)

    def test_semillas(self):
        for x in [1, 2.0, "a", [2, 3]]:
            expr = f"f({x!r})"
            a = proponer([expr], "f", 12)
            self.assertNotIn(expr, a)
            self.assertEqual(a, proponer([expr], "f", 12))
            self.assertNotEqual(a, proponer([expr], "f", 15))

    def test_transporte(self):
        from unittest.mock import patch

        from local import inferir

        def backend(port, path, payload):
            if path.startswith("/slots/"):
                self.assertEqual(path, "/slots/0?action=erase")
                return
            self.assertEqual(payload["max_tokens"], 384)
            yield {"choices": [{"delta": {"content": "return "}}]}
            yield {"choices": [{"delta": {"content": "True"}, "finish_reason": "stop"}]}
            yield {"usage": {"prompt_tokens": 5, "completion_tokens": 2}}

        with patch("local.solicitar", backend):
            r = inferir([], 18791)
            self.assertEqual(r["answer"], "return True")
            self.assertEqual(r["call"]["tokens"]["input"], 5)

    def test_separacion(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            package = root / "b0/boltons"
            package.mkdir(parents=True)
            tests = root / "b0/tests"
            tests.mkdir()
            (tests / "test_strutils.py").write_text(
                "def test_probar():\n    assert True"
            )
            (package / "strutils.py").write_text(
                'def probar():\n    """public"""\n    return 42'
            )
            r = ejecutar(
                root,
                "b0",
                "probar",
                'import os\nreturn os.path.exists("test_public.py")',
                ["probar()"],
            )
            self.assertEqual(r["data"], ["False"])
            r = ejecutar(root, "b0", "probar", None)
            self.assertEqual(r["rc"], 0, r["log"])
            self.assertEqual(len(r["data"]["passed"]), 1)


if __name__ == "__main__":
    unittest.main()
