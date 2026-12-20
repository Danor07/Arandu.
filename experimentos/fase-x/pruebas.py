import unittest

from aislado import replace
from evaluar import parse
from guardas import transfer
from piloto import ARMS, ROOT, choose, extract, research


class Banco(unittest.TestCase):
    def test_mascara(self):
        s = 'def ordinal(value):\n    """public"""\n    return 654321'
        sig, doc, _, tree = extract(s, "ordinal")
        self.assertNotIn("654321", replace(s, "ordinal", "return value"))
        self.assertNotIn("654321", str(research(ROOT, "ordinal", tree, doc)))
        self.assertEqual(tree.body, [])

    def test_anidado(self):
        text = '```python\ndef f(x):\n    """\n    ```pycon\n    >>> f(1)\n    ```\n    """\n    return x\n```\nExplanation'
        code, ok = parse(text, "f")
        self.assertTrue(ok)
        self.assertTrue(code.endswith("return x"))
        self.assertNotIn("Explanation", code)

    def test_truncado(self):
        self.assertFalse(parse("```python\ndef x(a):\n    if a ==", "x")[1])

    def test_economia(self):
        m = {k: [dict(content="x" * 600)] for k in ARMS}
        self.assertEqual(choose(m, False, [], 5000)["action"], "REUSE")
        self.assertEqual(choose(m, True, ["helper"], 5000)["action"], "SEARCH")

    def test_guardas(self):
        s = 'def ordinal(value):\n    """Doc"""\n    pass\ndef _f(x):return x\n'
        for i in range(3):
            self.assertIsNone(transfer(s, "ordinal", "return value"))
            s += f"def s{i}(value):\n    if value:return _f(value)\n"
        self.assertIsNotNone(transfer(s, "ordinal", "return value"))


if __name__ == "__main__":
    unittest.main()
