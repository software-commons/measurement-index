from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from commons_engine import Engine, digest, encode, parse
from measurement.product import Input, inspect
from research import foundation, identities, projection_review

ARCHIVE = "45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c"
DOCUMENT = "ff886310b7ca1dba48d89ba1dc0756085555a2774f260adbb150ded19d70db3a"


def check_package(test, manifest, register, reports, ledger):
    """Reuse the complete candidate replay assembled in the joint test."""
    inventory = identities.inventory()
    entries = identities.verify(manifest, inventory)
    test.assertEqual(identities.allocate(manifest, identities.BASE), {})
    test.assertEqual((len(inventory), len(entries)), (232, 116))
    for change in ("duplicate", "lineage", "claim", "missing", "wrong-lead"):
        altered = deepcopy(inventory)
        record = altered[entries["ref/duration"]["id"]]
        if change == "duplicate":
            record["origin"] = entries["ref/proportion"]["origin"]
        elif change == "lineage":
            record["predecessors"] = [record["id"]]
        elif change == "claim":
            record["claims"] = []
        elif change == "missing":
            del altered[record["lead"]]
        else:
            record["lead"] = entries["ref/proportion"]["lead"]
        with test.subTest(change=change), test.assertRaises(ValueError):
            identities.verify(manifest, altered)

    with test.assertRaisesRegex(ValueError, "unexpected foundation basis"):
        foundation.package(dict(manifest, selection="published"))
    raw, receipt = foundation.package(manifest)
    test.assertEqual((digest(raw), receipt["knowledge"]), (ARCHIVE, DOCUMENT))
    test.assertFalse(receipt["published"])
    with TemporaryDirectory() as directory:
        path = Path(directory) / "review.zip"
        path.write_bytes(raw)
        report = projection_review.review(path, register)
        test.assertEqual(digest(encode(report)),
                         "916c7e456029cc98f61ea52efc609987500c8ad1c8a8052a945f93bb416379d7")
        test.assertEqual(len(report["bindings"]), 70)
        test.assertEqual(sum(v["supplemental_conflict"] is not None
                             for v in report["bindings"].values()), 14)
        test.assertEqual([len(r["population"]) for r in report["runs"] if r["population"]], [116]*4)
        test.assertIsNone(report["approval"])
        test.assertEqual(len(report["counterfactuals"]), 7)
        for trials in report["counterfactuals"].values():
            test.assertEqual(set(trials), {"conflicting", "withdrawn"})
            for state, expected in (("conflicting", "conflicting"), ("withdrawn", "unresolved")):
                response = trials[state]["response"]
                test.assertIsNone(response["value"])
                test.assertEqual(response["status"], expected)
                key = trials[state]["authority"]
                test.assertEqual(response["trace"][0]["evidence"][key]["status"], state)
        engine, files = Engine.open_product(path, sha256=DOCUMENT)
        from zipfile import ZipFile
        with ZipFile(path) as archive:
            doc = parse(archive.read("knowledge.json"))
        check_answers(test, engine, doc)
        from research import branch_decisions as decisions
        assessments = dict(
            common=check_common_review(test, reports["common"], report, doc),
            sample=check_sample_review(test, reports["sample"], register, report),
            scalar=check_scalar_review(test, reports["scalar"], register, report),
            coordinate=check_coordinate_review(test, reports["coordinate"], register, report),
            series=check_series_review(test, reports["series"], register, report),
        )
        combined = decisions.join(register, report, assessments)
        test.assertEqual(digest(encode(combined)),
                         "f0ecfafd2418688ea11c913e16c542121feb5e641f5e5f5b5e2b105c2518ab25")
        test.assertEqual(combined["decisions"], {"accept": 550, "narrow": 23})
        test.assertEqual(len(combined["controls"]), 573)
        test.assertEqual(len(combined["omitted_roles"]), 25)
        test.assertEqual(sum(map(len, combined["omitted_roles"].values())), 32)
        test.assertEqual({key for key in combined["omitted_roles"]
                          if combined["controls"][key]["decision"] == "accept"},
                         {"op/filter/supported", "op/rule/counterexample"})
        test.assertEqual(len(combined["diagnostics"]), 30)
        test.assertIsNone(combined["approval"])
        from research import reference_assessment
        references = reference_assessment.join(manifest, combined)
        check_resolution(test, manifest, combined, references, assessments, ledger)
        test.assertEqual(digest(encode(references)),
                         "edbd620e691bf7f6e1a832adde110fc2e024e411719f557e29ba9d9c24158e46")
        test.assertEqual(references["decisions"], {"accept": 17, "narrow": 20})
        test.assertIsNone(references["approval"])
        test.assertIsNone(references["selection"])
        duration = references["references"]["ref/duration"]
        test.assertEqual(duration["cases"]["d6"]["observed"], "invalid")
        test.assertFalse(duration["cases"]["d6"]["match"])
        test.assertEqual(duration["cases"]["d6"]["predicted"], "insufficient")
        with test.assertRaisesRegex(ValueError, "different assessment basis"):
            reference_assessment.join(manifest, dict(combined, omitted_roles={}))
        with test.assertRaisesRegex(ValueError, "different assessment basis"):
            reference_assessment.join(dict(manifest, selection=True), combined)
        with test.assertRaisesRegex(ValueError, "different assessment"):
            decisions.join(register, report, dict(assessments, series=dict(assessments["series"], approval=True)))
        case = next(row for row in report["runs"] if row["case"]["operation"] == "find")
        oracle = case["independent_trace"]
        for field, value in (("explanation", "misleading"), ("unknown", ["false gap"]), ("evidence", [])):
            with test.assertRaises(ValueError):
                projection_review.replay(engine, doc, case["case"], dict(oracle, **{field: value}))
        with test.assertRaisesRegex(ValueError, "population"):
            projection_review.search_audit(doc["records"], case["case"]["inputs"]["query"], [])
        altered = deepcopy(doc)
        op = next(row for row in altered["records"] if "op/rule" in row["aliases"])
        op["evidence"].remove("predicate-conjunction-input")
        with test.assertRaisesRegex(ValueError, "incomplete operation evidence"):
            projection_review.bind(altered, files, register, projection_review.conflict_replay.report())
        profile = parse(files[foundation.FILE])
        test.assertEqual(len(files), 117)
        test.assertEqual(engine.describe()["records"], len(entries))
        test.assertEqual(engine.describe()["source"], foundation.SOURCE)
        test.assertEqual(engine.describe()["edition"], foundation.EDITION)
        by_id = {row["id"]: name for name, row in entries.items()}
        test.assertEqual(profile["records"].keys(), by_id.keys())
        tasks = identities.build()
        reference_pins = {}
        for claim in manifest["claims"].values():
            for use in claim["uses"]:
                if "reference" in use:
                    reference_pins.setdefault(use["reference"], []).append(use["definition"])
        test.assertEqual(sum(map(len, reference_pins.values())), 37)
        for slot, item in entries.items():
            key = item["id"]
            report = engine.run("lookup", id=key)
            test.assertEqual(report["status"], "unqualified")
            value = report["value"]
            test.assertEqual(value["id"], key)
            test.assertEqual(value["label"], item["label"])
            entry = profile["records"][key]
            data = files["measurement/records/" + key + ".json"]
            body = parse(data)
            test.assertEqual(value["facts"]["body_sha256"]["value"], digest(data))
            test.assertEqual(entry["revision"], 2)
            test.assertEqual(entry["rule"]["revision"], 2)
            test.assertEqual(entry["schema"]["revision"], 2)
            test.assertEqual(body["allocation"], item["lead"])
            test.assertEqual(body["selector"], slot)
            test.assertEqual(body["state"], "pre-seal")
            test.assertEqual(set(body), set(entry["evidence"]))
            expected = [] if slot == identities.SPEC else [identities.SPEC, *tasks[slot]["premises"]]
            test.assertEqual([by_id[link["id"]] for link in value["links"]], expected)
            if item["kind"] == "reference":
                original = (identities.BASE / item["origin"]["path"]).read_bytes()
                test.assertEqual(body["definition"].encode(), original)
                test.assertEqual(body["sha256"], digest(original))
                test.assertEqual(set(reference_pins[slot]), {digest(encode(parse(original)))})
            elif item["kind"] == "operation":
                branches = body["branches"]
                test.assertEqual(set(branches), set(foundation.BRANCHES) | {"conflict"})
                if tasks[slot]["owner"] == "description":
                    test.assertIn("conditional-description", branches["supported"])
                    test.assertIn("unsupported-computation", branches["unsupported"])
            elif slot == "21":
                test.assertIsNone(body["finding"])
                test.assertIsNone(body["basis"])
            elif slot == identities.SPEC:
                test.assertEqual(body["bindings"], manifest["claims"])
                test.assertEqual(len(body["schemas"]), 47)
                test.assertEqual(len(body["guides"]), 50)
                test.assertEqual(len(body["methods"]), 8)
                test.assertEqual(len(body["verification"]), 444)
                test.assertEqual(len(body["evidence"]), 742)
                for name, text in body["evidence"].items():
                    test.assertEqual(digest(text.encode()), manifest["records"][name])
                test.assertTrue(set(body["evidence"]).isdisjoint(manifest["excluded"]))

        source = Input(path, DOCUMENT, identities.OWNER, tuple(foundation.SPACES))
        key = entries["ref/duration"]["id"]
        cold = inspect([source], key, "inspect")
        test.assertEqual(cold["capability"], "unsupported-interpretation")
        docs = foundation.documents()
        provided = [digest(encode(foundation.feature(p, docs))) for p in
                    (foundation.FEATURE, foundation.RULE, foundation.SCHEMA)]
        known = inspect([source], key, "inspect", semantics=provided)
        test.assertEqual(known["capability"], "features-present")
        test.assertEqual(known["admission"], "inspection-only")
        test.assertEqual(len(known["dependencies"]), 18)
        test.assertEqual(inspect([source], key, "subtract", semantics=provided)["capability"],
                         "unsupported-interpretation")


