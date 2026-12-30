"""Synthetic event, scope and product boundaries."""

from pathlib import Path
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

from commons_engine import encode, digest
from research.release import candidate_verification as checks
from research.release.event_source import route


BASE, HEAD = "1"*40, "2"*40


class CandidateChecks(unittest.TestCase):
    def test_events(self):
        for branch in ("main", "other"):
            ref = "refs/heads/" + branch
            for name, payload in (
                ("push", dict(ref=ref, before=BASE)),
                ("pull_request", dict(pull_request=dict(base=dict(ref=branch, sha=BASE)))),
                ("merge_group", dict(merge_group=dict(base_ref=ref, base_sha=BASE))),
            ):
                with self.subTest(name=name, branch=branch):
                    if branch == "main":
                        self.assertEqual(route(name, payload, HEAD, {HEAD}.__contains__), BASE)
                        self.assertEqual(route(name, payload, HEAD, lambda _: False), HEAD)
                    else:
                        with self.assertRaises(ValueError):
                            route(name, payload, HEAD, {HEAD}.__contains__)
                    for active in ({BASE}, {BASE, HEAD}):
                        with self.assertRaises(ValueError):
                            route(name, payload, HEAD, active.__contains__)
        with self.assertRaises(ValueError):
            route("push", dict(ref=ref.replace("other", "main"), before="0"*40), HEAD, bool)

    def test_scope(self):
        edition = checks.Edition(BASE)
        selection = edition.choice([("item", str(i), "1") for i in range(219)], "fixture")
        path = edition.FOLDER + "claims.json"
        report = dict(selection_sha256=digest(encode(selection)), source_commit=BASE,
                      claims=selection["claims"], evaluated_at="fixture", synthetic=False,
                      dataset_version=edition.EDITION, release=edition.RELEASE,
                      outcome="structure-and-recorded-review-qualified",
                      artifacts=[dict(path=path, sha256=digest(b"fixture"))])
        with TemporaryDirectory() as scratch, patch.object(checks, "custody", return_value="tree"):
            root = Path(scratch).resolve()
            (root / edition.FOLDER).mkdir(parents=True)
            (root / checks.SELECTION).write_bytes(encode(selection))
            (root / path).write_bytes(b"fixture")
            def verify(change, pin=None):
                raw = encode(report | change)
                (root / edition.REPORT).write_bytes(raw)
                return checks.selected(root, BASE, HEAD, digest(raw) if pin is None else pin)
            self.assertEqual(verify({}), "tree")
            for pin in ("", "0"*64, "1"*64):
                with self.assertRaises(ValueError):
                    verify({}, pin)
            for change in (dict(source_commit=HEAD), dict(synthetic=True),
                           dict(claims=report["claims"][:-1]), dict(selection_sha256="0"*64)):
                with self.assertRaises(ValueError):
                    verify(change)
            (root / path).write_bytes(b"drift")
            with self.assertRaises(ValueError):
                verify({})

    def test_wrong_product(self):
        with self.assertRaisesRegex(ValueError, "reference projection"):
            checks.expected_product({"unrelated": True}, BASE)
        with TemporaryDirectory() as scratch:
            root = Path(scratch).resolve()
            data = encode(dict(source=BASE, candidate=HEAD, tracked_blobs="tree",
                               selection={checks.Edition.REPORT: "report"}, approval=None))
            (root / "candidate.json").write_bytes(data)
            for pin, tree in (("wrong", "tree"), (digest(data), "wrong")):
                with self.assertRaisesRegex(ValueError, "different manifest|different candidate"):
                    checks.exercise(root, root, BASE, HEAD, "report", pin, tree, root / "unused")
