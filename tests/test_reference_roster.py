from copy import deepcopy
import unittest

from research.reference_inputs import examples
from research.reference_replay import execute


class ReferenceRosterTests(unittest.TestCase):
    def test_sparse_and_explicit_response_states(self):
        fixtures = dict(examples())
        for key, outcome in (("j3", "conflict"), ("j4", "insufficient")):
            source = fixtures[key]
            left = source["request"]["left"]
            self.assertEqual(left["panel"].keys() - left["ratings"].keys(), {"C"})
            sparse = execute("j", source)
            for state in ("unobserved", "unavailable"):
                with self.subTest(key=key, state=state):
                    data = deepcopy(source)
                    gap = dict(status=state, reason="missing response")
                    data["request"]["left"]["ratings"]["C"] = gap
                    explicit = execute("j", data)
                    for result, expected in ((sparse, "unobserved"), (explicit, state)):
                        self.assertEqual(result["status"], outcome)
                        pair = result["comparison"]
                        self.assertEqual(pair["outcome"], "insufficient-evidence")
                        self.assertEqual(pair["left"]["conflict"], key == "j3")
                        self.assertEqual(pair["left"]["gaps"], {"C": dict(gap, status=expected)})
                        self.assertNotIn("category", pair["left"])
                    self.assertNotEqual(sparse["comparison"]["request"], explicit["comparison"]["request"])