def check_series_review(test, packet, register, report):
    from research import series_assessment as basis
    result = basis.assess(packet, register, report)
    test.assertEqual(result["counts"], {"accept": 217, "narrow": 7})
    records = result["decisions"]
    test.assertEqual(records["membership-I2"]["resolved"], [])
    test.assertEqual(records["membership-U2"]["resolved"], ["a", "b", "c"])
    test.assertIsNone(records["order-G8"]["bounded"]["c"]["t"])
    changed = deepcopy(packet["receipts"]["order-G1"]["request"])
    changed["alternatives"]["b"]["values"]["t"]["value"]["numerator"] = "0"
    with test.assertRaisesRegex(ValueError, "outside reduction support"):
        basis.reduce_guard(changed)
    changed = deepcopy(packet["receipts"]["membership-U2"]["actual"])
    changed["sets"]["B"]["included"].remove("b")
    request = packet["receipts"]["membership-U2"]["request"]
    with test.assertRaisesRegex(ValueError, "different operand partition"):
        basis.check_share(request, changed, True)
    with test.assertRaisesRegex(ValueError, "wrong population"):
        basis.check_share(dict(request, opportunities={}), changed, True)
    return result


def check_coordinate_review(test, packet, register, report):
    from research import coordinate_assessment as basis
    result = basis.assess(packet, register, report)
    test.assertEqual(digest(encode(result)),
                     "efd0663b76bdc96c425ec0e05cc33d3146bc298e29c31cd102f4f4736889c226")
    test.assertEqual(result["counts"], {"accept": 77, "narrow": 7})
    test.assertEqual(result["outcomes"]["conditional-description"], 6)
    test.assertEqual(result["outcomes"]["inapplicable"], 1)
    test.assertEqual(result["outcomes"]["failed-premise"], 5)
    test.assertEqual(result["outcomes"]["conditional"], 12)
    test.assertEqual(result["decisions"]["op/fit/conflict"]["roles"]["limits"], [])
    descriptor = packet["receipts"]["op/fit/baseline"]["actual"]
    for change in ({"computation": "supported"}, {"admission": "current"}, {"value": 0}):
        with test.assertRaises(ValueError):
            basis.check_specialist("fit", "supported", dict(descriptor, **change))
    with test.assertRaises(ValueError):
        basis.check_specialist("fit", "counterexample", dict(descriptor, interpretation="inapplicable"))
    return result


