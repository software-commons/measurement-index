from copy import deepcopy
import unittest
from unittest.mock import patch

from research.decision_basis import (capture, check, fingerprint, REALIZATION, REALIZATION_PIN,
                                     DECISIONS, reconciled)
from research.ledger import build
from research.coverage import coverage
from research.assignments import PINS, PENDING


class DecisionBasis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = capture("01", REALIZATION)
        cls.claims = [("claim", x["id"], x["revision"])
                      for x in cls.snapshot["question"]["claim_links"]]
        cls.editions = [dict(claim=x, pending=False) for x in cls.claims]

    def test_current_inputs(self):
        self.assertEqual(fingerprint(self.snapshot), REALIZATION_PIN)
        self.assertEqual(len(self.claims), 17)
        self.assertIn("sces/artifacts/reproductions/timing-1.md", self.snapshot["artifacts"])
        self.assertIn("sces/records/verification/operational-length-review--1.json",
                      self.snapshot["records"])
        self.assertEqual(check(self.snapshot, REALIZATION_PIN, self.claims, self.editions),
                         sorted(self.claims))

    def test_no_authority_from_bytes_alone(self):
        with self.assertRaisesRegex(ValueError, "eligible"):
            check(self.snapshot, REALIZATION_PIN, self.claims[:-1], self.editions)
        with self.assertRaisesRegex(ValueError, "editions"):
            check(self.snapshot, REALIZATION_PIN, self.claims,
                  [dict(self.editions[0], pending=True), *self.editions[1:]])

    def test_scoped_overlay_does_not_close_related_rows(self):
        inventory = coverage()
        eligible = {("claim", link["id"], link["revision"])
                    for subject in DECISIONS
                    for link in inventory[subject]["claim_links"]
                    if link["evidence"] == "supported"}
        editions = [dict(claim=x, pending=False) for x in eligible]
        # Inspect every actual reconciliation input without rebuilding the
        # complete coverage index and registry once per question.
        with patch("research.decision_basis.assess", return_value=(eligible, editions)) as assess, \
                patch("research.decision_basis.check", wraps=check) as checks:
            current = reconciled(None)
            assess.assert_called_once()
        self.assertCountEqual([call.args[0]["subject"] for call in checks.call_args_list], DECISIONS)
        for call in checks.call_args_list:
            snapshot = call.args[0]
            self.assertEqual(fingerprint(snapshot), DECISIONS[snapshot["subject"]][1])
        initial = build()
        self.assertEqual(current["01"]["eligible_links"], 17)
        self.assertEqual(current["02"]["eligible_links"], 21)
        self.assertEqual(current["03"]["eligible_links"], 26)
        self.assertEqual(current["04"]["eligible_links"], 20)
        self.assertEqual(current["06"]["eligible_links"], 9)
        self.assertEqual(current["07"]["eligible_links"], 17)
        self.assertEqual(current["08"]["eligible_links"], 28)
        self.assertEqual(current["09"]["eligible_links"], 22)
        self.assertEqual(current["10"]["eligible_links"], 12)
        self.assertEqual(current["11"]["eligible_links"], 3)
        self.assertEqual(current["12"]["eligible_links"], 8)
        self.assertEqual(current["13"]["eligible_links"], 15)
        self.assertEqual(current["14"]["eligible_links"], 18)
        self.assertEqual(current["15"]["eligible_links"], 3)
        self.assertEqual(current["16"]["eligible_links"], 10)
        self.assertEqual(current["I"]["eligible_links"], 7)
        self.assertEqual(capture("I", DECISIONS["I"][0])["parents"],
                         {k: DECISIONS[k][1] for k in ("08", "12", "13")})
        self.assertEqual(current["18"]["eligible_links"], 4)
        self.assertEqual(current["20"]["eligible_links"], 11)
        self.assertEqual(current["B"]["eligible_links"], 3)
        self.assertEqual(current["23"]["eligible_links"], 9)
        self.assertEqual(current["24"]["eligible_links"], 7)
        self.assertEqual(current["25"]["eligible_links"], 3)
        self.assertEqual(current["M"]["eligible_links"], 5)
        self.assertEqual(current["V"]["eligible_links"], 3)
        self.assertEqual(current["H"]["eligible_links"], 3)
        self.assertEqual(current["P"]["eligible_links"], 4)
        self.assertEqual(current["E"]["eligible_links"], 7)
        self.assertEqual(current["17"]["eligible_links"], 4)
        self.assertEqual(current["19"]["eligible_links"], 10)
        self.assertEqual(current["22"]["eligible_links"], 10)
        self.assertEqual(current["C"]["eligible_links"], 6)
        self.assertEqual(current["D"]["eligible_links"], 5)
        self.assertEqual(current["S"]["eligible_links"], 6)
        self.assertEqual(current["L"]["eligible_links"], 1)
        self.assertEqual(current["05"]["eligible_links"], 28)
        self.assertEqual(current["A"]["eligible_links"], 3)
        self.assertEqual(current["R"]["eligible_links"], 11)
        self.assertEqual(set(initial), set(current))
        for key, row in current.items():
            self.assertEqual(initial[key]["review"], "open")
            if key in DECISIONS:
                self.assertEqual(row["review"], "closed-within-scope")
                self.assertNotIn("blocker", row)
                self.assertEqual(row["basis"], DECISIONS[key][1])
            elif key.startswith(("gap/", "search/")) and key not in PENDING:
                self.assertEqual(row["review"], "closed-within-scope")
                self.assertNotIn("blocker", row)
                self.assertEqual(row["basis"], PINS[key.split("/")[0]])
            else:
                self.assertEqual(row["review"], "open")
                self.assertIn("blocker", row)

    def test_parent_decisions_must_pass_and_remain_pinned(self):
        files, expected = DECISIONS["V"]
        snapshot = capture("V", files)
        self.assertEqual(snapshot["parents"], {k: DECISIONS[k][1] for k in ("01", "11", "23")})
        with patch.dict(DECISIONS, {"23": (DECISIONS["23"][0], "0" * 64)}):
            self.assertNotEqual(fingerprint(capture("V", files)), expected)
        with patch.dict(DECISIONS, {"V": (files, expected)}, clear=True), \
                patch("research.decision_basis.assess", return_value=(set(), [])):
            with self.assertRaisesRegex(ValueError, "unverified parent"):
                reconciled(None)

    def test_replaced_or_incomplete_material(self):
        for field in ("assignments", "records", "files", "artifacts"):
            stale = deepcopy(self.snapshot)
            stale[field].popitem()
            with self.assertRaisesRegex(ValueError, "changed"):
                check(stale, REALIZATION_PIN, self.claims, self.editions)
        stale = deepcopy(self.snapshot)
        stale["question"]["claim_links"][0]["use"] = "changed assumption"
        with self.assertRaisesRegex(ValueError, "changed"):
            check(stale, REALIZATION_PIN, self.claims, self.editions)


