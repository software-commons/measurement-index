from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from commons_engine import DataError, encode
from measurement.release_diff import compare
from research.product_example import PROGRAM, SYSTEM, edge, entry, example, external, project, write


class ReleaseDiff(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.a = self.product("0.1.0")

    def product(self, version, *, extra=False, changed=False, owner="unit-publisher",
                evidence="1", label="example", revise=True):
        profile, bodies = example(owner=owner)
        if changed:
            bodies[SYSTEM]["units"]["one"]["basis"] = "replacement"
            if revise:
                profile["records"][SYSTEM]["revision"] += 1
        if extra:
            bodies[PROGRAM] = {"description": "independent addition"}
            profile["records"][PROGRAM] = entry("formula", bodies[PROGRAM])
        doc, files = project("units", profile, bodies)
        doc["edition"] = version
        doc["records"][0]["label"] = label
        doc["evidence"]["fixture"]["locator"] = "location-" + evidence
        return write(self.root, owner, doc, files)

    def test_identity_and_direction(self):
        result = compare([self.a], [self.a])
        self.assertEqual(result["records"], [])
        self.assertEqual(result["packages"], [])
        self.assertEqual(result["admission"], "inspection-only")
        self.assertEqual(result["compatibility"], "not-assessed")
        b = self.product("0.2.0", extra=True)
        forward = compare([self.a], [b])
        self.assertEqual(len(forward["records"]), 1)
        self.assertEqual(forward["records"][0]["key"][-1], PROGRAM)
        self.assertEqual(forward["records"][0]["reason"], "added")
        self.assertEqual(compare([b], [self.a])["records"][0]["reason"], "removed")
        self.assertEqual(encode(forward), encode(compare([self.a], [b])))

    def test_immutable_editions_and_revisions(self):
        with self.assertRaisesRegex(DataError, "edition rewritten"):
            compare([self.a], [self.product("0.1.0", extra=True)])
        with self.assertRaisesRegex(DataError, "revision rewritten"):
            compare([self.a], [self.product("0.2.0", changed=True, revise=False)])
        b = self.product("0.2.0", changed=True)
        self.assertEqual(compare([self.a], [b])["records"][0]["after"][0]["revision"], 2)
        with self.assertRaisesRegex(DataError, "publication roots"):
            compare([self.a], [self.product("0.2.0", owner="other")])

    def test_metadata_and_authority(self):
        for key, options in (("projection", {"label": "renamed"}),
                             ("evidence", {"evidence": "different"})):
            b = self.product("0.2.0", **options)
            changes = compare([self.a], [b])["records"]
            self.assertEqual(len(changes), 1)
            old, new = changes[0]["before"][0], changes[0]["after"][0]
            self.assertEqual([k for k in old if old[k] != new[k]], [key])
        result = compare([self.a], [self.product("0.2.0")])
        self.assertEqual(result["records"], [])
        self.assertEqual(result["packages"][0]["reason"], "changed")

    def test_transitive_derivation(self):
        def build(version, label):
            profile, bodies = example()
            last = SYSTEM
            for key in (PROGRAM, "c"*32):
                bodies[key] = {"basis": last}
                profile["records"][key] = entry("units", bodies[key], [edge(last, "units")])
                last = key
            doc, files = project("units", profile, bodies)
            doc["edition"] = version
            doc["records"][0]["label"] = label
            return write(self.root, profile["owner"], doc, files)
        a, b = build("0.1.0", "first"), build("0.2.0", "second")
        self.assertEqual([r["reason"] for r in compare([a], [b])["records"]],
                         ["changed", "dependent", "dependent"])

    def test_swapped_labels_across_coexisting_editions(self):
        def pair(first, second, labels):
            base = self.product(first, label=labels[0])
            profile, bodies = example()
            profile["foundation"] = dict(external(base, "units"), edition=first)
            doc, files = project("units", profile, bodies)
            doc["edition"] = second
            doc["records"][0]["label"] = labels[1]
            return [base, write(self.root, base.owner, doc, files)]
        changes = compare(pair("0.1.0", "0.2.0", ("A", "B")),
                          pair("0.3.0", "0.4.0", ("B", "A")))["records"]
        self.assertEqual([c["reason"] for c in changes], ["changed"])
        self.assertEqual({r["edition"] for r in changes[0]["after"]}, {"0.3.0", "0.4.0"})

    def test_import_exactness(self):
        def child(src, version, revision):
            parent = dict(external(src, "units"), edition=version)
            profile, bodies = example(parent, "customer")
            profile["records"][PROGRAM]["revision"] = revision
            doc, files = project("child", profile, bodies)
            doc["edition"] = version
            return write(self.root, "customer", doc, files)
        b = self.product("0.2.0")
        first = [self.a, child(self.a, "0.1.0", 1)]
        with self.assertRaises(DataError):
            compare(first, [b, first[-1]])
        with self.assertRaisesRegex(DataError, "revision rewritten"):
            compare(first, [b, child(b, "0.2.0", 1)])
        result = compare(first, [b, child(b, "0.2.0", 2)])
        self.assertEqual(len(result["packages"]), 2)
        self.assertEqual([r["key"][-1] for r in result["records"]], [PROGRAM])