def check_scalar_review(test, packet, register, report):
    from research import scalar_assessment as basis
    result = basis.assess(packet, register, report)
    test.assertEqual(digest(encode(result)),
                     "d507a03574eebfd7ef50b2f93bd269e9aa34135dc72b693cce7130eee2a82f42")
    test.assertEqual(result["counts"], {"accept": 136})
    test.assertEqual(len(result["operations"]), 15)
    test.assertIsNone(result["approval"])
    prior = {key: v["diagnostic"] for key, v in result["decisions"].items() if v["diagnostic"]}
    test.assertEqual(len(prior), 30)
    test.assertEqual(prior["type/add"]["previous"]["agreement"], "class-only")
    revised = deepcopy(prior)
    revised["arity/add"]["previous"]["agreement"] = "exact"
    with test.assertRaisesRegex(ValueError, "diagnostic change"):
        basis.reconcile(register, dict(historical=revised))
    del revised["arity/add"]
    with test.assertRaisesRegex(ValueError, "incomplete diagnostic"):
        basis.reconcile(register, dict(historical=revised))
    return result


def check_sample_review(test, sample, register, report):
    from research import sample_assessment as basis
    result = basis.assess("sample", sample, register, report)
    test.assertEqual(digest(encode(result)),
                     "1cd05029357a4b9146b9112df3c2287eda7bcd1e10f04e3f20e92fef55e885c0")
    test.assertEqual(result["counts"], {"accept": 72, "narrow": 8})
    test.assertEqual(len(result["operations"]), 8)
    test.assertIsNone(result["selection"])
    test.assertIsNone(result["approval"])
    for key in ("m03", "w03"):
        test.assertEqual(result["decisions"][key]["roles"]["host"], [])
        test.assertEqual(result["decisions"][key]["restrictions"]["guard-exclusion"], "preserve-gap-only")
    for key in ("l05", "h05"):
        test.assertEqual(result["decisions"][key]["roles"]["mathematical_context"], ["aggregate-extrema"])
    with test.assertRaisesRegex(ValueError, "unresolved scientific"):
        basis.restrict({}, "narrow", {})
    with test.assertRaisesRegex(ValueError, "ambiguous role"):
        basis.restrict({"a": ["x"], "b": ["x"]}, "narrow", {"x": "out-of-scope"})
    return result


