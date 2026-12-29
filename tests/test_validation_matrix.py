from collections import Counter
from copy import deepcopy
import json
import unittest

from research.selection_checks import matrix as m


class Matrix(unittest.TestCase):
    def test_observation(self):
        raw = (m.HERE / "case-map.json").read_bytes()
        self.assertEqual(m.pin(raw), "d94ddd20b9c9d7d36faa9432fb65ab48a8b88db65ea4b93508d45bcac1c3121b")
        report = json.loads(raw)
        self.assertIsNone(report["authorization"])
        rows = report["cases"]
        self.assertEqual(len({(r["group"], r["name"]) for r in rows}), len(rows))
        self.assertEqual(Counter(r["group"] for r in rows),
                         dict(shadow=43, warm=38, path=13, integrated=2, selected=2,
                              adverse=3, transition=19, predecessor=7, supplement=7))
        self.assertEqual(sum("semantic" in r for r in rows), 117)
        self.assertEqual(sum(r["outcome"] == "pass" for r in rows), 59)
        self.assertEqual(sum(r["outcome"] == "divergence" for r in rows), 4)
        cases = {(r["group"], r["name"]): r for r in rows}
        self.assertEqual(cases["warm", "related-compound"]["stage"], "investigation/06")
        self.assertEqual(cases["supplement", "target-compound"]["stage"], "investigation/02")
        self.assertEqual(cases["predecessor", "rewrite"]["outcome"], "release-rewrite")

    def test_no_fabricated_match_or_hit(self):
        result = dict(ok=True, inputs={"record": "new"}, checks=["registry"])
        pair = dict(result=result, alternate=deepcopy(result), sha256=m.pin(m.canonical(result)),
                    inputs=result["inputs"], full=dict(witnesses={}, ns=1),
                    shadow=dict(witnesses={"record": "new"}, ns=2))
        def verify():
            return m.summarize("selected", "warm", "pass", pair, m.canonical(pair))

        self.assertEqual(verify()["schemas"], 1)
        pair["shadow"]["witnesses"]["record"] = "old"
        with self.assertRaisesRegex(ValueError, "changed schema"):
            verify()
        pair["alternate"]["ok"] = 1
        with self.assertRaisesRegex(ValueError, "different result"):
            verify()
        with self.assertRaisesRegex(ValueError, "injection not detected"):
            m.summarize("warm", "blind", "divergence", {"details": dict(full=result, shadow=result)}, b"")
