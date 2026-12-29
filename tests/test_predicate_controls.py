"""Reader behavior on synthetic inputs. These are developer expectations."""

from itertools import product
import unittest

from commons_engine import DataError, Engine, digest, encode
from research.common_example import example


def reader(expression, **facts):
    doc = example()
    rule = doc["rules"]["operations"]["check"]
    rule.update(expression=expression, explanation="Check one synthetic predicate.")
    if "revision" not in facts:
        rule["inputs"] = {}
    for name, value in facts.items():
        doc["schema"]["fields"].setdefault(name, "boolean")
        for row in doc["records"]:
            row["facts"][name] = dict(value=value, evidence=["fixture"])
    doc["source"] = digest(encode(doc["records"]))
    return Engine(doc, sha256=digest(encode(doc)))


class PredicateControls(unittest.TestCase):
    def check_result(self, result, expected, *missing):
        self.assertIs(result["value"], expected)
        self.assertEqual(result["unknown"], [dict(id="a", field=f) for f in sorted(missing)])
        self.assertEqual(result["status"], "unresolved" if missing else "unqualified")
        self.assertIsNone(result["identity"]["approval"])

    def test_order(self):
        limit = 2**53 - 1
        for op, tie in (("lt", False), ("lte", True)):
            expression = {op: [{"input": "minimum"}, {"field": "revision"}]}
            for left, right, result in ((-limit, limit, True), (limit, -limit, False),
                                        (-limit, -limit, tie), (limit, limit, tie),
                                        (0, 0, tie), (0, None, None)):
                with self.subTest(op=op, left=left, right=right):
                    e = reader(expression, revision=right)
                    self.check_result(e.run("check", id="a", minimum=left), result,
                                      *(["revision"] if right is None else []))
            with self.assertRaisesRegex(DataError, "expected integer"):
                reader(expression, revision=1).run("check", id="a", minimum=True)

    def test_all(self):
        states = (True, False, None)
        expected = ((True, False, None), (False, False, False), (None, False, None))
        for i, j in product(range(3), repeat=2):
            facts = dict(shared=states[i], peer=states[j])
            with self.subTest(**facts):
                e = reader({"all": [dict(field=f) for f in facts]}, **facts)
                gaps = [k for k, v in facts.items() if v is None]
                self.check_result(e.run("check", id="a"), expected[i][j], *gaps)

    def test_width(self):
        for n in (0, 1, 256, 257):
            with self.subTest(n=n):
                expression = {"all": [{"field": "shared"} for _ in range(n)]}
                if n in (0, 257):
                    with self.assertRaisesRegex(DataError, "expected 1..256 arguments"):
                        reader(expression)
                else:
                    self.check_result(reader(expression).run("check", id="a"), True)