def check_common_review(test, common, report, doc):
    from research import common_assessment as basis, common_challenges
    challenges = common_challenges.review(doc)
    decisions = basis.assess(common, report, challenges, doc)
    test.assertEqual(digest(encode(decisions)),
                     "efe8705efd5137493902467d1da69079994b84cfa55f6869c37d5355245b757d")
    test.assertIsNone(decisions["approval"])
    entries = decisions["decisions"]
    test.assertEqual(len(entries), 49)
    test.assertEqual(entries["op/rule/supported"]["control"]["decision"], "narrow")
    test.assertEqual(entries["op/rule/supported"]["roles"]["controlling"],
                     ["authority-rule", "predicate-integer-order"])
    test.assertEqual(entries["op/traverse/counterexample"]["coupled_rejection"]["operation"],
                     "op/dependencies")
    changed = deepcopy(doc)
    changed["rules"]["operations"]["check"]["expression"] = {"const": True}
    with test.assertRaisesRegex(ValueError, "different predicate"):
        basis.thresholds(common, changed)
    with test.assertRaisesRegex(ValueError, "changed review basis"):
        basis.assess(common, report, dict(challenges, approval=True), doc)
    return decisions


def check_answers(test, engine, doc):
    raw = (identities.ROOT / "second-cases.json").read_bytes()
    test.assertEqual(digest(raw), "f36035c920fb19c405182ca8f3ce31ff9cf30d786a4acd956f4ea0da0730f9c4")
    cases = parse(raw)
    test.assertEqual(len(cases), 28)
    test.assertEqual({(c["operation"], c["case"]) for c in cases},
                     {(op, name) for op in doc["rules"]["operations"]
                      for name in ("positive", "negative", "boundary", "conflict")})
    for case in cases:
        op = case["operation"]
        actual = engine.run(op, **case["inputs"])
        test.assertEqual(encode({k: actual[k] for k in ("status", "value")}), encode(case["expect"]))
    test.assertEqual(digest(encode(doc)), DOCUMENT)


