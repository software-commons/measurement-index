import unittest

from commons_engine import DataError, Engine, UnsupportedOperation, digest, encode

from research.common_example import example


class Common(unittest.TestCase):
    def setUp(self):
        self.doc = example()
        self.reader = Engine(self.doc, sha256=digest(encode(self.doc)))

    def check(self, op, expected, gaps=(), **args):
        report = self.reader.run(op, **args)
        declaration = self.doc["rules"]["operations"][op]
        self.assertEqual(report["operation"], op)
        self.assertEqual(report["input_sha256"], digest(encode(args)))
        self.assertEqual(report["operation_sha256"], digest(encode(declaration)))
        self.assertEqual(report["explanation"], declaration["explanation"])
        self.assertEqual(report["identity"]["sha256"], digest(encode(self.doc)))
        self.assertEqual(report["trace"], [dict(identity=report["identity"],
                                                evidence=self.doc["evidence"])])
        self.assertEqual(report["status"], "unresolved" if gaps else "unqualified")
        self.assertEqual(report["unknown"], [dict(id=k, field=f) for k, f in gaps])
        if declaration["kind"] == "compare":
            self.assertEqual(list(report["value"]), declaration["fields"])
        self.assertEqual(encode(report["value"]), encode(expected))

    def test_identity(self):
        self.check("read", self.doc["records"][-1], id="a")
        self.check("read", self.doc["records"][-1], id="SOURCE")
        with self.assertRaises(DataError):
            self.reader.run("read", id="duration")
        self.check("find", ["b", "c"], query="DuR")
        self.check("find", [], query="*")
        self.check("find", ["a"], query="asi")

    def test_direct_and_transitive(self):
        targets = self.reader.run("direct", id="d")
        self.assertEqual(targets["status"], "unqualified")
        self.assertEqual(sorted(t["link"]["id"] for t in targets["value"]), ["b", "c"])
        self.assertTrue(all(t["resolved"] and t["link"]["evidence"] == ["fixture"]
                            for t in targets["value"]))
        self.check("closure", ["a", "b", "c"], id="d")
        self.check("closure", [], id="a")
        self.doc["records"][-1]["links"].append(dict(id="d", relation="needs", evidence=["fixture"]))
        with self.assertRaises(DataError):
            Engine(self.doc).run("closure", id="d")

    def test_permuted_source_inventory(self):
        self.doc["records"].reverse()
        self.doc["records"][-1]["links"].reverse()
        self.reader = Engine(self.doc)
        self.check("closure", ["a", "b", "c"], id="d")
        self.check("find", ["b", "c"], query="time")
        self.check("select", dict(matched=["a", "c"], excluded=["b"], unresolved=["d"]),
                   [("d", "revision")], minimum=2)

    def test_evidence_withdrawal(self):
        self.doc["evidence"]["fixture"]["status"] = "withdrawn"
        self.reader = Engine(self.doc)
        for op, args in [("read", dict(id="a")), ("find", dict(query="time")),
                         ("fields", dict(left="a", right="c")), ("direct", dict(id="d")),
                         ("closure", dict(id="d")), ("check", dict(id="a", minimum=1)),
                         ("select", dict(minimum=1))]:
            with self.subTest(op=op):
                result = self.reader.run(op, **args)
                self.assertEqual(result["status"], "unresolved")
                self.assertIsNone(result["value"])
                self.assertEqual(result["trace"][0]["evidence"]["fixture"]["status"], "withdrawn")

    def test_unavailable_target(self):
        row = self.doc["records"][0]
        link = dict(id="missing", relation="remote", evidence=["fixture"],
                    external=dict(dataset="other", edition="1.0.0", digest="b"*64))
        row["links"].append(link)
        self.doc["rules"]["operations"]["direct"]["relation"] = "remote"
        self.reader = Engine(self.doc)
        self.check("direct", [dict(link=link, resolved=False)], [("d", "remote")], id="d")

    def test_field_equality(self):
        self.check("fields", dict(shared=dict(left=True, right=False, equal=False),
                                  revision=dict(left=2, right=None, equal=None)),
                   [("d", "revision")], left="a", right="d")
        self.check("fields", dict(shared=dict(left=True, right=True, equal=True),
                                  revision=dict(left=2, right=2, equal=True)),
                   left="a", right="c")

    def test_decisive_value_with_gap(self):
        self.check("check", True, id="a", minimum=2)
        self.check("check", False, id="b", minimum=2)
        self.check("check", False, [("d", "revision")], id="d", minimum=2)
        self.check("select", dict(matched=["a", "c"], excluded=["b"], unresolved=["d"]),
                   [("d", "revision")], minimum=2)
        for args in (dict(minimum=True), {}, dict(minimum=2, other=3)):
            with self.assertRaises(DataError):
                self.reader.run("select", **args)

    def test_unknown_kind_and_compatible_name(self):
        operations = self.doc["rules"]["operations"]
        operations["another"] = operations["read"].copy()
        self.reader = Engine(self.doc)
        self.check("another", self.doc["records"][-1], id="a")
        self.doc["requires"].append("novel")
        operations["another"]["kind"] = "novel"
        with self.assertRaises(UnsupportedOperation):
            Engine(self.doc)
