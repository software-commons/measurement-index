from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.method import derive
from measurement.product import FILE, inspect
from research.limits_example import pin, q
from research.product_example import (SYSTEM, PROGRAM, SEMANTICS, COMPUTATIONS,
                                      example, external, project, write, edge, entry)


def check(sources, key=PROGRAM, operation="derive", semantics=SEMANTICS,
          computations=COMPUTATIONS):
    return inspect(sources, key, operation, semantics=semantics, computations=computations)


class Product(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = self.build("base", *example())
        self.parent = external(self.base, "base")
        self.profile, self.bodies = example(self.parent, "other")

    def build(self, dataset, profile, bodies):
        return write(self.root, profile["owner"], *project(dataset, profile, bodies))

    def sources(self):
        return [self.base, self.build("downstream", self.profile, self.bodies)]

    def test_offline_derivation(self):
        original = self.base.path.read_bytes()
        for owner in ("other", "new-owner"):
            self.profile["owner"] = owner
            report = check(self.sources())
            self.assertEqual(report["capability"], "features-present")
            self.assertEqual(report["admission"], "inspection-only")
            left, right = report["dependencies"]
            self.assertEqual([left["owner"], right["owner"]], ["unit-publisher", owner])
            for row in (left, right):
                lookup = row["record"]["lookup"]
                self.assertEqual(lookup["status"], "unqualified")
                self.assertEqual(lookup["trace"][0]["evidence"]["fixture"]["revision"], "1")
            system, method = (encode(x["record"]["body"]) for x in (left, right))
            data = {axis + "-" + label: dict(type=axis, unit=axis, value=q(value))
                    for axis, n in (("x", 8), ("y", 2))
                    for label, value in (("value", n), ("low", 0), ("high", 10))}
            result = derive(method, digest(method), system, encode(data))
            self.assertEqual(result["value"], dict(numerator="1", denominator="2"))
            self.assertEqual(result["evidence_status"], "unverified")
            self.assertEqual(encode(report), encode(check(self.sources())))
        self.assertEqual(original, self.base.path.read_bytes())

    def test_capabilities(self):
        sources = self.sources()
        for key, args in (("unsupported-interpretation", dict(operation="new")),
                          ("unsupported-interpretation", dict(semantics=[])),
                          ("unsupported-computation", dict(computations=[]))):
            self.assertEqual(check(sources, **args)["capability"], key)
        for args in (dict(semantics="".join(sorted(SEMANTICS))),
                     dict(computations="x" + next(iter(COMPUTATIONS))),
                     dict(semantics=[True]), dict(computations=["X"*64])):
            with self.assertRaises(DataError):
                check(sources, **args)
        op = self.profile["records"][PROGRAM]["operations"]["derive"]
        op["required"].append(pin("new-meaning"))
        self.assertEqual(check(self.sources())["capability"], "unsupported-interpretation")
        op["optional"].append(pin("new-meaning"))
        with self.assertRaises(DataError):
            check(self.sources())

    def test_ownership_and_pins(self):
        a, b = self.sources()
        for sources in ([b], [b, a], [a, a, b], [a, replace(b, owner="forged")],
                        [a, replace(b, namespaces=("methods", 1))],
                        [a, replace(b, namespaces=("other",))],
                        [a, replace(b, sha256="1"*64)], [a, replace(b, path=self.root)]):
            with self.assertRaises(DataError):
                check(sources)
        for key in ("example", SYSTEM):
            with self.assertRaises(DataError):
                check([a, b], key)
        self.profile["foundation"] = dict(self.parent, digest="0"*64)
        with self.assertRaises(DataError):
            check(self.sources())

    def test_typed_import(self):
        links = self.profile["records"][PROGRAM]["links"]
        original = links[0]
        for change in (dict(kind="other"), dict(namespace="unknown"), dict(revision=2),
                       dict(revision=True), dict(external=dict(self.parent, owner="forged")),
                       dict(external=dict(self.parent, edition="1.0.0")),
                       dict(external=dict(self.parent, digest="2"*64))):
            links[0] = dict(original, **change)
            with self.assertRaises(DataError):
                check(self.sources())

    def test_evidence_and_projection(self):
        doc, files = project("d", self.profile, self.bodies)
        for path, raw in ((FILE, files[FILE] + b" "), ("extra.json", b"{}"),
                          ("measurement/records/" + PROGRAM + ".json", encode({"a": 2**53}))):
            altered = dict(files)
            altered[path] = raw
            with self.assertRaises(DataError):
                check([self.base, write(self.root, "other", doc, altered)])
        for field in ("kind", "body_sha256", "namespace"):
            altered = deepcopy(doc)
            altered["records"][0]["facts"][field]["value"] = "wrong"
            with self.assertRaisesRegex(DataError, "projection differs"):
                check([self.base, write(self.root, "other", altered, files)])
        self.profile["records"][PROGRAM]["evidence"]["program"]["fixture"] = "2"
        with self.assertRaisesRegex(DataError, "unbound"):
            check(self.sources())

    def test_association_is_not_derivation(self):
        record = self.profile["records"][PROGRAM]
        record["links"].append(edge(PROGRAM, "formula"))
        with self.assertRaisesRegex(DataError, "cyclic"):
            check(self.sources())
        record["links"][-1]["dependency"] = False
        self.assertEqual(len(check(self.sources())["dependencies"]), 2)

    def test_transitive_import(self):
        a, b = self.sources()
        p, bodies = example(self.parent, "third-owner")
        row = p["records"][PROGRAM]
        row["links"] = [edge(PROGRAM, "formula", external(b, "downstream"))]
        c = self.build("third", p, bodies)
        report = check([a, b, c])
        self.assertEqual([r["owner"] for r in report["dependencies"]],
                         ["unit-publisher", "other", "third-owner"])
        for sources in ([a, c], [a, c, b]):
            with self.assertRaises(DataError):
                check(sources)
        p["owner"] = "other"
        with self.assertRaisesRegex(DataError, "logical revision"):
            check([a, b, self.build("third", p, bodies)])

    def test_dependency_depth(self):
        for size in (31, 32, 33):
            profile, bodies = example()
            last = SYSTEM
            for i in range(1, size):
                key = f"{i:032x}"
                bodies[key] = {"basis": last}
                profile["records"][key] = entry("units", bodies[key], [edge(last, "units")])
                last = key
            source = self.build("chain", profile, bodies)
            if size > 32:
                with self.assertRaisesRegex(UnsupportedOperation, "derivation depth"):
                    check([source], last)
            else:
                self.assertEqual(len(check([source], last)["dependencies"]), size)

    def test_interface_only_and_unused_packages(self):
        self.profile["records"][PROGRAM]["links"] = []
        self.bodies[PROGRAM] = {"meaning": "independent"}
        self.profile["records"][PROGRAM] = entry("opaque", self.bodies[PROGRAM])
        a, b = self.sources()
        report = check([a, b])
        self.assertEqual(report["capability"], "unsupported-interpretation")
        self.assertEqual(len(report["dependencies"]), 1)
        self.assertEqual(report["packages"][0]["identity"]["sha256"], a.sha256)
        extra = self.build("unused", *example(self.parent, "unused"))
        with self.assertRaisesRegex(DataError, "unused package"):
            check([a, extra, b])

    def test_distinct_record_and_package_revisions(self):
        a, b = self.sources()
        p, bodies = example(self.parent, "other")
        row = p["records"][PROGRAM]
        row["revision"] = 2
        row["links"] = [edge(PROGRAM, "formula", external(b, "downstream"))]
        c = self.build("third", p, bodies)
        report = check([a, b, c])
        self.assertEqual([r["record"]["entry"]["revision"]
                          for r in report["dependencies"]], [1, 1, 2])
        with self.assertRaisesRegex(DataError, "ambiguous dataset edition"):
            check([a, b, self.build("downstream", p, bodies)])

    def test_unknown_and_malformed(self):
        self.profile["profile"] = "future"
        with self.assertRaisesRegex(UnsupportedOperation, "unknown measurement"):
            check(self.sources())
        self.profile, _ = example(self.parent, "other")
        doc, files = project("d", self.profile, self.bodies)
        files[FILE] = files[FILE].replace(b'{"foundation":', b'{"profile":0,"foundation":')
        with self.assertRaisesRegex(DataError, "duplicate"):
            check([self.base, write(self.root, "other", doc, files)])
        self.profile["records"][PROGRAM]["rule"] = dict(pin("units-rule"), sha256="f"*64)
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            check(self.sources())
