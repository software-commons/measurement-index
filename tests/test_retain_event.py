"""Exercise handoff validation with invented values and no real approval."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from research.release import retain_event as retain
from research.release.retain_event import binding, offline, outside


class Handoff(unittest.TestCase):
    def setUp(self):
        self.keys = ("source", "candidate", "report", "manifest", "kit", "traces")
        self.info = {name: str(i+1)*(40 if i < 2 else 64) for i, name in enumerate(self.keys)}
        self.log = ("distribution " + " ".join(x*64 for x in "789") + "\n" +
                    "2000-01-01T00:00:00Z verified selected " +
                    " ".join(self.info.values()) + "\n").encode()
        self.info["run"] = "software-commons/measurement-index/actions/runs/1/attempts/2"

    def check(self, log, **changes):
        info = dict(self.info, log=offline.pin(log)) | changes
        if info["run"] != "local-rehearsal":
            info.update(distribution="7"*64, distribution_manifest="8"*64, proof="9"*64)
        raw = offline.canonical(info)
        return binding(raw, offline.pin(raw), log)

    def test_retain_external_pins(self):
        self.assertEqual(self.check(self.log)["run"], self.info["run"])
        self.assertEqual(self.check(b"local only", run="local-rehearsal")["run"], "local-rehearsal")
        with self.assertRaisesRegex(ValueError, "untrusted"):
            binding(b"{}", "0"*64, b"")

    def test_ambiguous_or_wrong_record(self):
        for bad in (b"", self.log*2, self.log.replace(b"selected", b"development"),
                    b"echo " + self.log, self.log.rstrip() + b" extra",
                    self.log.split(b"\n", 1)[1], self.log.replace(b"7"*64, b"0"*64)):
            with self.assertRaises(ValueError):
                self.check(bad)
        for name in self.keys:
            with self.assertRaises(ValueError):
                self.check(self.log, **{name: "a"*len(self.info[name])})
        for change in (dict(run="other"), dict(candidate=self.info["source"]),
                       dict(report="0"*64), dict(approval=True)):
            with self.assertRaises(ValueError):
                self.check(self.log, **change)

    def test_output_isolation(self):
        for path in (offline.ROOT / ".git" / "output", Path("../input/../input/out")):
            with self.assertRaisesRegex(ValueError, "external"):
                outside(path, Path("../input"))
        outside(Path("../separate"), Path("../input"))

    def test_only_final_comparison_is_success(self):
        with TemporaryDirectory() as temp:
            source = Path(temp).resolve() / "input"
            source.mkdir()
            claims = {Path(k).name: k.encode() for k in retain.Edition.OUTPUTS}
            manifest = offline.canonical(dict(selection={k: offline.pin(k.encode())
                                                        for k in retain.Edition.OUTPUTS}))
            self.info.update(run="local-rehearsal", log=offline.pin(self.log),
                             kit=offline.pin(b"kit"), manifest=offline.pin(manifest))
            raw = offline.canonical(self.info)
            files = {"handoff.json": raw, "verification.log": self.log, **claims}
            offline.store(source / "selection", files)
            offline.store(source / "reference", {"foundation.zip": b"reference"})
            record = offline.canonical(dict(retention=offline.pin(Path(retain.__file__).read_bytes()),
                                            handoff=offline.pin(raw), tree="fixture",
                                            selection=offline.hashes(files),
                                            **{k: self.info[k] for k in self.keys[:3]}))
            (source / "retained.json").write_bytes(record)

            def rebuild(directory, digest, output):
                output.mkdir()
                for label in ("first", "second"):
                    offline.store(output / label, {"consumer.zip": b"kit", "candidate.json": manifest})
                (output / "reproduction.json").write_bytes(b"fixture")

            with patch.object(retain, "ARCHIVE", offline.pin(b"reference")), \
                    patch.object(offline, "rebuild", rebuild), patch.object(retain, "exercise") as run:
                args = source, offline.pin(record), offline.pin(raw)
                bad, good = source.parent / "bad", source.parent / "good"
                run.return_value = "wrong"
                with self.assertRaisesRegex(ValueError, "event traces"):
                    retain.replay(*args, bad)
                self.assertFalse((bad / "comparison.json").exists())
                run.return_value = self.info["traces"]
                result = retain.replay(*args, good)
                self.assertEqual(result, offline.pin((good / "comparison.json").read_bytes()))
