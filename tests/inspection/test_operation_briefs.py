from copy import deepcopy
import unittest
from unittest.mock import patch

from research.operation_briefs import SCOPED, checked_scalar, report
from research.scalar_controls import wire


def simulated_eligibility():
    # Only exercise the join. No registry authority in this test.
    import json
    from types import SimpleNamespace
    from collections import defaultdict
    from research.check_eligibility import edition_report
    from research.ledger import ROOT

    def key(r):
        return r["kind"], r["id"], r["revision"]

    records, edges = {}, defaultdict(list)
    for kind in ("claim", "source", "dependency"):
        for path in (ROOT.parent / "sces/records" / kind).glob("*.json"):
            row = json.loads(path.read_bytes())
            records[key(row)] = row
            if kind == "dependency":
                edges[key(row["claim"])].append(key(row["basis"]))
    claims = sorted(k for k in records if k[0] == "claim")
    return claims, edition_report(SimpleNamespace(records=records, graph=edges), claims)


class Briefs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = report()

    def test_joint_proposals(self):
        from research import operation_reconciliation as join
        run = self.receipt
        eligibility = simulated_eligibility()
        reports = join.packets(run, eligibility)
        result = join.reconcile(run, reports)
        self.check_candidate_inputs(result, eligibility, reports)
        self.assertEqual((len(result["operations"]), len(result["claims"]), result["tested"]),
                         (70, 95, 573))
        self.assertEqual(result["origins"], {"independent-answer": 543, "developer": 30})
        self.assertEqual(len(result["discrepancies"]), 30)
        self.assertTrue(all(p["observed_path"] != p["predicted_path"] and p["agreement"] == "class-only"
                            for p in result["discrepancies"].values()))
        self.assertEqual(len(result["conflicts"]["direct"]), 56)
        self.assertEqual(len(result["conflicts"]["developer"]), 8)
        self.assertEqual(result["conflicts"]["absent"],
                         ["op/" + s for s in ("component", "covariance", "dot", "matmul", "propagate", "zip")])
        from research import conflict_replay
        supplement = conflict_replay.report()["cases"]
        self.assertEqual({"op/" + op for op in supplement},
                         result["operations"].keys() - set(result["conflicts"]["direct"]))
        for op, case in supplement.items():
            if case["boundary"] == "typed-sample-gap":
                self.assertEqual(case["original"], result["conflicts"]["developer"]["op/" + op])
            if case["boundary"] == "reason-only":
                baseline = reports["coordinate"]["receipts"]["op/" + op + "/baseline"]
                self.assertEqual(case["baseline"], baseline["request"])
        self.assertEqual(result["operations"]["op/rule"]["opening_constraints"],
                         ["predicate-conjunction-input"])
        self.assertEqual(result["claims"]["gum-propagation"]["revision"], 2)
        self.assertEqual(result["controls"]["access-O6"]["boundary"], "domain-inspection")
        self.assertEqual(result["controls"]["op/fit/baseline"]["boundary"], "inspection-only")
        self.assertEqual(result["selected_branches"], 0)
        self.assertEqual(result["approved_operations"], 0)
        with self.assertRaisesRegex(ValueError, "different brief"):
            join.reconcile(dict(run, tested=572), reports)
        for family, packet in reports.items():
            with self.subTest(family=family), self.assertRaisesRegex(ValueError, "changed proposal"):
                join.reconcile(run, {**reports, family: dict(packet, selected_branches=1)})

        # Exercise binding checks independently of the outer byte seals.
        with patch.object(join, "check_sources", return_value={}):
            bad = deepcopy(reports["series"])
            row = bad["dossiers"]["convert"]["branches"]["supported"]["cases"]["quantity-C1"]
            row["receipt"] = "0"*64
            with self.assertRaisesRegex(ValueError, "incorrect or repeated receipt"):
                join.reconcile(run, dict(reports, series=bad))
            bad = deepcopy(reports["common"])
            bad["dossiers"]["op/get"]["protected_decision"] = "approved"
            with self.assertRaisesRegex(ValueError, "unexpected decision"):
                join.reconcile(run, dict(reports, common=bad))
            bad = deepcopy(reports["coordinate"])
            bad["evidence"]["index"]["gum-propagation"]["record"] = bad["evidence"]["index"]["gum-matrix"]["record"]
            with self.assertRaisesRegex(ValueError, "wrong claim"):
                join.reconcile(run, dict(reports, coordinate=bad))
            bad = deepcopy(reports["scalar"])
            bad["dossiers"]["count"] = reports["sample"]["dossiers"]["count"]
            with self.assertRaisesRegex(ValueError, "incorrect operation assignment"):
                join.reconcile(run, dict(reports, scalar=bad))

    def check_candidate_inputs(self, register, simulated, reports):
        from collections import Counter
        from research import candidate_inputs as ci
        from research.decision_basis import _resolve, _snapshot
        from research.ledger import ROOT
        # Simulate supported dispositions for the join. The CLI uses pinned SCES.
        ledger = ci.coverage()
        keys = {("claim", row["id"], row["revision"]) for item in ledger.values()
                for row in item.get("claim_links", []) if row["evidence"] == "supported"}
        eligibility = keys, simulated[1]
        _resolve(ROOT.parent, eligibility, ledger, _snapshot)
        refs = ci.reference_replay.replay()
        result = ci.assemble(ledger, register, refs, eligibility)
        from tests.test_foundation import check_package
        check_package(self, result, register, reports, ledger)
        self.assertEqual(ci.fingerprint(result),
                         "1bbe1bd43ace400e41e416259bef41c74aaaff497d821ba42520412a539595ad")
        self.assertEqual(result["counts"], dict(claim=222, disposition=222, dependency=256,
                                                verification=444, source=42))
        self.assertEqual(len(result["artifacts"]), 99)
        self.assertEqual(Counter(row["reason"] for row in result["excluded"].values()),
                         {"discovery-only": 8, "superseded": 15})
        self.assertFalse(result["excluded"].keys() & result["claims"].keys())
        self.assertIsNone(result["selection"])
        self.assertIsNone(result["approval"])
        self.assertEqual(result["open"], 500)
        unresolved = [x["subject"] for item in result["claims"].values()
                      for x in item["uses"] if "subject" in x and x["basis"] is None]
        self.assertEqual(unresolved, ["21"] * 26)
        for name, item in result["claims"].items():
            self.assertTrue(item["uses"])
            self.assertTrue({name, item["disposition"], *item["dependencies"]} <= result["records"].keys())
        with self.assertRaisesRegex(ValueError, "ineligible evidence"):
            ci.assemble(ledger, register, refs, (keys - {("claim", "operational-procedure", 1)}, simulated[1]))
        with self.assertRaisesRegex(ValueError, "different operation"):
            ci.assignments(ledger, dict(register, approved_operations=1), refs)
        with self.assertRaisesRegex(ValueError, "reference replay"):
            ci.assignments(ledger, register, dict(refs, qualification="approved"))
        ledger["21"]["basis"] = "0"*64
        ledger["21"]["review"] = "closed-within-scope"
        ledger["21"]["eligible_links"] = 26
        with self.assertRaisesRegex(ValueError, "different pre-seal scope"):
            ci.assignments(ledger, register, refs)

    def test_coordinate_dossiers(self):
        from research import coordinate_dossiers as cd
        # Synthetic eligibility in unit tests only.
        ids = set("""authority-capability authority-extension authority-historical coordinates-contraction
            coordinates-matrix coordinates-pairing coordinates-propagation guard-approval guard-exclusion
            guard-replay guard-trace gum-matrix gum-propagation inference-dominance inference-mar
            inference-overlap metrological-correlation process-approval process-extension process-replay
            sampling-replay sensitivity-units operational-procedure""".split())
        keys = {("claim", name, 2 if name == "gum-propagation" else 1) for name in ids}
        editions = [dict(claim=k, pending=False) for k in sorted(keys)]
        r = cd.assemble(self.receipt, (keys, editions))
        self.assertEqual((len(r["dossiers"]), r["branches"], r["tested"], r["selected_branches"]),
                         (12, 72, 84, 0))
        self.assertEqual(set(r["evidence"]["index"]), ids - {"operational-procedure"})
        seen = []
        for op, item in r["dossiers"].items():
            self.assertIsNone(item["protected_decision"])
            self.assertIsNone(item["selection"])
            inert = item["family"] == "specialist"
            self.assertEqual(set(item["branches"]), set(cd.BRANCHES) | ({"conflict"} if inert else set()))
            for branch, entry in item["branches"].items():
                self.assertEqual(len(entry["cases"]), 2 if branch == "supported" and not inert else 1)
                for key, case in entry["cases"].items():
                    seen.append(key)
                    row = r["receipts"][key]
                    self.assertEqual(cd.fingerprint(row), case["receipt"])
                    model = case["proposed"]["model"]
                    if inert or branch in ("missing", "malformed", "unauthorized", "unsupported"):
                        self.assertFalse(model)
                    if branch == "unauthorized":
                        self.assertEqual(len(row["actual"]["visits"]), 1)
                        self.assertEqual(row["actual"]["replay"]["after"]["admission"], "withheld")
                    elif inert:
                        self.assertEqual(case["boundary"], "inspection-only")
                        if branch != "malformed":
                            self.assertEqual(row["actual"]["computation"], "unsupported-computation")
                    elif branch == "supported":
                        self.assertIn("coordinates-" + cd.MODELS[op], model)
        self.assertCountEqual(seen, list(r["receipts"]))
        cells = r["receipts"]["op/propagate/singular"]["actual"]["covariance"]
        self.assertEqual([cells[i][j]["value"]["numerator"] for i in "uv" for j in "uv"],
                         ["49", "-7", "-7", "1"])
        with self.assertRaisesRegex(ValueError, "ineligible coordinate"):
            cd.assemble(self.receipt, (keys - {("claim", "gum-propagation", 2)}, editions))

    def test_coordinate_binding_corruption(self):
        from research import coordinate_dossiers as cd
        for family in cd.PINS:
            changed = deepcopy(self.receipt[family])
            next(iter(changed["controls"].values()))["actual"] = None
            with self.subTest(family=family), self.assertRaisesRegex(ValueError, "changed replay"):
                cd.assemble({**self.receipt, family: changed}, ([], []))
        changed = deepcopy(self.receipt["briefs"])
        changed["op/fit"]["conflicts"][0]["id"] = "op/fit/baseline"
        with self.assertRaisesRegex(ValueError, "wrong control binding"):
            cd.assemble(dict(self.receipt, briefs=changed), ([], []))

    def test_series_dossiers(self):
        from research import series_dossiers as sd
        # Synthetic eligibility only. The command checks actual SCES decisions.
        ids = set("""aggregate-fixed-weights authority-capability authority-compare authority-extension
            authority-gaps authority-historical authority-receipt authority-rule composite-dominance
            composite-offset composite-orientation composite-range finite-exposure finite-share finite-union
            guard-approval guard-canonical guard-decisive guard-exclusion guard-refresh guard-replay guard-trace
            metrological-pairs metrological-reference operational-procedure process-approval process-extension
            process-omission process-rebind process-reference process-replay process-withdrawal prov-influence
            prov-usage scalar-additive scalar-multiplicative scalar-order scalar-power series-containment
            series-conversion series-dominance series-membership series-normalization si-torque-energy
            stevens-nominal stevens-ordinal target-dimension target-kind timing-events vim-measurand
            vim-nominal-property vim-ordinal-quantity""".split())
        keys = {("claim", name, 1) for name in ids}
        editions = [dict(claim=k, pending=False) for k in sorted(keys)]
        r = sd.assemble(self.receipt, (keys, editions))
        self.assertEqual((len(r["dossiers"]), r["branches"], r["tested"], r["selected_branches"]),
                         (28, 168, 224, 0))
        self.assertEqual(set(r["evidence"]["index"]), ids - {"operational-procedure"})
        seen = {}
        for op, item in r["dossiers"].items():
            self.assertIsNone(item["protected_decision"])
            self.assertIsNone(item["selection"])
            self.assertEqual(set(item["branches"]), set(sd.BRANCHES) | {"conflict"})
            for branch, entry in item["branches"].items():
                self.assertEqual(len(entry["cases"]), 2 if branch == "supported" else 1)
                for key, case in entry["cases"].items():
                    self.assertNotIn(key, seen)
                    seen[key] = case
                    receipt = r["receipts"][key]
                    self.assertEqual(receipt["answer"]["operation"], op)
                    self.assertEqual(sd.fingerprint(receipt), case["receipt"])
                    role = case["proposed"]
                    self.assertTrue(set(role["context"]).isdisjoint(role["limits"]))
                    self.assertTrue({"guard-replay", "guard-trace"} <= set(role["host"]))
                    if branch in ("unauthorized", "unsupported", "malformed"):
                        self.assertFalse(role["context"])
        self.assertEqual(set(seen), set(r["receipts"]))
        self.assertEqual({k for k, v in seen.items() if v["boundary"] == "host-only"},
                         {"history-S4", "mapping-L4"})
        self.assertEqual(seen["access-O6"]["boundary"], "domain-inspection")
        self.assertEqual(seen["order-R8"]["proposed"]["context"], ["series-containment"])
        self.assertIn("series-dominance", seen["order-P3"]["proposed"]["context"])
        self.assertEqual(seen["quantity-C8"]["proposed"]["limits"], ["series-conversion"])
        test = r["receipts"]["binding-C3"]["actual"]
        self.assertEqual(test["context"]["outcome"], "valid-comparison")
        self.assertIs(test["le"], False)
        with self.assertRaisesRegex(ValueError, "ineligible series"):
            sd.assemble(self.receipt, (keys - {("claim", "series-conversion", 1)}, editions))

    def test_series_binding_corruption(self):
        from research import series_dossiers as sd
        for family in sd.FAMILIES:
            changed = deepcopy(self.receipt[family])
            next(iter(changed["controls"].values()))["actual"] = None
            with self.subTest(family=family), self.assertRaisesRegex(ValueError, "changed replay"):
                sd.check_table({**self.receipt, family: changed})
        changed = deepcopy(self.receipt["briefs"])
        changed["op/convert"]["branches"]["supported"]["controls"][0]["id"] = "quantity-P1"
        with self.assertRaisesRegex(ValueError, "wrong series binding"):
            sd.assemble(dict(self.receipt, briefs=changed), ([], []))

    def test_scalar_dossiers(self):
        from research import scalar_dossiers as sd
        # Simulated registry only. Publication checks require actual pinned eligibility.
        ids = set(sd.BY_OP.values()) | set(("operational-procedure guard-approval guard-refresh "
              "authority-historical authority-receipt authority-extension guard-exclusion authority-gaps").split())
        keys = {("claim", name, 1) for name in ids}
        editions = [dict(claim=k, pending=False) for k in sorted(keys)]
        r = sd.assemble(self.receipt, (keys, editions))
        self.assertEqual((len(r["dossiers"]), r["branches"], r["tested"], r["selected_branches"]),
                         (15, 90, 136, 0))
        self.assertEqual(set(r["evidence"]["index"]), ids - {"operational-procedure"})
        seen, static = [], []
        for op, item in r["dossiers"].items():
            self.assertIsNone(item["protected_decision"])
            self.assertIsNone(item["selection"])
            self.assertEqual(set(item["branches"]), set(sd.BRANCHES) | {"conflict"})
            for branch, entry in item["branches"].items():
                self.assertTrue(entry["cases"])
                for key, case in entry["cases"].items():
                    seen.append(key)
                    self.assertEqual(sd.scalar.fingerprint(r["receipts"][key]), case["receipt"])
                    role = case["proposed"]
                    if case["independent_replay"]:
                        static.append(key)
                        self.assertEqual(case["origin"], "developer")
                        self.assertEqual(case["independent_replay"]["agreement"], "class-only")
                    if branch in ("unauthorized", "unsupported", "malformed"):
                        self.assertFalse(role["mathematical_context"])
                    if branch == "supported" and op != "if":
                        self.assertEqual(role["mathematical_context"], [sd.BY_OP[op]])
                    if branch == "conflict":
                        self.assertIn("guard-exclusion", role["host"])
                    if key in ("and-mask-left", "or-mask-right"):
                        self.assertEqual(role["host"], ["authority-gaps"])
        self.assertCountEqual(seen, list(r["receipts"]))
        self.assertEqual(len(static), 30)
        with self.assertRaisesRegex(ValueError, "ineligible scalar"):
            sd.assemble(self.receipt, (keys - {("claim", "operational-procedure", 1)}, editions))

    def test_scalar_binding_corruption(self):
        from research import scalar_dossiers as sd
        changed = deepcopy(self.receipt["briefs"])
        changed["op/add"]["branches"]["supported"]["controls"][0]["id"] = "abs-zero"
        with self.assertRaisesRegex(ValueError, "wrong scalar branch"):
            sd.assemble(dict(self.receipt, briefs=changed), ([], []))
        scalar = deepcopy(self.receipt["scalar"])
        scalar["controls"][0]["actual"]["steps"] = 0
        with self.assertRaisesRegex(ValueError, "changed scalar receipt"):
            sd.assemble(dict(self.receipt, scalar=scalar), ([], []))

    def test_conditional_trace_on_equal_branches(self):
        import json
        from research.scalar_selection import evaluate, witness

        def changed(doc, request):
            result = evaluate(doc, request)
            pair = json.loads(request)
            if pair["x"] == pair["y"]:
                result["visited"][-1] = "/definitions/left"
            return result

        self.assertEqual(len(witness()["cases"]), 6)
        with self.assertRaisesRegex(ValueError, "conditional witness mismatch"):
            witness(changed)

    def test_sample_dossiers(self):
        from research import sample_dossiers as sd
        # Simulated eligibility here only. The command obtains real SCES assessments.
        names = ("aggregate-fixed-weights aggregate-pooled-means aggregate-allocation aggregate-extrema "
                 "authority-extension authority-historical authority-receipt finite-center "
                 "finite-distinct finite-union guard-approval guard-exclusion guard-refresh hf-inverse "
                 "hf-jump hf-linear hf-median hf-three operational-procedure rank-pooling rank-recoding "
                 "rank-ties scale-method-choice scale-ordinal scale-ratio stevens-caution summary-mean "
                 "summary-range").split()
        claims = {("claim", name, 2 if name in sd.SECOND else 1) for name in names}
        editions = [dict(claim=k, pending=False) for k in sorted(claims)]
        r = sd.assemble(self.receipt, (claims, editions))
        self.assertEqual((len(r["dossiers"]), r["branches"], r["tested"], r["selected_branches"]),
                         (8, 48, 80, 0))
        self.assertEqual(set(r["evidence"]["index"]), set(names) - {"operational-procedure"})
        self.assertEqual(len(r["predictions"]), 60)
        pooled = r["pooled"]
        self.assertEqual(pooled["request"]["grouped"], sd.pin(r["receipts"]["w08"]["request"]))
        self.assertEqual(pooled["actual"]["counts"], {"a": 1, "b": 4})
        self.assertEqual(pooled["actual"]["value"], sd.sample.q("2"))
        self.assertEqual(pooled["actual"]["evidence_status"], "unverified")
        seen = []
        for op, item in r["dossiers"].items():
            self.assertIsNone(item["selection"])
            self.assertIsNone(item["protected_decision"])
            self.assertEqual(set(item["branches"]), set(sd.BRANCHES))
            for branch, entry in item["branches"].items():
                self.assertEqual(entry["requirement"]["decision"], op + " / " + branch)
                for key, control in entry["controls"].items():
                    seen.append(key)
                    self.assertEqual(sd.pin(r["receipts"][key]), control["receipt"])
                    for group in control["proposed"].values():
                        self.assertLessEqual(set(group), set(r["evidence"]["index"]))
            self.assertEqual(r["conflicts"][op]["status"], "matched")
            self.assertNotIn("value", r["conflicts"][op]["actual"])
        self.assertCountEqual(seen, list(r["receipts"]))
        quantiles = r["dossiers"]["quantile"]["branches"]["supported"]["controls"]
        for key in ("q08", "q09", "q10"):
            self.assertFalse(quantiles[key]["proposed"]["mathematical_context"])
            self.assertFalse(quantiles[key]["proposed"]["limits"])
        self.assertEqual({key for key, row in quantiles.items() if "rank-ties" in
                          row["proposed"]["limits"]}, {"q01", "q07"})
        self.assertEqual({key for key, row in quantiles.items() if "rank-pooling" in
                          row["proposed"]["limits"]}, {"q07"})
        median = r["dossiers"]["median"]["branches"]["supported"]["controls"]
        self.assertFalse(any(median["m07"]["proposed"].values()))
        self.assertEqual(median["m01"]["proposed"]["mathematical_context"], ["hf-median"])
        weighted = r["dossiers"]["weighted-mean"]["branches"]["supported"]["controls"]
        for key in ("w01", "w08", "w09"):
            basis = weighted[key]["proposed"]["mathematical_context"]
            self.assertIn("aggregate-fixed-weights", basis)
            self.assertEqual("aggregate-pooled-means" in basis, key == "w08")
        for op in ("min", "max", "sum"):
            controls = r["dossiers"][op]["branches"]["supported"]["controls"]
            for case in controls.values():
                roles = case["proposed"]
                if op == "sum":
                    self.assertIn("aggregate-allocation", roles["limits"])
                    self.assertNotIn("aggregate-allocation", roles["mathematical_context"])
                else:
                    self.assertIn("aggregate-extrema", roles["mathematical_context"])
        self.assertIn("hf-linear", quantiles["q03"]["proposed"]["mathematical_context"])
        self.assertEqual(r["conflicts"]["count"]["actual"]["population"]["sets"]["included"]
                         ["pending"], ["b"])
        with self.assertRaisesRegex(ValueError, "ineligible sample premise"):
            sd.assemble(self.receipt, (claims - {("claim", "operational-procedure", 1)}, editions))
        with self.assertRaisesRegex(ValueError, "unresolved"):
            sd.assemble(self.receipt, (claims, editions[1:]))

    def test_sample_trace_false_agreement(self):
        from research import sample_dossiers as sd
        answers = sd.predictions()
        for key, field, value in [("l01", "contributor", "c"), ("q07", "contributors", ["c", "c"]),
                                  ("q03", "upper_weight", sd.sample.q("1/4")),
                                  ("w01", "denominator", sd.sample.q("5")),
                                  ("a01", "numerator", sd.sample.q("0")),
                                  ("m01", "ranks", [True, 3]), ("w06", "numerator", sd.sample.q("2")),
                                  ("c04", "value", sd.sample.q("0"))]:
            row = deepcopy(self.receipt["sample"]["controls"][key])
            row["actual"][field] = value
            with self.assertRaisesRegex(ValueError, "trace"):
                sd.compare(row, answers[key])

    def test_wrong_sample_binding(self):
        from research import sample_dossiers as sd
        branches = deepcopy(self.receipt["briefs"])
        branches["op/count"]["branches"]["supported"]["controls"][0]["id"] = "s01"
        with self.assertRaisesRegex(ValueError, "incorrect sample binding"):
            sd.assemble(dict(self.receipt, briefs=branches), ([], []))

    def test_reconciliation(self):
        r = self.receipt
        self.assertEqual((r["operation_count"], r["branch_count"]), (70, 420))
        self.assertEqual((r["tested"], r["independent_answers"], r["developer_answers"]), (573, 543, 30))
        self.assertEqual(r["failed"], [])
        self.assertEqual(r["ungraded"], [])
        self.assertEqual(sum(bool(b["tested"]) for b in r["briefs"].values()), 70)
        for op, brief in r["briefs"].items():
            self.assertIsNone(brief["protected_decision"])
            self.assertIsNone(brief["independent_execution"])
            for branch, entry in brief["branches"].items():
                self.assertEqual(entry["requirement"]["review"], "open")
                self.assertEqual(entry["sample"] == "ungraded", op + "/" + branch in r["ungraded"])
        self.assertEqual(r["briefs"]["op/add"]["branches"]["malformed"]["controls"][0]["origin"],
                         "developer")
        self.assertEqual(r["briefs"]["op/get"]["independent_answers"], 7)

    def test_local_schema_dependencies_are_bound(self):
        import json
        from pathlib import PurePosixPath
        from research import membership_controls
        from research.ledger import ROOT

        def links(node):
            if isinstance(node, dict):
                if "$ref" in node:
                    yield node["$ref"].split("#", 1)[0]
                for value in node.values():
                    yield from links(value)
            if isinstance(node, list):
                for value in node:
                    yield from links(value)

        groups = [files for module in SCOPED.values() for files in module.FILES.values()]
        for group in (self.receipt["sources"], membership_controls.FILES, *groups):
            for source in group:
                if source.endswith(".schema.json"):
                    for ref in links(json.loads((ROOT.parent / source).read_bytes())):
                        if ref:
                            self.assertIn(str(PurePosixPath(source).parent / ref), group, source)

    def test_shared_inspection_cannot_be_erased_across_all_stages(self):
        from research import membership_controls
        for name, module in (("membership", membership_controls), *SCOPED.items()):
            for f in module.OPS:
                key = f + "7"
                row = deepcopy(self.receipt[name]["controls"][name + "-" + key])
                denied = deepcopy(row["actual"])
                denied["decision"]["decision"] = "denied"
                for stage in ("start", "end", "after", "crossed"):
                    denied[stage]["decision"] = module.fingerprint(denied["decision"])
                    row["actual"][stage]["inspection"] = {}
                self.assertFalse(module.matches(key, row["request"], denied))
                self.assertFalse(module.matches(key, row["request"], row["actual"]))

    def test_static_class_agreement_preserves_path_discrepancies(self):
        from research.operation_briefs import static_review
        scalar = self.receipt["scalar"]
        reviews = static_review(scalar)
        self.assertEqual(len(reviews), 30)
        for row in scalar["controls"]:
            key = row["id"]
            if key not in reviews:
                continue
            review = reviews[key]
            self.assertEqual(row["actual"]["error"], review["predicted_class"])
            self.assertNotEqual(review["predicted_path"], review["observed_path"])
            self.assertIsNone(review["release_decision"])
            branch = "malformed" if key.startswith("arity/") else "unsupported"
            brief = self.receipt["briefs"]["op/" + row["operation"]]
            control, = brief["branches"][branch]["controls"]
            self.assertEqual(control["origin"], "developer")
            self.assertEqual(control["independent_replay"], review)
        changed = deepcopy(scalar)
        edited = next(r for r in changed["controls"] if r["id"] == "type/add")
        edited["actual"]["message"] = "/result/args/0/type: type future"
        with self.assertRaisesRegex(ValueError, "changed static scalar replay"):
            static_review(changed)
        changed["controls"].remove(edited)
        with self.assertRaisesRegex(ValueError, "missing static scalar replay"):
            static_review(changed)

    def test_adverse_controls(self):
        cases = self.receipt["adverse"]["controls"]
        self.assertEqual(len(cases), 25)
        for key, row in cases.items():
            answer = row["answer"]
            brief = self.receipt["briefs"]["op/" + answer["operation"]]
            controls = brief["branches"][answer["branch"]]["controls"]
            self.assertIn("challenge/" + key, [c["id"] for c in controls])
            if "program" not in row:
                self.assertEqual(set(row["actual"]), {"error", "reason"})
                self.assertEqual(row["actual"]["error"], answer["expected"])
        for op, value in (("and", False), ("or", True)):
            r = cases[op + "-counterexample"]["actual"]
            self.assertIs(r["value"], value)
            self.assertEqual(r["gaps"][0]["path"], "/inputs/x1")
        conditional = cases["if-counterexample"]["actual"]
        self.assertEqual(conditional["visited"], ["/result", "/result/args/0"])
        self.assertEqual(conditional["status"], "conflicting")
        self.assertNotIn("value", conditional)
        self.assertEqual(cases["not-counterexample"]["actual"]["status"], "failed")
        self.assertEqual(cases["subtract-counterexample"]["actual"]["value"]["numerator"], "1")

    def test_altered_adverse_report(self):
        altered = deepcopy(self.receipt["adverse"])
        altered["controls"]["and-counterexample"]["actual"]["gaps"].clear()
        with (patch("research.operation_briefs.adverse.report", return_value=altered),
              patch("research.operation_briefs.mixed_grants.report", return_value=self.receipt["mixed_grants"]),
              patch("research.operation_briefs.scalar_grants.report", return_value=self.receipt["scalar_grants"]),
              patch("research.operation_briefs.bounds.report", return_value=self.receipt["bounds"])):
            with self.assertRaisesRegex(ValueError, "changed adverse replay"):
                report()

    def test_historical_grants_complete(self):
        from research import mixed_grants as mg
        run = self.receipt["mixed_grants"]
        self.assertEqual(set(run["controls"]), mg.OPS)
        for op, row in run["controls"].items():
            case, actual = row["pair"], row["actual"]
            replay = actual["replay"]
            self.assertEqual(actual["visits"], [replay["start"]["inputs"]])
            self.assertNotEqual(replay["after"]["inputs"], actual["visits"][0])
            self.assertEqual(replay["crossed"]["outcome"], "unauthorized")
            self.assertEqual(replay["after"], replay["crossed"])
            self.assertTrue(mg.matches(op, case, actual))
            if op in mg.OPERATIONS:
                self.assertEqual(case["original"]["descriptor"], case["replacement"]["descriptor"])
                self.assertEqual(case["original"]["understood"], case["replacement"]["understood"])
                self.assertNotEqual(case["original"]["decisions"], case["replacement"]["decisions"])
                for name in ("expected", "alternate"):
                    self.assertEqual(case[name]["admission"], "inspection-only")
                    self.assertEqual(case[name]["computation"], "unsupported-computation")
                self.assertEqual(case["expected"]["interpretation"], "conditional-description")
                expected = "inapplicable" if op == "transcendental" else "failed-premise"
                self.assertEqual(case["alternate"]["interpretation"], expected)
            changed = deepcopy(actual)
            changed["replay"]["crossed"]["calculation"] = False
            self.assertFalse(mg.matches(op, case, changed))
            changed = deepcopy(actual)
            changed["visits"].append(replay["after"]["inputs"])
            self.assertFalse(mg.matches(op, case, changed))

    def test_mixed_grant_input_identity(self):
        from research import mixed_grants as mg
        args = [deepcopy(self.receipt[k]) for k in ("sample", "linear", "specialist")]
        key = "op/fit/"
        controls = args[2]["controls"]
        controls[key + "adverse"]["decisions"] = controls[key + "baseline"]["decisions"]
        with patch.object(mg, "execute", side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, "identical substitution"):
                mg.report(*args)

    def test_scalar_replacements_reuse_verified_cases(self):
        from research import scalar_grants as sg
        from research.scalar_controls import SCOPE
        originals = {row["id"]: row for row in self.receipt["scalar"]["controls"]}
        controls = self.receipt["scalar_grants"]["controls"]
        self.assertEqual(set(controls), set(SCOPE))
        for op, row in controls.items():
            pair = row["pair"]
            for side, expected in (("original", "expected"), ("replacement", "alternate")):
                scalar = originals[pair["answer"][side]]
                self.assertEqual(scalar["operation"], op)
                self.assertEqual(scalar["actual"]["status"], "known")
                self.assertEqual(scalar["actual"]["gaps"], [])
                self.assertEqual(wire(pair[side]), wire({k: scalar[k] for k in ("program", "inputs")}))
                self.assertEqual(wire(pair[expected]), wire(scalar["actual"]))
            actual = deepcopy(row["actual"])
            self.assertTrue(sg.matches(op, pair, actual))
            actual["visits"].append(actual["replay"]["after"]["inputs"])
            self.assertFalse(sg.matches(op, pair, actual))
            actual["visits"].pop()
            actual["replay"]["crossed"]["value"] = False
            self.assertFalse(sg.matches(op, pair, actual))

    def test_scalar_grant_receipt_drift(self):
        from research import scalar_grants as sg
        changed = deepcopy(self.receipt["scalar_grants"])
        changed["controls"]["if"]["pair"]["alternate"]["value"] = True
        with patch.object(sg, "report", return_value=changed):
            with self.assertRaisesRegex(ValueError, "changed scalar grant replay"):
                report()

    def test_method_rejection_precedes_execution(self):
        from research import binding_controls as bc
        with patch("measurement.method.QuantityEvaluation", side_effect=AssertionError):
            for k in ("M3", "M4", "M5", "M6", "M8"):
                out = bc.execute(k, bc.request(k))
                self.assertEqual(out["error"], "unsupported" if k == "M6" else "invalid")

    def test_conditional_comparison(self):
        from research import binding_controls as bc
        cases = self.receipt["binding"]["controls"]
        for suffix, expected in (("1", True), ("2", True), ("3", False)):
            report = cases["binding-C" + suffix]["actual"]
            self.assertEqual(report["context"]["outcome"], "valid-comparison")
            self.assertIs(report["le"], expected)
        with patch.object(bc.UnitSystem, "convert", side_effect=AssertionError):
            for k in ("C4", "C5", "C6", "C8"):
                out = bc.execute(k, bc.request(k))
                self.assertNotIn("le", out)
                self.assertNotIn("conversion", out)
        proxy = cases["binding-A3"]["actual"]
        self.assertEqual((proxy["direct_status"], proxy["outcome"]), ("supported", "excluded"))
        self.assertNotIn("value", proxy)
        mismatch = cases["binding-A6"]["actual"]["context"]
        self.assertEqual(mismatch["outcome"], "unsupported-interpretation")
        self.assertEqual(mismatch["exclusions"], ["denominator"])

    def test_binding_grants_do_not_cross_valid_requests(self):
        from research import binding_controls as bc
        for f in bc.OPS:
            k = f + "7"
            row = self.receipt["binding"]["controls"]["binding-" + k]
            case, actual = row["request"], row["actual"]
            self.assertEqual(case["original"], bc.request(f + "1"))
            self.assertEqual(case["replacement"], bc.request(f + "2"))
            self.assertEqual(actual["calculation"], bc.execute(f + "1", case["original"]))
            self.assertEqual(actual["crossed"]["outcome"], "unauthorized")
            self.assertNotIn("calculation", actual["crossed"])
            self.assertTrue(bc.matches(k, case, actual))
            changed = deepcopy(case)
            changed["replacement"] = changed["original"]
            self.assertFalse(bc.matches(k, changed, actual))

    def test_matching_conditions_do_not_establish_discrimination(self):
        from commons_engine import encode
        from measurement import discrimination as disc
        from research import binding_controls as bc
        from research.discrimination_example import example, band
        doc = example()
        for side in ("left", "right"):
            # 99 scores at 100 and one score at 50.
            doc[side].update(mean=dict(numerator="199", denominator="2"),
                             ceiling_share=dict(numerator="99", denominator="100"))
        doc["analysis"]["interval"] = band(-1, 1)
        pin = bc.fingerprint(doc)
        decisions = {disc.binding(pin, p): "supported" for p in disc.PREMISES}
        decisions[disc.binding(pin, "discrimination")] = "excluded"
        result = disc.assess(encode(doc), pin, decisions=decisions)
        self.assertTrue(result["observed_tie"])
        self.assertEqual(result["inference"], "insufficient-sensitivity")
        self.assertNotIn("criterion", result)

    def test_trace_status_and_evidence(self):
        cases = self.receipt["trace"]["controls"]
        for i in range(1, 5):
            row = cases["trace-E" + str(i)]
            result = row["actual"]["result"]
            self.assertEqual(result["status"], "unresolved" if i in (2, 4) else "unqualified")
            self.assertEqual(result["trace"][0]["identity"], result["identity"])
            self.assertEqual(result["trace"][0]["evidence"], row["request"]["documents"][0]["evidence"])
        answer = cases["trace-E2"]["actual"]["result"]
        self.assertIs(answer["value"], False)
        self.assertEqual(answer["unknown"], [{"id": "d", "field": "revision"}])
        self.assertIsNone(cases["trace-E4"]["actual"]["result"]["value"]["revision"]["equal"])

    def test_trace_order_and_host_guards(self):
        from research import trace_controls as tc
        with patch.object(tc, "Engine", side_effect=AssertionError):
            for k in ("C7", "E7", "C8", "E8"):
                case = tc.request(k)
                self.assertEqual(tc.execute(k, case)["phase"], "host")
                if k == "C8":
                    case["documents"].reverse()
                    self.assertEqual(tc.gate(case), "conflicting-edition")
                elif k == "E8":
                    rule = case["documents"][0]["rules"]["operations"]["check"]
                    case["host"]["expected"] = tc.fingerprint(rule)
                    self.assertIsNone(tc.gate(case))
                else:
                    host = case["host"]
                    host["current"].append(host["cached"])
                    self.assertEqual(tc.gate(case), "withdrawn")
                    host["withdrawn"].clear()
                    self.assertIsNone(tc.gate(case))
        execute = tc.execute

        def reorder(k, case):
            out = execute(k, case)
            if k == "E4":
                value = out["result"]["value"]
                out["result"]["value"] = dict(reversed(list(value.items())))
            return out

        with patch.object(tc, "execute", side_effect=reorder):
            self.assertFalse(tc.report()["controls"]["trace-E4"]["matched"])

    def test_withdrawn_rule_evidence_is_visible_even_with_known_fields(self):
        from research import trace_controls as tc
        case = tc.request("E1")
        doc = case["documents"][0]
        doc["evidence"]["basis"] = dict(doc["evidence"]["fixture"], status="withdrawn")
        doc["rules"]["operations"]["check"]["evidence"] = ["basis"]
        result = tc.execute("E1", case)["result"]
        self.assertEqual(result["status"], "unresolved")
        self.assertEqual(result["trace"][0]["evidence"]["basis"]["status"], "withdrawn")
        self.assertIsNone(result["value"])
        self.assertIsNone(result["identity"]["approval"])

    def test_coverage_metadata_and_profiles(self):
        rows = self.receipt["trace"]["controls"]
        base, revised, limited = [rows["trace-C" + i]["actual"]["result"] for i in "123"]
        self.assertEqual(base["operations"], revised["operations"])
        self.assertNotEqual(base["sha256"], revised["sha256"])
        self.assertEqual(base["source"], revised["source"])
        self.assertEqual(set(base["operations"]) - set(limited["operations"]), {"check"})
        self.assertIn("rule", limited["coverage"]["exclusions"])
        for i in "456":
            self.assertEqual(rows["trace-C" + i]["actual"]["phase"], "open")

    def test_release_pair_impacts(self):
        cases = self.receipt["diff"]["controls"]
        brief = self.receipt["briefs"]["op/release-diff"]
        self.assertEqual(brief["tested"], 8)
        self.assertEqual([c["id"] for c in brief["conflicts"]], ["diff-R8"])
        for key, case in cases.items():
            result = case["actual"]
            if "error" in result:
                self.assertEqual(set(result), {"error", "reason"})
                self.assertEqual(result["error"], "unsupported" if key == "diff-R6" else "invalid")
                continue
            self.assertEqual(result["admission"], "inspection-only")
            self.assertEqual(result["compatibility"], "not-assessed")
            for side in ("before", "after"):
                self.assertEqual(result[side]["sha256"], case["request"][side][-1]["sha256"])
        for name, component in (("R2", "projection"), ("R3", "evidence")):
            records = cases["diff-" + name]["actual"]["records"]
            a, b = records[0]["before"][0], records[0]["after"][0]
            self.assertEqual([field for field in a if a[field] != b[field]], [component])
        derived = cases["diff-R2"]["actual"]["records"][1]
        self.assertEqual(derived["reason"], "dependent")
        self.assertEqual(derived["before"], derived["after"])

    def test_release_pair_preflight_and_result_drift(self):
        from research import diff_controls as dc
        original = dc.request

        def substitute(k):
            pair = original(k)
            if k == "R8":
                pair["before"], pair["after"] = pair["after"], pair["before"]
            return pair

        with patch.object(dc, "request", side_effect=substitute), patch.object(dc, "execute") as call:
            with self.assertRaisesRegex(ValueError, "changed diff request"):
                dc.report()
            call.assert_not_called()
        with patch.object(dc, "RESULTS", "0" * 64), patch.object(dc, "execute") as call:
            with self.assertRaisesRegex(ValueError, "changed diff result pins"):
                dc.report()
            call.assert_not_called()
        execute = dc.execute

        def omit(k, case):
            result = execute(k, case)
            if k == "R2":
                result["records"].pop()
            return result

        with patch.object(dc, "execute", side_effect=omit):
            run = dc.report()
            self.assertEqual(run["failed"], 1)
            self.assertFalse(run["controls"]["diff-R2"]["matched"])

    def test_access_profiles(self):
        from research import access_controls as ac
        from research.series import BRANCHES
        rows = self.receipt["access"]["controls"]
        self.assertEqual(len(rows), 24)
        for f, operation in ac.OPS.items():
            brief = self.receipt["briefs"]["op/" + operation]
            self.assertEqual(brief["independent_answers"], 8)
            for index, branch in enumerate(BRANCHES, 1):
                key = f + str(index)
                row = rows["access-" + key]
                cases = brief["conflicts"] if index == 8 else brief["branches"][branch]["controls"]
                control, = [c for c in cases if c["id"] == "access-" + key]
                self.assertEqual(control["boundary"], ac.boundary(key))
                actual = deepcopy(row["actual"])
                if key == "D8":
                    actual["reverse"] = dict(eligible={})
                elif "error" in actual:
                    actual["stage"] = "describe"
                elif f == "D":
                    actual["eligible"]["other"] = {}
                elif f == "C":
                    actual["catalog"]["records"] = True
                else:
                    actual["files"].pop(ac.BODY)
                self.assertFalse(ac.matches(key, row["request"], actual), key)
        with patch.object(ac, "ORACLE", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed access"):
                ac.report()

    def test_access_inputs_checked_before_loading(self):
        from research import access_controls as ac
        original = ac.request

        def changed(k):
            case = original(k)
            if k == "D2":
                case["archives"].reverse()
            return case

        with patch.object(ac, "execute") as execute:
            with patch.object(ac, "REQUESTS", "0"*64):
                with self.assertRaisesRegex(ValueError, "changed access request pins"):
                    ac.report()
            with patch.object(ac, "request", side_effect=changed):
                with self.assertRaisesRegex(ValueError, "changed access request"):
                    ac.report()
            execute.assert_not_called()

    def test_access_open_preconditions(self):
        from research import access_controls as ac
        with patch.object(ac.Engine, "describe", side_effect=AssertionError):
            for k in ("C4", "C5", "C6", "C7", "C8"):
                self.assertEqual(ac.execute(k, ac.request(k))["stage"], "approval" if k == "C7" else "open")
        for k in ("O4", "O5", "O7", "O8"):
            self.assertNotIn("files", self.receipt["access"]["controls"]["access-" + k]["actual"])

    def test_open_product_snapshot_and_authority(self):
        from base64 import b64decode
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from research import access_controls as ac
        with TemporaryDirectory() as root:
            path = Path(root, "input.zip")
            for k, status in (("O1", "historical"), ("O2", "unqualified")):
                case = ac.request(k)
                path.write_bytes(b64decode(case["archives"][0]))
                approval = None
                if case["approvals"]:
                    grant = case["approvals"][case["expected"]]
                    approval = ac.Approval(wire(grant["record"]), expected_sha256=grant["trusted"],
                                           replay_at=case["replay"])
                reader, files = ac.Engine.open_product(path, sha256=case["expected"], approval=approval)
                path.write_bytes(b64decode(ac.request("O5")["archives"][0]))
                self.assertEqual(files, ac.package("A" if k == "O1" else "B")[1])
                self.assertEqual(reader.run("lookup", id=ac.SYSTEM)["status"], status)
                with self.assertRaisesRegex(ac.DataError, "attachment digest mismatch"):
                    ac.Engine.open_product(path)

    def test_bounds_profiles(self):
        from research import bounds_controls as bc
        from research.series import BRANCHES
        controls = self.receipt["bounds"]["controls"]
        self.assertEqual(len(controls), 16)
        for f, op in bc.OPS.items():
            brief = self.receipt["briefs"]["op/" + op]
            self.assertEqual(brief["independent_answers"], 8)
            for i, branch in enumerate(BRANCHES, 1):
                key = f + str(i)
                label = "bounds-" + key
                cases = brief["conflicts"] if i == 8 else brief["branches"][branch]["controls"]
                control, = [c for c in cases if c["id"] == label]
                row = controls[label]
                actual = deepcopy(row["actual"])
                if "program" in row["request"]:
                    self.assertEqual(control["boundary"], "scalar-expression")
                if i == 7:
                    original = "B1" if f == "B" else "P2"
                    self.assertEqual(row["request"], bc.request(original))
                    actual["crossed"]["value"] = 0
                elif key == "B2":
                    actual["verified"] -= 1
                elif key == "B3":
                    actual["detail"] = "integer-bits"
                elif "value" in actual:
                    actual["steps"] = True
                else:
                    actual["value"] = bc.q(0)
                self.assertFalse(bc.matches(key, row["request"], actual), key)
        with patch.object(bc, "ORACLE", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed bounds"):
                bc.report()

    def test_bounds_rejects_changed_inputs_before_spending_budget(self):
        from research import bounds_controls as bc
        with patch.object(bc, "boundary") as boundary:
            with patch.object(bc, "REQUESTS", "0"*64):
                with self.assertRaisesRegex(ValueError, "changed bounds request pins"):
                    bc.report()
            with patch.object(bc, "replacement", return_value=bc.request("P2")):
                with self.assertRaisesRegex(ValueError, "changed bounds request"):
                    bc.report()
            original = bc.request

            def drift(k):
                case = original(k)
                if k == "P4":
                    case["program"]["result"]["args"][1] = bc.literal(1, 3)
                return case

            with patch.object(bc, "request", side_effect=drift):
                with self.assertRaisesRegex(ValueError, "changed bounds request"):
                    bc.report()
            boundary.assert_not_called()

    def test_bounds_shared_prefix_and_diagnostics(self):
        from research import bounds_controls as bc
        controls = self.receipt["bounds"]["controls"]
        before = controls["bounds-B2"]["actual"]
        after = controls["bounds-B3"]["actual"]
        self.assertEqual(after["prefix"], bc.fingerprint(before))
        self.assertEqual((before["initial"], before["verified"], after["attempt"]), (0, 1048576, 1048577))
        for key in ("B5", "B6", "P5"):
            with patch.object(bc.expression, "Evaluation") as evaluation:
                self.assertEqual(bc.evaluate(bc.request(key))["stage"], "compile")
                evaluation.assert_not_called()
        for f in bc.OPS:
            with patch.object(bc, "scalar", wraps=bc.scalar) as scalar:
                result = bc.probe(bc.contract(f), bc.request(f + "7"), bc.replacement(f), bc.scalar)
                scalar.assert_called_once_with(wire(bc.request(f + "7")))
                self.assertEqual(result["after"]["outcome"], "unauthorized")

    def test_mapping_profiles(self):
        from research import mapping_controls as mc
        from research.series import BRANCHES
        controls = self.receipt["mapping"]["controls"]
        self.assertEqual(len(controls), 16)
        for f, operation in mc.OPS.items():
            brief = self.receipt["briefs"]["op/" + operation]
            self.assertEqual(brief["independent_answers"], 8)
            for i, branch in enumerate(BRANCHES, 1):
                key = f + str(i)
                label = "mapping-" + key
                cases = brief["conflicts"] if i == 8 else brief["branches"][branch]["controls"]
                control, = [c for c in cases if c["id"] == label]
                row = controls[label]
                actual = deepcopy(row["actual"])
                if i == 7:
                    self.assertEqual(row["request"], mc.request(f + "1"))
                    actual["crossed"]["value"] = 1
                elif key in ("O4", "O8"):
                    self.assertEqual(control["boundary"], "mapped-judgment")
                    actual["left"]["category"] = "9"
                elif key == "L4":
                    self.assertEqual(control["boundary"], "host-only")
                    actual["value"] = "low"
                elif "error" in actual:
                    actual["detail"] = "unrelated"
                elif f == "O":
                    actual["admissible"] = int(actual["admissible"])
                else:
                    actual["value"] = "high" if i == 1 else "low"
                self.assertFalse(mc.matches(key, row["request"], actual), key)
        with patch.object(mc, "ORACLE", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed mapping"):
                mc.report()

    def test_mapping_request_binding(self):
        from research import mapping_controls as mc
        rows = self.receipt["mapping"]["controls"]
        for a, b in (("O1", "O2"), ("O2", "O1")):
            row = rows["mapping-" + a]
            self.assertFalse(mc.matches(b, row["request"], row["actual"]))
        row = rows["mapping-L5"]
        self.assertFalse(mc.matches("L5", dict(row["request"], label="red"), row["actual"]))
        with patch.object(mc, "REQUESTS", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed mapping request pins"):
                mc.report()
        original = mc.request
        with (patch.object(mc, "request", side_effect=lambda k: original("O2" if k == "O1" else k)),
              patch.object(mc, "execute") as execute):
            with self.assertRaisesRegex(ValueError, "changed mapping request"):
                mc.report()
            execute.assert_not_called()

    def test_mapping_evidence_boundaries(self):
        from research import mapping_controls as mc
        with patch.object(mc.scales, "lookup") as reader:
            self.assertEqual(mc.execute("L4", mc.request("L4"))["stage"], "host")
            reader.assert_not_called()
        for key in ("O4", "O8"):
            case = mc.request(key)
            case["body"]["left"]["ratings"]["two"] = "9"
            restored = mc.execute(key, case)
            self.assertEqual(restored["relation"], "lower")
            case["body"]["link"]["uncertainty"] = mc.pin("different")
            withheld = mc.execute(key, case)
            self.assertEqual(withheld["reason"], "unverified link")
            self.assertNotIn("relation", withheld)

    def test_order_profiles(self):
        from research import order_controls as oc
        from research.series import BRANCHES
        controls = self.receipt["order"]["controls"]
        self.assertEqual(len(controls), 24)
        for f, op in oc.OPS.items():
            brief = self.receipt["briefs"]["op/" + op]
            self.assertEqual(brief["independent_answers"], 8)
            for i, branch in enumerate(BRANCHES, 1):
                key = f + str(i)
                label = "order-" + key
                cases = brief["conflicts"] if i == 8 else brief["branches"][branch]["controls"]
                self.assertIn(label, [c["id"] for c in cases])
                row = controls[label]
                actual = deepcopy(row["actual"])
                if i == 7:
                    self.assertEqual(row["request"], oc.request(f + "1"))
                    actual["after"]["value"] = False
                elif i in (5, 6):
                    actual["detail"] = "unrelated"
                elif f == "R":
                    actual["value"] = int(actual.get("value", False))
                elif f == "G":
                    actual["guards"]["c"]["t"] = 0
                else:
                    actual["frontier"] = ["b"]
                self.assertFalse(oc.matches(key, row["request"], actual), key)
        with patch.object(oc, "ORACLE", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed order"):
                oc.report()

    def test_conflicting_host_premise_prevents_ordering(self):
        from research import order_controls as oc
        from commons_engine import encode
        for f, premise in (("R", "endpoint-support"), ("G", "guards")):
            case = oc.request(f + "1")
            reader = oc.reader(f)
            host = oc.decisions(f, case)
            key = oc.fingerprint(case)
            host[reader.binding(key, premise)] = "conflicting"
            actual = reader.assess(encode(case), key, decisions=host)
            expected = oc.envelope(f, case)
            expected["review"][premise] = "conflicting"
            expected["outcome"] = "insufficient-evidence"
            self.assertEqual(encode(actual), encode(expected))

    def test_history_profiles(self):
        from research import history_controls as hc
        from research.series import BRANCHES
        controls = self.receipt["history"]["controls"]
        self.assertEqual(len(controls), 24)
        for f, op in hc.OPS.items():
            brief = self.receipt["briefs"]["op/" + op]
            self.assertEqual(brief["independent_answers"], 8)
            for i, branch in enumerate(BRANCHES, 1):
                key = f + str(i)
                label = "history-" + key
                cases = brief["conflicts"] if i == 8 else brief["branches"][branch]["controls"]
                self.assertIn(label, [c["id"] for c in cases])
                row = controls[label]
                actual = deepcopy(row["actual"])
                if i == 7:
                    self.assertEqual(row["request"], hc.request(f + "1"))
                    actual["crossed"]["value"] = 0
                elif key == "S2":
                    actual["added"].remove("b")
                elif key == "I4":
                    actual["status"] = "conditional"
                else:
                    actual["value"] = 42
                self.assertFalse(hc.matches(key, row["request"], actual), key)
        with patch.object(hc, "ORACLE", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed history"):
                hc.report()

    def test_absent_history_never_executes_trace(self):
        from research import history_controls as hc
        branch = self.receipt["briefs"]["op/sequence"]["branches"]["missing"]
        self.assertEqual(branch["controls"][0]["boundary"], "host-only")
        with patch.object(hc.history, "trace") as reader:
            self.assertEqual(hc.execute("S4", hc.request("S4"))["stage"], "host")
            reader.assert_not_called()
        substituted = hc.request("S1")
        substituted["records"][substituted["target"]]["baseline"] = "a"
        self.assertIn("unexpected history digest", hc.execute("S1", substituted)["detail"])

    def test_sheet_must_be_complete_before_replay(self):
        from research import membership_controls as mc
        answers = [row["answer"] for row in self.receipt["membership"]["controls"].values()]
        for sheet in (answers[:-1], answers + answers[:1], [dict(answers[0], branch="missing"), *answers[1:]]):
            with patch("research.series.rows", return_value=sheet), patch.object(mc, "execute") as execute:
                with self.assertRaisesRegex(ValueError, "(missing|unexpected) membership case"):
                    mc.report()
                execute.assert_not_called()

    def test_membership_profiles(self):
        from research import membership_controls as mc
        controls = self.receipt["membership"]["controls"]
        self.assertEqual(len(controls), 32)
        for f, op in mc.OPS.items():
            b = self.receipt["briefs"]["op/" + op]
            self.assertEqual(b["independent_answers"], 8)
            for i, branch in enumerate(mc.BRANCHES, 1):
                key = f + str(i)
                label = "membership-" + key
                cases = b["conflicts"] if i == 8 else b["branches"][branch]["controls"]
                self.assertIn(label, [c["id"] for c in cases])
                row = controls[label]
                actual = deepcopy(row["actual"])
                if i == 7:
                    self.assertEqual(row["request"], mc.request(f + "1"))
                    for stage in ("after", "crossed"):
                        actual[stage]["scope_sha256"] = actual["start"]["scope_sha256"]
                elif i == 4:
                    actual["proportions"]["rate"]["value"] = {"numerator": "0", "denominator": "1"}
                elif i <= 2:
                    actual["observed_opportunities"] = 3
                else:
                    actual["detail"] = "unrelated"
                self.assertFalse(mc.matches(key, row["request"], actual), key)
        with patch.object(mc, "ORACLE", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed membership"):
                mc.report()

    def test_membership_typed_counts_and_withheld_envelope(self):
        from research import membership_controls as mc
        controls = self.receipt["membership"]["controls"]
        row = deepcopy(controls["membership-I1"])
        row["actual"]["proportions"]["rate"]["included_counts"][0] = True
        self.assertFalse(mc.matches("I1", row["request"], row["actual"]))
        row = deepcopy(controls["membership-I7"])
        candidate = row["actual"]
        self.assertFalse(mc.matches("I7", row["request"], dict(candidate, value=42)))
        for stage in ("crossed", "after"):
            candidate[stage]["result"] = 42
        self.assertFalse(mc.matches("I7", row["request"], candidate))

    def test_quantity_profiles(self):
        from research import quantity_controls as qc
        controls = self.receipt["quantity"]["controls"]
        self.assertEqual(len(controls), 40)
        for family, op in qc.OPS.items():
            b = self.receipt["briefs"]["op/" + op]
            self.assertEqual(b["independent_answers"], 8)
            self.assertEqual(len(b["conflicts"]), 1)
            for branch, item in b["branches"].items():
                self.assertEqual(len(item["controls"]), 2 if branch == "supported" else 1)
                for c in item["controls"]:
                    answer = controls[c["id"]]["answer"]
                    self.assertEqual((answer["operation"], answer["branch"]), (op, branch))
            key = family + "7"
            probe = deepcopy(controls["quantity-" + key])
            actual = probe["actual"]
            self.assertNotIn("calculation", actual["after"])
            actual["after"]["calculation"] = actual["before"]["calculation"]
            self.assertFalse(qc.matches(key, probe["request"], actual))
            del actual["after"]["calculation"]
            actual["after"]["scope_sha256"] = actual["before"]["scope_sha256"]
            self.assertFalse(qc.matches(key, probe["request"], actual))
            actual = dict(controls["quantity-" + key]["actual"], receipts=[])
            self.assertFalse(qc.matches(key, probe["request"], actual))
        probe = deepcopy(controls["quantity-P1"])
        probe["actual"]["conversions"][0]["declared_role"] = "level"
        self.assertFalse(qc.matches("P1", probe["request"], probe["actual"]))
        with patch.object(qc, "ORACLE", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed quantity"):
                qc.report()
        for key in ("D3", "L3", "R6", "C8"):
            probe = deepcopy(controls["quantity-" + key])
            probe["actual"]["detail"] = "unrelated"
            self.assertFalse(qc.matches(key, probe["request"], probe["actual"]))

    def test_linear_profiles(self):
        r = self.receipt
        self.assertEqual(r["linear"]["tested"], 36)
        for op in ("component", "zip", "dot", "matmul", "covariance", "propagate"):
            brief = r["briefs"]["op/" + op]
            self.assertEqual(brief["independent_answers"], 7)
            for key, branch in brief["branches"].items():
                self.assertEqual(len(branch["controls"]),
                                 2 if key == "supported" else 1)
                for c in branch["controls"]:
                    if key == "unauthorized":
                        self.assertEqual(c["id"], "mixed-grant/" + op)
                        self.assertEqual(c["boundary"], "historical-scope")
                        continue
                    row = r["linear"]["controls"][c["id"]]
                    self.assertEqual(row["answer"]["operation"], op)
                    self.assertEqual(row["branch"], key)
                    self.assertTrue(row["matched"])
        with patch("research.operation_briefs.linear.COV_ORACLE", "0"*64):
            with self.assertRaisesRegex(ValueError, "changed answer sheet"):
                from research.linear_controls import report as linear_report
                linear_report()

    def test_specialist_is_description_only(self):
        r = self.receipt
        self.assertEqual(r["specialist"]["tested"], 36)
        for op in ("fit", "optimize", "simulate", "transcendental", "prove", "specialized-test"):
            name = "op/" + op
            brief = r["briefs"][name]
            self.assertEqual(brief["independent_answers"], 7)
            self.assertEqual(len(brief["conflicts"]), 1)
            self.assertNotIn(name + "/unauthorized", r["ungraded"])
            grant, = brief["branches"]["unauthorized"]["controls"]
            self.assertEqual(grant["id"], "mixed-grant/" + op)
            self.assertEqual(grant["boundary"], "historical-inspection")
            for branch, entry in brief["branches"].items():
                if branch != "unauthorized":
                    control, = entry["controls"]
                    actual = r["specialist"]["controls"][control["id"]]["actual"]
                    if branch == "malformed":
                        self.assertEqual(actual["interpretation"], "DataError")
                    else:
                        self.assertEqual(actual["admission"], "inspection-only")
                        self.assertEqual(actual["computation"], "unsupported-computation")
                        self.assertNotIn("value", actual)

    def test_oracle_identity(self):
        changed = deepcopy(self.receipt["scalar"])
        changed["sources"]["research/scalar-oracle.psv"] = "0"*64
        with self.assertRaisesRegex(ValueError, "answer sheet changed"):
            list(checked_scalar(changed))
        repeated = deepcopy(self.receipt["scalar"])
        repeated["controls"].append(repeated["controls"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            list(checked_scalar(repeated))

    def test_partial_and_failed_runs(self):
        scalar = deepcopy(self.receipt["scalar"])
        common = self.receipt["common"]
        with (patch("research.operation_briefs.scalar.report", return_value=scalar),
              patch("research.operation_briefs.bounds.report", return_value=self.receipt["bounds"]),
              patch("research.operation_briefs.common.report", return_value=common),
              patch("research.operation_briefs.inventory", return_value=self.receipt["inventory"])):
            self.assertEqual(wire(report()), wire(self.receipt))
            scalar["controls"][0]["matched"] = False
            scalar["failed"] = 1
            r = report()
            self.assertEqual(r["failed"], ["add-mixed"])
            self.assertEqual(r["briefs"]["op/add"]["branches"]["supported"]["sample"], "failed")
            scalar["controls"].pop(1)
            with self.assertRaisesRegex(ValueError, "unreconciled"):
                report()
