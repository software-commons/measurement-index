from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from research.release import companion, distribution, project_terms as terms
from research.release.first_edition import Edition


class ProjectTerms(unittest.TestCase):
    def setUp(self):
        self.files = {"LICENSE": b"synthetic test only\n", "NOTICE": b"fixture only\n"}
        self.pins = {k: digest(v) for k, v in self.files.items()}

    def test_project_license(self):
        root = Path(__file__).resolve().parents[1]
        raw = (root / "LICENSE").read_bytes()
        self.assertEqual(digest(raw), "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30")
        self.assertEqual(terms.verify({"LICENSE": raw}, required=True), {"LICENSE": raw})
        with self.assertRaisesRegex(ValueError, "inventory"):
            terms.verify({"commons_engine/LICENSE": raw}, required=True)
        with self.assertRaisesRegex(ValueError, "different project"):
            terms.verify({"LICENSE": raw + b" "}, required=True)

    def test_no_inferred_grant(self):
        with patch.object(terms, "PINS", {}):
            self.assertEqual(terms.verify({"commons_engine/LICENSE": b"fixture"}), {})
            with self.assertRaisesRegex(ValueError, "missing project"):
                terms.from_source({}, required=True)
            with self.assertRaisesRegex(ValueError, "inventory"):
                terms.verify(self.files)

    def test_exact_independent_files(self):
        with patch.object(terms, "PINS", self.pins):
            with patch.object(companion, "blobs", return_value=self.files) as read:
                paths = dict.fromkeys(["LICENSE", "NOTICE", "README.md"])
                self.assertEqual(terms.from_source(paths, required=True), self.files)
                read.assert_called_once_with(paths, set(self.files))
            for key in self.files:
                for new in (None, b"", b"changed"):
                    files = self.files.copy()
                    if new is None:
                        files.pop(key)
                    else:
                        files[key] = new
                    with self.assertRaises(ValueError):
                        terms.verify(files)
        for pins in ({"NOTICE": self.pins["NOTICE"]}, self.pins | {"other": "0"*64}):
            with patch.object(terms, "PINS", pins), self.assertRaises(ValueError):
                terms.verify(self.files)

    def test_copy_into_historical_view(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            out = root / "view"
            out.mkdir()
            for name, raw in self.files.items():
                (root / name).write_bytes(raw)
            (root / "ignored").write_bytes(b"unrelated")
            terms.copy_for_inspection(root, out)
            self.assertEqual({p.name: p.read_bytes() for p in out.iterdir()}, self.files)

    def test_projection_preserves_pinned_terms(self):
        source, candidate = "a"*40, "b"*40
        tree, report, document = "c"*64, digest(b"report"), "e"*64
        manifest = encode(dict(source=source, candidate=candidate, tracked_blobs=tree, document=document,
                               selection={Edition.REPORT: report}, approval=None))
        for files in ({"LICENSE": self.files["LICENSE"]}, self.files):
            pins = {k: digest(v) for k, v in files.items()}
            payload = dict(files)
            payload.update({"candidate.json": manifest, "domain.zip": b"domain",
                            "README.md": b"binds the exact source and candidate,",
                            "commons_engine/LICENSE": b"upstream", "commons_engine/NOTICE": b"other"})
            payload["selection/qualification.json"] = b"report"
            payload.update({str(i): b"item" for i in range(245)})
            def project():
                index = dict(source=source, candidate=candidate, approval=None, stage="candidate",
                             report=report, manifest=digest(manifest), document=document,
                             files={k: digest(v) for k, v in payload.items()})
                raw = distribution.archive(payload | {"inventory.json": encode(index)})
                return distribution.project(raw, source, candidate, tree, report,
                                            digest(manifest), digest(raw))[0]
            with patch.object(terms, "PINS", pins):
                with ZipFile(BytesIO(project())) as archive:
                    index = parse(archive.read("inventory.json"))
                    for name, raw in files.items():
                        self.assertEqual(archive.read(name), raw)
                        self.assertEqual(index["files"][name], pins[name])
                    self.assertEqual(archive.read("commons_engine/LICENSE"), b"upstream")
                payload["LICENSE"] = b"substituted"
                with self.assertRaisesRegex(ValueError, "different project"):
                    project()
