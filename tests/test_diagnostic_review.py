import unittest
from commons_engine import DataError, UnsupportedOperation
from measurement.expression import evaluate
from research import diagnostic_review as review


class DiagnosticReview(unittest.TestCase):
    def test_historical_comparison(self):
        data = review.report()
        self.assertEqual(review.fingerprint(data),
                         "008bee7ba2e1315e84b6954d26eb72faa062bc381d7f010d9a7f0b243d8631ee")
        self.assertIsNone(data["protected_decision"])
        self.assertEqual(len(data["historical"]), 30)
        self.assertEqual(len(data["cases"]), 180)
        for row in data["historical"].values():
            legacy = row["previous"]
            probe = data["cases"][row["case"]]
            self.assertEqual(legacy["agreement"], "class-only")
            self.assertIsNone(legacy["release_decision"])
            self.assertEqual(legacy["predicted_path"], probe["inspect"])
            self.assertNotEqual(probe["reported"], probe["inspect"])
        for op in review.ARITIES:
            for site in review.LOCATIONS:
                left, right = [data["cases"][op + "/" + site + "/" + k]
                               for k in ("future", "different-payload")]
                self.assertEqual(left["actual"], right["actual"])
                self.assertNotEqual(left["program"], right["program"])

    def test_diagnostic_substitution(self):
        def replace(doc, inputs):
            try:
                return evaluate(doc, inputs)
            except UnsupportedOperation as error:
                raise UnsupportedOperation(str(error).replace("/literal:", "/type:")) from error

        with self.assertRaisesRegex(ValueError, "different rejection"):
            review.report(replace)
        with self.assertRaisesRegex(ValueError, "expected rejection"):
            review.report(lambda *_: None)

    def test_compound_names_and_payload_errors(self):
        case = review.challenge("not", "future", "definition", evaluate)
        self.assertEqual(case["reported"], "/definitions/a: b~0~1q/args/0/literal")
        item = case["program"]["definitions"][review.KEY]["args"][0]
        item.update(type="boolean", literal=1)
        with self.assertRaises(DataError) as caught:
            evaluate(review.wire(case["program"]), review.wire({}))
        self.assertIs(type(caught.exception), DataError)
        self.assertEqual(str(caught.exception), case["reported"] + ": expected boolean")
        item["literal"] = False
        self.assertIs(evaluate(review.wire(case["program"]), review.wire({}))["value"], True)