class Successors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = capture("07", ())
        cls.claims = {("claim", link["id"], link["revision"])
                      for link in cls.snapshot["question"]["claim_links"]
                      if link["evidence"] == "supported"}
        cls.editions = [dict(claim=x, pending=False) for x in cls.claims]

    def verify(self, item):
        # Exercise structural checks even if an altered fixture has a matching digest.
        return check(item, fingerprint(item), self.claims, self.editions)

    def test_both_revisions_retained_only_supported_one_admitted(self):
        result = self.verify(self.snapshot)
        self.assertIn(("claim", "rank-ties", 2), result)
        self.assertNotIn(("claim", "rank-ties", 1), result)
        for family in ("claim", "disposition"):
            for revision in (1, 2):
                self.assertIn(f"sces/records/{family}/rank-ties--{revision}.json",
                              self.snapshot["records"])
        with self.assertRaisesRegex(ValueError, "eligible"):
            check(self.snapshot, fingerprint(self.snapshot),
                  self.claims - {("claim", "rank-ties", 2)}, self.editions)

    def test_no_implicit_successor(self):
        for mode in ("absent", "duplicate", "unrelated", "self", "unassigned",
                     "unreviewed", "reason", "disposition", "unresolved"):
            item = deepcopy(self.snapshot)
            edges = item["supersessions"]
            edge = next(e for e in edges if e["target"]["id"] == "rank-ties")
            if mode == "absent":
                edges.remove(edge)
            elif mode == "duplicate":
                edges.append(edge)
            elif mode == "unrelated":
                edge["successor"]["id"] = "rank-tail"
            elif mode == "self":
                edge["successor"] = edge["target"]
            elif mode == "unassigned":
                edge["successor"]["revision"] = 3
            elif mode == "reason":
                edge["reason"] = " "
            elif mode == "disposition":
                edge["disposition"]["kind"] = "claim"
            else:
                link = next(x for x in item["question"]["claim_links"]
                            if x["id"] == "rank-ties" and x["revision"] == 2)
                link["verification" if mode == "unreviewed" else "evidence"] = "unresolved"
            with self.subTest(mode=mode), self.assertRaisesRegex(ValueError, "supersession"):
                self.verify(item)

    def test_level_reporting_correction_keeps_prior_review(self):
        basis = capture("03", ())
        edge, = [e for e in basis["supersessions"] if e["target"]["id"] == "level-reference"]
        self.assertEqual(edge["target"]["revision"], 1)
        self.assertEqual(edge["successor"]["revision"], 2)
        for r in (1, 2):
            self.assertIn(f"sces/records/verification/level-reference-review--{r}.json",
                          basis["records"])
        self.assertIn("sces/records/disposition/level-reference-r2--1.json", basis["records"])
