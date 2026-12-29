from copy import deepcopy
import unittest

from research import common_dossiers as cd


class CommonDossiers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_data = cd.common.report()
        # These stand-ins exercise the join only. The CLI requires the pinned registry.
        cls.keys = {("claim", name, 1) for name in cd.source_index(cls.run_data)}
        cls.keys.update(("claim", name, 1) for names in cd.PREDICATES.values() for name in names)
        cls.editions = [dict(claim=k, pending=False) for k in sorted(cls.keys)]
        cls.result = cd.assemble(cls.run_data, (cls.keys, cls.editions))

    def test_ledger_scope(self):
        r = self.result
        self.assertEqual(r["scope"], "proposal-only")
        self.assertEqual((r["operations"], r["mapped_operations"], r["mapped_branches"],
                          r["additional_conflicts"], r["selected_branches"]), (70, 7, 42, 7, 0))
        observed = set()
        for op, dossier in r["dossiers"].items():
            self.assertIsNone(dossier["selection"])
            self.assertIsNone(dossier["protected_decision"])
            if dossier["route"] != "common":
                self.assertFalse(dossier["cases"])
                continue
            self.assertEqual(dossier["profile"]["kind"], op[3:])
            self.assertEqual(set(dossier["cases"]), set(cd.BRANCHES) | {"conflict"})
            for branch, case in dossier["cases"].items():
                k = op + "/" + branch
                self.assertEqual(case["control"], k)
                self.assertEqual(case["obligation"], op if branch == "conflict" else k)
                self.assertEqual(case["receipt"], cd.fingerprint(self.run_data["controls"][k]))
                observed.add(k)
        self.assertEqual(observed, set(self.run_data["controls"]))

    def test_consequences(self):
        dossiers = self.result["dossiers"]
        traversal = dossiers["op/traverse"]["cases"]["counterexample"]
        self.assertIn("authority-external", traversal["proposed"]["controlling"])
        cases = dossiers["op/rule"]["cases"]
        self.assertEqual(cases["counterexample"]["status"], "unresolved")
        self.assertIn("guard-decisive", cases["counterexample"]["proposed"]["controlling"])
        for branch in ("missing", "conflict", "unauthorized"):
            self.assertEqual(cases[branch]["proposed"]["controlling"], ["guard-exclusion"])
        self.assertIn("guard-refresh", cases["unauthorized"]["proposed"]["host"])
        for branch in ("malformed", "unsupported"):
            self.assertEqual(cases[branch]["proposed"]["response"], [])
        self.assertEqual(cases["supported"]["document"], cases["malformed"]["document"])
        self.assertNotEqual(cases["supported"]["arguments"], cases["malformed"]["arguments"])

    def test_supplement_is_scoped(self):
        dossiers = self.result["dossiers"]
        self.assertEqual(dossiers["op/rule"]["opening_constraints"], ["predicate-conjunction-input"])
        for key, item in dossiers.items():
            for branch, case in item["cases"].items():
                expected = []
                if key == "op/get" and branch == "supported":
                    expected.append("predicate-observation")
                if key in ("op/rule", "op/filter") and branch in ("supported", "counterexample"):
                    expected.append("predicate-integer-order")
                    if key == "op/rule":
                        expected.append("predicate-conjunction")
                self.assertEqual([n for n in case["proposed"]["controlling"]
                                  if n.startswith("predicate-")], expected)
                for label in expected:
                    record = self.result["claims"][label]["record"]
                    self.assertIn(record, self.result["supplement_evidence"])
                    self.assertNotIn(record, self.run_data["evidence"])
        ledger = cd.coverage()
        ledger["op/filter/supported"]["claim_links"].clear()
        with self.assertRaisesRegex(ValueError, "changed predicate mapping"):
            cd.supplement(ledger)

    def test_rights_and_citations(self):
        self.assertEqual(len(self.keys), 25)
        for name, claim in self.result["claims"].items():
            self.assertEqual(claim["record"], "sces/records/claim/" + name + "--1.json")
            self.assertTrue(claim["limitations"] and claim["conditions"])
            for source in claim["sources"]:
                self.assertIn(cd.POLICY, source["locator"])
                self.assertTrue(source["reuse"] and source["preservation"])
                self.assertIn("line", source["citation"]["locator"])

    def test_eligibility_and_edition_must_both_hold(self):
        with self.assertRaisesRegex(ValueError, "ineligible"):
            cd.assemble(self.run_data, (self.keys - {("claim", "predicate-observation", 1)}, self.editions))
        with self.assertRaisesRegex(ValueError, "ineligible"):
            cd.assemble(self.run_data, (self.keys - {("claim", "guard-trace", 1)}, self.editions))
        with self.assertRaisesRegex(ValueError, "unresolved"):
            cd.assemble(self.run_data, (self.keys, self.editions[:-1]))

    def test_evidence_and_result_drift(self):
        changed = deepcopy(self.run_data)
        changed["controls"]["op/filter/supported"]["actual"]["unknown"].clear()
        with self.assertRaisesRegex(ValueError, "changed common replay"):
            cd.assemble(changed, (self.keys, self.editions))
        changed = deepcopy(self.run_data)
        entry = changed["evidence"]["sces/records/claim/guard-trace--1.json"]
        entry["record"]["limitations"].clear()
        with self.assertRaisesRegex(ValueError, "changed evidence record"):
            cd.source_index(changed)
