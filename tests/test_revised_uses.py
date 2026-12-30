from graphlib import CycleError
import unittest

from research.edition_parity import investigation_period, fifth
from research.release.revised_uses import impact, translate


class Periods(unittest.TestCase):
    def setUp(self):
        self.old = [("claim", name, 1) for name in fifth.words.NAMES]
        self.live = [("claim", name, 2) for name in fifth.words.NAMES] + [fifth.CLAIM]
        self.claims = [dict(kind=k, id=i, revision=r) for k, i, r in self.live]
        self.current = dict(eligible=self.live, coverage={}, builds=[dict(claims=self.claims)])

    def test_separate_scopes(self):
        prior = investigation_period(self.current, self.old, [])
        self.assertEqual(prior["eligible"], self.old)
        self.assertIsNone(prior["authority"])
        self.assertFalse(set(prior["eligible"]) & set(self.current["eligible"]))

    def test_unrelated_retirement(self):
        with self.assertRaisesRegex(ValueError, "eligibility"):
            investigation_period(self.current, self.old + [("claim", "extra", 1)], [])

    def test_old_selection(self):
        self.claims[0]["revision"] = 1
        with self.assertRaisesRegex(ValueError, "wording"):
            investigation_period(self.current, self.old, [])


class Uses(unittest.TestCase):
    changes = {"a": ("b", {2: dict(before="x", after="y")})}
    link = dict(path="a", index=2, state="retained", binding="x")

    def test_exact_only(self):
        self.assertEqual(translate(self.link, self.changes), self.link | dict(path="b", binding="y"))
        for delta in (dict(binding="z"), dict(index=1), dict(state="withheld")):
            with self.assertRaises(ValueError):
                translate(self.link | delta, self.changes)

    def test_dependent_and_withheld(self):
        gap = self.link | dict(index=3, state="withheld")
        def row(uses, parents):
            return dict(uses=uses, direct=parents, controls={}, scope="before")
        rows = dict(a=row([self.link], []), b=row([], ["a"]), c=row([gap], ["b"]), d=row([gap], []))
        roles = dict.fromkeys(rows, "pending")
        mapped, report = impact(rows, self.changes, roles)
        self.assertEqual(mapped["d"]["uses"], [gap | dict(path="b")])
        self.assertEqual([report[k]["reach"] for k in rows], ["direct", "dependent", "dependent", "outside"])
        self.assertTrue(all(r["authority"] is None and r["role"] == "pending" for r in report.values()))
        rows["a"]["direct"].append("c")
        with self.assertRaises(CycleError):
            impact(rows, self.changes, roles)
