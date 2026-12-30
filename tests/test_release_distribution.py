"""Synthetic inventory exercises without scientific records or an active selection."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from commons_engine import digest, encode, parse
from research.release.distribution import Edition, archive, build, project
from research.release import retain_event as retention
from research.release import offline_candidate as offline


def example(event="b"*40, guide=b"binds the exact source and candidate,", report=b"fixture"):
    info = dict(source="a"*40, candidate=event, document="c"*64, approval=None)
    tree = "d"*64
    record = encode(dict(info, tracked_blobs=tree, selection={k: digest(report) for k in Edition.OUTPUTS}))
    files = {"candidate.json": record, "selection/qualification.json": report, "README.md": guide}
    files.update({str(k): b"fixture" for k in range(247)})
    files["domain.zip"] = b"fixture"
    files["inventory.json"] = encode(dict(info, stage="candidate", manifest=digest(record),
                                          report=digest(report),
                                          files={k: digest(v) for k, v in files.items()}))
    data = archive(files)
    return data, info["source"], event, tree, digest(report), digest(record), digest(data)


@patch.dict("research.release.project_terms.PINS", {}, clear=True)
class Distribution(unittest.TestCase):
    def test_reviewed_build_requires_project_terms_even_on_digest_match(self):
        case = example()
        expected = digest(project(*case)[0])
        with TemporaryDirectory() as name:
            base = Path(name).resolve()
            (base / "consumer.zip").write_bytes(case[0])
            with patch("research.release.companion.inventory", return_value={}) as inventory:
                with self.assertRaisesRegex(ValueError, "missing project license"):
                    build(base, base / "wrong", expected, *case[1:])
                inventory.assert_called_once_with(case[1])
            self.assertFalse((base / "wrong").exists())

    def test_projected_source_credits_and_limits_are_bound(self):
        from io import BytesIO
        from zipfile import ZipFile
        from research.release.materials import check_credits
        root = Path(__file__).resolve().parents[1]
        guide = (root / "research/release/candidate-guide.md.in").read_bytes()
        with ZipFile(BytesIO(project(*example(guide=guide))[0])) as z:
            page = z.read("README.md")
        check_credits(page)
        for name in (b"authority-gaps", b"guard-refresh", b"PROV-DM", b"SI Brochure",
                     b"commons_engine/LICENSE", b"separate decision", b"Version 2.0](LICENSE)",
                     b"original code, scientific definitions and documentation", b"Third-party"):
            self.assertIn(name, page)
            with self.assertRaisesRegex(ValueError, "source credits"):
                check_credits(page.replace(name, b""))

    def test_two_reconstructions_require_advance_copy_and_exact_event(self):
        case = example()
        kit, source, head, tree, report, manifest, kit_pin = case
        dist, proof = project(*case)
        evidence = parse(proof)
        from io import BytesIO
        from zipfile import ZipFile
        with ZipFile(BytesIO(kit)) as z:
            record = z.read("candidate.json")
        trace = "1"*64
        keys = ("source", "candidate", "report", "manifest", "kit", "traces")
        values = (source, head, report, manifest, kit_pin, trace)

        def rebuild(folder, pin, output):
            output.mkdir()
            for part in ("first", "second"):
                offline.store(output / part, {"consumer.zip": kit, "candidate.json": record})
            (output / "reproduction.json").write_bytes(b"fixture")

        for expected in (digest(proof), digest(project(*example("e"*40))[1])):
            with TemporaryDirectory() as tmp, patch.object(retention, "ARCHIVE", digest(b"reference")), \
                    patch.object(offline, "rebuild", rebuild), patch.object(retention, "exercise", return_value=trace):
                root = Path(tmp).resolve()
                saved, output, advance = root / "saved", root / "output", root / "advance.zip"
                saved.mkdir()
                line = " ".join((digest(dist), evidence["distribution_manifest"], expected))
                log = ("distribution " + line + "\nverified selected " + " ".join(values)).encode()
                handoff = offline.canonical(dict(zip(keys, values), log=digest(log), proof=expected,
                    distribution=digest(dist), distribution_manifest=evidence["distribution_manifest"],
                    run="software-commons/measurement-index/actions/runs/1/attempts/1"))
                files = {"handoff.json": handoff, "verification.log": log,
                         **{Path(k).name: b"fixture" for k in Edition.OUTPUTS}}
                offline.store(saved / "selection", files)
                offline.store(saved / "reference", {"foundation.zip": b"reference"})
                raw = offline.canonical(dict(retention=digest(Path(retention.__file__).read_bytes()),
                    handoff=digest(handoff), tree=tree, selection=offline.hashes(files),
                    source=source, candidate=head, report=report))
                (saved / "retained.json").write_bytes(raw)
                args = saved, digest(raw), digest(handoff), output
                with self.assertRaisesRegex(ValueError, "advance review copy"):
                    retention.replay(*args)
                advance.write_bytes(b"different")
                with self.assertRaisesRegex(ValueError, "advance review copy"):
                    retention.replay(*args, advance)
                self.assertFalse(output.exists())
                advance.write_bytes(dist)
                if expected != digest(proof):
                    with self.assertRaisesRegex(ValueError, "different distribution"):
                        retention.replay(*args, advance)
                    self.assertFalse((output / "comparison.json").exists())
                else:
                    retention.replay(*args, advance)
                    for label in ("first-distribution", "second-distribution"):
                        self.assertEqual((output / label / "event.json").read_bytes(), proof)
                        self.assertEqual((output / label / "distribution.zip").read_bytes(), dist)

    def test_event_has_separate_proof(self):
        a, proof = project(*example())
        b, other = project(*example("e"*40))
        self.assertEqual(a, b)
        self.assertNotEqual(proof, other)
        self.assertNotEqual(parse(proof)["event_manifest"], parse(other)["event_manifest"])
        self.assertEqual(parse(proof)["distribution"], digest(a))
        self.assertIsNone(parse(proof)["approval"])

    def test_different_external_identity(self):
        case = example()
        for index in range(1, len(case)):
            args = list(case)
            args[index] = "f"*len(args[index])
            with self.assertRaises(ValueError):
                project(*args)

    def test_review_survives_only_identical_content(self):
        expected = digest(project(*example())[0])
        with TemporaryDirectory() as name:
            base = Path(name).resolve()
            folder = base / "input"
            folder.mkdir()
            for case in (example(guide=b"binds the exact source and candidate, changed"),
                         example(report=b"other")):
                (folder / "consumer.zip").write_bytes(case[0])
                with self.assertRaisesRegex(ValueError, "reviewed distribution"):
                    build(folder, base / "wrong", expected, *case[1:])
                self.assertFalse((base / "wrong").exists())
