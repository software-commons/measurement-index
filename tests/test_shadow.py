from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from research import history_batch as batch
from research import shadow


class Batch(unittest.TestCase):
    def test_binary_boundaries(self):
        obj = b"0" * 40
        data = b"\0a\n\r\xff"
        header = b"100644 blob " + obj
        tree = (header + b"   5\tsces/artifacts/a.bin\0" +
                header + b" 0\tsces/artifacts/b.bin\0")
        entries = list(batch.inventory(tree))
        raw = obj + b" blob 5\n" + data + b"\n" + obj + b" blob 0\n\n"
        self.assertEqual(list(batch.unpack(entries, raw)),
                         [("sces/artifacts/a.bin", data), ("sces/artifacts/b.bin", b"")])
        for damaged in (raw[:-1], raw + b"\n", raw.replace(b"blob 5", b"blob 6"),
                        b"1" + raw[1:], raw[1:], raw[:48]):
            with self.assertRaises(batch.Fallback):
                list(batch.unpack(entries, damaged))
        for broken in (tree[:-1], tree.replace(b"100644", b"120000"),
                       tree.replace(b"5", b"16777217"), tree.replace(b"a.bin", b"\na")):
            with self.assertRaises(batch.Fallback):
                list(batch.inventory(broken))

    def test_fallback_is_whole_check(self):
        trace = {}
        with patch.object(batch, "read", side_effect=batch.Fallback("unexpected mode")):
            result = batch.history(SimpleNamespace(root=None), None, "a"*40, trace,
                                   lambda base: (base, set()))
        self.assertEqual(result, ("a"*40, set()))
        self.assertEqual(trace, {"fallback": "unexpected mode"})

    def test_first_rewrite(self):
        rows = [("sces/releases/r/x", b"a"), ("sces/artifacts/y", b"b")]
        registry = SimpleNamespace(root=None, file=lambda path: b"a")

        def require(valid, code, path):
            if not valid:
                raise ValueError(code + " " + path)
        with patch.object(batch, "read", return_value=rows):
            with self.assertRaisesRegex(ValueError, "history-rewrite sces/artifacts/y"):
                batch.history(registry, SimpleNamespace(require=require), "a"*40, {}, None)


class Dependencies(unittest.TestCase):
    def test_old_and_new(self):
        old = {"x": (1, ()), "a": (2, ("x",)), "b": (3, ("a",)), "z": (4, ())}
        new = {"a": (2, ()), "b": (3, ("a", "c")), "c": (1, ("b",)), "z": (4, ())}
        self.assertEqual(shadow.impact(old, new), set("xabc"))
        self.assertEqual(shadow.impact(new, old), set("xabc"))
        self.assertEqual(shadow.impact(old, old), set())

    def test_context_and_membership(self):
        x, y = "sces/records/claim/x.json", "sces/records/source/y.json"
        data = {x: b"x", y: b"y"}
        before = shadow.graph("v1", data)
        self.assertIn("schema/" + y, shadow.impact(before, shadow.graph("v2", data)))
        for current in ({y: b"y"}, {x: b"xx", y: b"y"}):
            diff = shadow.impact(before, shadow.graph("v1", current))
            self.assertTrue({"membership", "registry", x, "schema/" + x} <= diff)
            self.assertNotIn("schema/" + y, diff)


class SyntheticRegistry:
    """A record is loaded before history, just like the pinned policy."""
    path = "sces/records/claim/x.json"

    def __init__(self, root, bundle, now, repository):
        self.root = root
        self.files = {}
        self.records = {}
        self.dispositions = {}
        self.graph = {}
        self.active_reviews = {}
        self.schema_check("claim", self.file(self.path), self.path)

    def file(self, path):
        self.files[path] = (self.root / path).read_bytes()
        return self.files[path]

    def schema_check(self, name, data, label):
        if data == b"bad":
            raise ValueError("rejected")

    def check_history(self, commit):
        self.file(self.path)
        return None, set()

    def validate_publication(self, base):
        self.check_history(base)
        return "ok"