def check_resolution(test, manifest, combined, references, assessments, ledger):
    from research import use_resolution
    resolution = use_resolution.resolve(manifest, combined, references, assessments)
    check_bodies(test, manifest, resolution, combined, references, ledger)
    test.assertEqual(digest(encode(resolution)),
                     "78244d15a2bdb1569f90d833f254c148fa0bff68e47a72063191cb98673a6e09")
    test.assertEqual(sum(map(len, resolution["slots"].values())), 1107)
    test.assertEqual(len(resolution["claims"]), 218)
    test.assertEqual({Path(p).stem for p in resolution["dropped"]},
                     {k + "--1" for k in ("aggregate-allocation", "predicate-conjunction",
                                         "predicate-conjunction-input", "sensitivity-units")})
    expected = {(path, i): u for path, c in manifest["claims"].items()
                for i, u in enumerate(c["uses"])}
    for path, claim in resolution["claims"].items():
        for binding in claim["uses"]:
            source = expected.pop((path, binding["original_index"]))
            if binding.get("decision") == "narrow":
                test.assertEqual(binding["use"], references["references"][binding["reference"]]
                                 ["uses"][path]["reason"])
                source = dict(source, use=binding["use"])
            test.assertEqual({k: binding[k] for k in source}, source)
    test.assertEqual(len(expected), 35)
    for row in resolution["withheld"]:
        source = expected.pop((row["path"], row["original_index"]))
        test.assertEqual({k: row[k] for k in source}, source)
        test.assertTrue(row["limit"])
    test.assertFalse(expected)
    test.assertEqual(set(resolution["revisions"]), {"08", "I"})
    for row in resolution["revisions"].values():
        test.assertTrue(row["review_required"])
        test.assertNotIn("sensitivity-units", row["text"])
    test.assertIsNone(resolution["selection"])
    test.assertIsNone(resolution["approval"])
    with test.assertRaisesRegex(ValueError, "different resolution basis"):
        use_resolution.resolve(manifest, combined, dict(references, approval=True), assessments)
    with test.assertRaisesRegex(ValueError, "different family decision"):
        use_resolution.resolve(manifest, combined, references, dict(assessments, common={}))


