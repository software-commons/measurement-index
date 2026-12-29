import unittest
from fractions import Fraction

from commons_engine import DataError
from tests.test_covariance import case, run, value


class Basis(unittest.TestCase):
    def test_round_trip(self):
        # z0 = x0 + x1, z1 = x0 - x1. The inverse divides each sum by 2.
        half = Fraction(1, 2)
        for c in range(-6, 7):
            original = [[4, c], [c, 9]]
            mapped = run(case(original, [[1, 1], [1, -1]]))
            transformed = [[value(mapped, i, j) for j in range(2)] for i in range(2)]
            self.assertEqual(transformed, [[13 + 2*c, -5], [-5, 13 - 2*c]])
            reverse = case(transformed, [[half, half], [half, -half]])
            reverse["inputs"] = mapped["outputs"]
            reverse["outputs"] = {"x0": "s", "x1": "s"}
            reverse["covariance"] = mapped["covariance"]
            reverse["linear"] = {
                k: {label: dict(units=["s", "m"], value=cell["value"])
                    for label, cell in zip(("y0", "y1"), row.values(), strict=True)}
                for k, row in zip(("x0", "x1"), reverse["linear"].values(), strict=True)}
            restored = run(reverse)
            self.assertEqual(restored["covariance"], case(original, [[1, 0]])["covariance"])

    def test_relabel_reorders_physical_columns(self):
        doc = case([[4, 3], [3, 9]], [[2, -1]])
        baseline = run(doc)
        def rename(table):
            return {"z": table["x0"], "a": table["x1"]}
        doc["inputs"] = rename(doc["inputs"])
        doc["covariance"] = rename({k: rename(row) for k, row in doc["covariance"].items()})
        doc["linear"]["y0"] = rename(doc["linear"]["y0"])
        self.assertEqual(value(run(doc)), 13)
        self.assertEqual(run(doc)["covariance"], baseline["covariance"])
        doc["linear"]["y0"]["x0"] = doc["linear"]["y0"].pop("z")
        with self.assertRaises(DataError):
            run(doc)

    def test_conflicting_evidence_even_if_values_missing(self):
        doc = case([[1]], [[1]])
        doc["model_evidence"] = dict(doc["model_evidence"], sha256="b" * 64)
        for gap in (False, True):
            if gap:
                doc["linear"]["y0"]["x0"] = dict(missing="unknown")
            with self.assertRaisesRegex(DataError, "conflicting identity"):
                run(doc)
