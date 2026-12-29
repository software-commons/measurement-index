import unittest

from research.release import scope


class InspectionSurface(unittest.TestCase):
    def test_closure(self):
        base = {k: dict(direct=parents, review_triggers={"holdout": ["21"]} if k != "other" else {})
                for k, parents in {"other": [], "step": ["21", "other"], "21": [],
                                   "leaf": ["step", "21"]}.items()}
        decisions = {k: dict(status="historical" if k == "other" else "pending") for k in base}
        self.assertEqual(scope.holdout(base, decisions), {"21": [], "step": ["21"], "leaf": ["21", "step"]})
        for key, parents in (("step", ["other"]), ("21", ["leaf"]), ("leaf", ["absent"]),
                             ("leaf", ["21", "21"])):
            with self.subTest(key=key), self.assertRaises(ValueError):
                scope.holdout({**base, key: dict(base[key], direct=parents)}, decisions)
        decisions["leaf"]["status"] = "historical"
        with self.assertRaisesRegex(ValueError, "holdout"):
            scope.holdout(base, decisions)

    def test_reader_inventory_is_inert(self):
        code = b"raise RuntimeError('must not execute')\nclass Reader:\n def inspect(self): pass\n"
        files = {"measurement/example.py": code}
        row = dict(role="test", members="get", interfaces="measurement.example.Reader.inspect")
        symbols, mapping = scope.interfaces(files, [row])
        self.assertEqual(symbols[row["interfaces"]]["sha256"], scope.digest(code))
        self.assertEqual(mapping["op/get"]["role"], "test")
        for bad in ([row, row], [dict(row, interfaces="measurement.example.Reader.missing")],
                    [dict(row, interfaces="application.example.Reader.inspect")],
                    [dict(row, interfaces="measurement.example._private")]):
            with self.assertRaises(ValueError):
                scope.interfaces(files, bad)

    def test_descriptions_never_route_to_execution(self):
        task = dict(question="external / fit", route="description", scope="describe", challenge="decline")
        body = dict(task=task, selector="op/fit")
        row = dict(family="external", route="description", members="fit")
        with self.assertRaisesRegex(ValueError, "external execution"):
            scope.operation(row, body, dict(role="description", interfaces=["measurement.method.derive"]), {}, {})
        with self.assertRaisesRegex(ValueError, "common rule"):
            scope.operation(row, body, dict(role="description"), {"fit": "fit"}, {})