class Differential(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.path = SyntheticRegistry.path
        self.file = self.root / self.path
        self.file.parent.mkdir(parents=True)
        self.file.write_bytes(b"original")
        self.session = shadow.Session()
        policy = SimpleNamespace(Registry=SyntheticRegistry, canonical=lambda x: json.dumps(x).encode(),
                                 git=lambda *args: b"", require=self.require)
        for key, value in (("environment", lambda base: {"base": base}),
                           ("load_policy", lambda path: policy), ("coverage", lambda path: {})):
            patcher = patch.object(shadow, key, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch.object(batch, "read")
        self.reader = patcher.start()
        self.addCleanup(patcher.stop)
        self.reader.side_effect = lambda *args: [(self.path, self.file.read_bytes())]

    def require(self, valid, code, path):
        if not valid:
            raise ValueError(code + " " + path)

    def compare(self, commit="a"):
        return self.session.compare(self.root, None, commit * 40)

    def test_reuse_and_invalidation(self):
        for content, commit, expected in ((b"original", "a", False), (b"original", "a", True),
                                          (b"new", "a", False), (b"new", "b", False),
                                          (b"original", "a", False)):
            self.file.write_bytes(content)
            report = self.compare(commit)
            witness = {self.path: sha256(content).hexdigest()} if expected else {}
            self.assertEqual(report["shadow"]["witnesses"], witness)
            self.assertEqual(report["exercised"], expected)

    def test_detached_context(self):
        report = self.compare()
        report["context"]["base"] = "b"*40
        self.assertTrue(self.compare()["exercised"])

    def test_lost_second_witness(self):
        self.compare()
        original = shadow.evaluate

        def omit(*args, **kwargs):
            result, trace = original(*args, **kwargs)
            if kwargs["shadow"]:
                self.assertEqual([c["registry"] for c in trace["calls"]], ["registry", "eligible"])
                trace["calls"].pop()
            return result, trace

        with patch.object(shadow, "evaluate", side_effect=omit), self.assertRaises(shadow.Divergence):
            self.compare()
        self.assertTrue(self.session.disabled)

    def test_interruption_before_delivery(self):
        self.compare()
        with patch.object(shadow, "deepcopy", side_effect=KeyboardInterrupt), self.assertRaises(KeyboardInterrupt):
            self.compare()
        self.assertIsNone(self.session.previous)
        self.assertFalse(self.compare()["exercised"])

    def test_interruption_and_rejection(self):
        self.compare()
        with patch.object(shadow, "evaluate", side_effect=InterruptedError):
            with self.assertRaises(InterruptedError):
                self.compare()
        self.assertFalse(self.compare()["exercised"])
        self.file.write_bytes(b"bad")
        self.assertFalse(self.compare()["result"]["ok"])
        self.file.write_bytes(b"original")
        self.assertFalse(self.compare()["exercised"])

    def test_empty_batch_detected_even_if_registry_read_every_file(self):
        self.compare()
        self.reader.side_effect = lambda *args: []
        with self.assertRaises(shadow.Divergence) as error:
            self.compare()
        details = error.exception.args[0]
        self.assertEqual(details["full"]["files"], details["shadow"]["files"])
        self.assertNotEqual(details["full"]["history"], details["shadow"]["history"])
        with self.assertRaisesRegex(shadow.Divergence, "disabled"):
            self.compare()

    def test_fallback_not_equivalence_evidence(self):
        self.compare()
        self.reader.side_effect = batch.Fallback("oversize")
        report = self.compare()
        self.assertTrue(report["result"]["ok"])
        self.assertFalse(report["exercised"])

    def test_no_active_selection(self):
        self.compare()
        selection = self.root / "sces/publication.json"
        selection.write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "active selection"):
            self.compare()
        self.assertIsNone(self.session.previous)

    def test_pinned_selection(self):
        selection = self.root / "sces/publication.json"
        selection.write_bytes(b"v1")
        self.session.selection_pin = shadow.fingerprint(b"v1")
        outputs = {"sces/releases/r/" + name: name.encode()
                   for name in ("qualification.json", "claims.json")}
        for name, raw in outputs.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)

        def publish(registry, base):
            registry.check_history(base)
            for _ in range(2):
                registry.build({"claims": ["x"]}, registry.file("sces/publication.json"))
            for name in outputs:
                registry.file(name)
            return "qualified"

        with patch.object(SyntheticRegistry, "build", create=True, return_value=outputs), patch.object(
                SyntheticRegistry, "validate_publication", publish):
            self.assertFalse(self.compare()["exercised"])
            self.assertTrue(self.compare()["exercised"])
            selection.write_bytes(b"v2")
            with self.assertRaisesRegex(ValueError, "different active selection"):
                self.compare()
            self.assertIsNone(self.session.previous)
            self.session.selection_pin = shadow.fingerprint(b"v2")
            self.assertFalse(self.compare()["exercised"])
            (self.root / next(iter(outputs))).write_bytes(b"stale")
            with self.assertRaises(shadow.Divergence):
                self.compare()
            self.assertTrue(self.session.disabled)

    def test_missing_or_invalid_pin(self):
        self.session.selection_pin = "a" * 64
        with self.assertRaisesRegex(ValueError, "different active selection"):
            self.compare()
        (self.root / "sces/publication.json").write_bytes(b"v1")
        self.session.selection_pin = ""
        with self.assertRaisesRegex(ValueError, "different active selection"):
            self.compare()

    def test_empty_success_cannot_attest_publication(self):
        (self.root / "sces/publication.json").write_bytes(b"v1")
        self.session.selection_pin = shadow.fingerprint(b"v1")
        with self.assertRaises(shadow.Divergence):
            self.compare()

    def test_mixed_case_selection(self):
        (self.root / "sces/Publication.json").write_bytes(b"{}")
        with self.assertRaisesRegex(ValueError, "active selection"):
            self.compare()
        self.assertIsNone(self.session.previous)

    def test_omitted_hit_and_changed_selection(self):
        self.compare()
        actual = shadow.evaluate

        def lose_witness(*args, **kwargs):
            result, trace = actual(*args, **kwargs)
            trace["witnesses"].clear()
            return result, trace

        with patch.object(shadow, "evaluate", lose_witness):
            with self.assertRaises(shadow.Divergence):
                self.compare()
        self.session = shadow.Session()
        with patch.object(SyntheticRegistry, "check_history", return_value=({"release": "r"}, {"r"})):
            with self.assertRaises(shadow.Divergence):
                self.compare()

    def test_stale_success(self):
        self.compare()
        with patch.object(SyntheticRegistry, "schema_check", side_effect=ValueError("stale")):
            with self.assertRaises(shadow.Divergence):
                self.compare()
        self.assertTrue(self.session.disabled)
