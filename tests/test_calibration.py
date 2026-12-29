import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.calibration import assess, USE
from research.calibration_example import example, q, ref


class Calibration(unittest.TestCase):
    def setUp(self):
        self.doc = example()

    def run_check(self, decisions):
        raw = encode(self.doc)
        return assess(raw, digest(raw), decisions=decisions)

    def approve(self):
        return dict.fromkeys(self.run_check({})["bindings"].values(), "supported")

    def test_every_premise(self):
        keys = self.run_check({})["bindings"]
        host = self.approve()
        self.assertEqual(len(host), 46)
        self.assertEqual(self.run_check(host)["use"], "conditionally-applicable")
        for path, key in keys.items():
            for status, expected in [("unresolved", "insufficient-evidence"),
                                     ("conflicting", "insufficient-evidence"),
                                     ("excluded", "excluded"),
                                     ("unsupported", "unsupported-interpretation")]:
                result = self.run_check(host | {key: status})
                self.assertEqual(result["use"], expected)
                self.assertEqual(result["traceability"], "conditionally-applicable"
                                 if path[1:] in USE else expected)

    def test_shared_link_and_secondary_parent(self):
        link = self.doc["links"]["left"]
        link["parents"]["temperature"] = dict(source="probe", time=q(1), value=ref("t"))
        result = self.run_check(self.approve())
        self.assertEqual(result["missing"], ["/links/left/parents/temperature"])
        self.assertEqual(result["traceability"], "insufficient-evidence")
        self.doc["references"]["probe"] = ref("probe")
        self.assertEqual(self.run_check(self.approve())["use"], "conditionally-applicable")
        del self.doc["links"]["shared"]
        del self.doc["references"]["root"]
        result = self.run_check(self.approve())
        self.assertEqual(result["missing"], ["/links/left/parents/standard",
                                             "/links/right/parents/standard"])
        self.assertEqual(result["use"], "insufficient-evidence")

    def test_control_change(self):
        old = self.approve()
        self.doc["observed_controls"] = ref("changed")
        self.assertEqual(self.run_check(old)["use"], "insufficient-evidence")
        host = self.approve()
        host[self.run_check({})["bindings"]["/confounding"]] = "excluded"
        result = self.run_check(host)
        self.assertEqual(result["traceability"], "conditionally-applicable")
        self.assertEqual(result["use"], "excluded")

    def test_history_without_reference_and_shift_alias(self):
        self.doc["references"]["root"] = None
        result = self.run_check(self.approve())
        self.assertEqual(result["traceability"], "insufficient-evidence")
        # Two perfectly stable shifts. An instrument change and a target
        # change can give the same readings, even with complete device logs.
        shifts = ((10, 10), (12, 12))
        for readings in shifts:
            self.assertEqual(max(readings) - min(readings), 0)
        means = [sum(row) // len(row) for row in shifts]
        self.assertEqual(means, [10, 12])
        for targets, offsets in [((10, 10), (0, 2)), ((10, 12), (0, 0))]:
            self.assertEqual([x + b for x, b in zip(targets, offsets)], means)

    def test_time_of_use(self):
        for t, expected in [(1, "excluded"), (2, "conditionally-applicable"),
                            ("119/10", "conditionally-applicable"), (12, "excluded")]:
            self.doc["inputs"]["a"]["time"] = q(t)
            result = self.run_check(self.approve())
            self.assertEqual(result["traceability"], expected)
        self.doc["links"]["shared"]["end"] = q(3)
        self.assertEqual(self.run_check(self.approve())["outside_interval"],
                         ["/inputs/a", "/links/right/parents/standard"])

    def test_unverified_time_basis(self):
        self.doc["links"]["right"]["parents"]["standard"]["time"] = q(10)
        path = "/links/right/parents/standard"
        result = self.run_check(self.approve())
        self.assertEqual(result["decisive_intervals"], [path])
        host = self.approve()
        host[result["bindings"]["/fitness"]] = "conflicting"
        self.assertEqual(self.run_check(host)["use"], "excluded")
        for premise in result["interval_premises"][path]:
            host = self.approve()
            host[result["bindings"][premise]] = "conflicting"
            self.assertEqual(self.run_check(host)["use"], "insufficient-evidence")
        self.doc["time_basis"] = None
        result = self.run_check(self.approve())
        self.assertEqual(result["outside_interval"], [path])
        self.assertEqual(result["decisive_intervals"], [])
        self.assertEqual(result["traceability"], "insufficient-evidence")
        self.assertEqual(result["use"], "insufficient-evidence")

    def test_bad_graph_or_pins(self):
        self.doc["references"]["shared"] = ref("x")
        with self.assertRaises(DataError):
            self.approve()
        del self.doc["references"]["shared"]
        self.doc["links"]["shared"]["parents"]["other"] = self.doc["inputs"]["a"]
        with self.assertRaisesRegex(DataError, "cyclic"):
            self.approve()
        self.doc = example()
        self.doc["links"]["shared"]["drift"] = None
        self.assertEqual(self.run_check(self.approve())["traceability"], "insufficient-evidence")
        self.doc["references"]["root"] = self.doc["result"] | {"sha256": "b"*64}
        with self.assertRaisesRegex(DataError, "conflicting"):
            self.approve()
        self.doc = example()
        self.doc["references"]["extra"] = ref("x")
        with self.assertRaisesRegex(DataError, "unused"):
            self.approve()
        self.doc["references"] = {str(i): None for i in range(257)}
        with self.assertRaises(UnsupportedOperation):
            self.approve()