def check_bodies(test, manifest, resolution, combined, references, ledger):
    from commons_engine import DataError
    from measurement import reviewed
    from research import reviewed_bodies, scoped_package, scoped_review
    raw, receipt = scoped_package.package(manifest, resolution, combined, references)
    from tests.test_obligation_review import check_obligations
    check_obligations(test, ledger, (manifest, resolution, combined, references), raw)
    test.assertEqual(receipt["archive"], scoped_review.ARCHIVE)
    test.assertEqual(receipt["knowledge"], scoped_review.DOCUMENT)
    test.assertFalse(receipt["published"])
    with TemporaryDirectory() as directory:
        path = Path(directory) / "successor.zip"
        path.write_bytes(raw)
        report = scoped_review.review(path)
        test.assertEqual(digest(encode(report)),
                         "13e80ce6801ca1a7a8d84a7eb08fd7657db860d8475d32cea4e264595153fee8")
        test.assertEqual(len(report["runs"]), 28)
        test.assertEqual(sum(len(cases) for cases in report["trials"].values()), 14)
        test.assertEqual(report["summary"]["pending"], ["21"])
        test.assertIsNone(report["approval"])
        test.assertIsNone(report["selection"])
        from measurement import dependency_operations as route
        from research import dependency_example as example
        args = example.request(path, Path(directory))
        from research import plan_replay
        paired = plan_replay.compare(args)
        test.assertEqual(digest(encode(paired)),
                         "e78ef2ba23fa871eeeecd1c07a0f78f6634d6a367acf2b6d0b81768a8ebd252c")
        test.assertTrue(paired["agreement"])
        test.assertEqual(paired["admission"], "withheld")
        test.assertIsNone(paired["approval"])
        test.assertEqual(args["expected"], "18db2a5f86ca000cc62657f8ad1be0fd0dd0bdbbdedd2cee4ed7298424296109")
        legacy = inspect(args["inputs"], args["key"], args["operation"],
                         semantics=args["semantics"], computations=args["computations"])
        test.assertEqual(legacy["capability"], "unsupported-interpretation")
        attempt = route.admit(**args)
        test.assertEqual(attempt["outcome"], "unauthorized")
        test.assertEqual(attempt["scope_sha256"],
                         "6bc0ed314189eb8749726bf89876908cd8adfbc3e6f9b3e1bc7020c14870a54c")
        view = attempt["inspection"]
        test.assertEqual(view["capability"], "features-present")
        test.assertEqual(len(view["dependencies"]), 19)
        root = view["dependencies"][-1]
        test.assertEqual(root["owner"], example.OWNER)
        test.assertEqual(set(root["calls"]), {example.ACTION})
        for node in view["dependencies"][:-1]:
            test.assertEqual(set(node["calls"]), {"inspect"})
            test.assertNotIn(example.ACTION, node["record"]["entry"]["operations"])
        duration = next(r for r in view["dependencies"] if r["id"] == example.DURATION)
        test.assertEqual(root["record"]["body"]["quantity"], duration["record"]["body"]["sha256"])
        test.assertEqual(digest(path.read_bytes()), scoped_review.ARCHIVE)
        path.write_bytes(raw + b" ")
        with test.assertRaisesRegex(ValueError, "different reviewed archive"):
            scoped_review.inspect_archive(path)
    _, bodies, sources, _ = reviewed_bodies.prepare(manifest, resolution, combined, references)
    expected = "b7b6811521bd59124e03d8eab641ea5d514bfe56d75140b3a3808c6724820399"
    test.assertEqual(digest(sources[reviewed_bodies.SCHEMA].encode()),
                     "c46ccdb0dd0bae4a6a5f4cc040ffd8ae872ba95ff5261a08af87a9ee9d3967f2")
    decision = reviewed.check(bodies, owner=identities.OWNER, expected_digest=expected)
    test.assertEqual(decision["pending"], ["21"])
    test.assertEqual(decision["admission"], "inspection-only")
    test.assertEqual((len(decision["references"]), len(decision["claims"]), decision["uses"]),
                     (7, 218, 2359))
    with test.assertRaisesRegex(DataError, "changed body set"):
        reviewed.check(bodies, owner=identities.OWNER, expected_digest="0"*64)
    for name in ("stale design", "role transfer", "lost limit", "pending finding", "amendment"):
        changed = deepcopy(bodies)
        if name == "stale design":
            changed["ref/duration"]["design"] = references["references"]["ref/duration"]["design"]
        elif name == "role transfer":
            roles = changed["op/rule"]["controls"]["op/rule/supported"]["roles"]
            roles["host"].append(roles["controlling"].pop())
        elif name == "lost limit":
            claim = changed["specification"]["bindings"]["sces/records/claim/resource-resolution--1.json"]
            use = next(u for u in claim["uses"] if u.get("reference") == "ref/duration")
            use["reason"] = "All clocks are verified."
        elif name == "pending finding":
            changed["21"]["finding"] = "Complete"
        else:
            changed["I"]["finding"] += " Automatic independence."
        with test.subTest(change=name), test.assertRaises(DataError):
            reviewed.check(changed, owner=identities.OWNER, expected_digest=digest(encode(changed)))


class AllocationTests(unittest.TestCase):
    def test_wrong_shard(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / "registry/entities/ff"
            folder.mkdir(parents=True)
            (folder / ("a"*32 + ".json")).write_bytes(identities.pretty(dict(id="a"*32)))
            with self.assertRaisesRegex(ValueError, "misplaced identity"):
                identities.inventory(root)
