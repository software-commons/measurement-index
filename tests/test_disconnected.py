import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

from research import disconnected as d


def packet(files):
    raw = io.BytesIO()
    with zipfile.ZipFile(raw, "w") as archive:
        for key, value in files.items():
            archive.writestr(key, value)
    return raw.getvalue()


class OfflineBuild(unittest.TestCase):
    def test_outputs(self):
        files = dict.fromkeys(d.EXTRA, b"{}")
        files["control"] = b"a"
        with patch.object(d, "EXPECTED", d.hashes({"control": b"a"})):
            self.assertEqual(d.check(packet(files)), files)
            with self.assertRaisesRegex(ValueError, "drift"):
                d.check(packet(dict(files, control=b"b")))
            with self.assertRaisesRegex(ValueError, "inventory"):
                d.check(packet(dict(files, extra=b"a")))
            del files["control"]
            with self.assertRaisesRegex(ValueError, "inventory"):
                d.check(packet(files))

    def test_reject_different_second_build(self):
        first = dict.fromkeys(d.EXTRA, b"{}")
        second = dict(first, **{"environment.json": b'{"other":1}'})
        with TemporaryDirectory() as temp, patch.object(d, "EXPECTED", {}), patch.object(
                d, "inputs", return_value=({}, {}, b"")), patch.object(
                d.subprocess, "check_output", side_effect=[packet(first), packet(second)]) as run:
            dest = Path(temp) / "out"
            with self.assertRaisesRegex(ValueError, "different rebuild"):
                d.rebuild(None, None, None, dest)
            self.assertFalse((dest / "manifest.json").exists())
            self.assertEqual(run.call_count, 2)
            for call in run.call_args_list:
                for option in ("--network=none", "--pull=never", "--read-only", "--cpus=0.5"):
                    self.assertIn(option, call.args[0])

    def test_untrusted_wheels(self):
        with TemporaryDirectory() as temp:
            for name in d.WHEELS:
                (Path(temp) / name).write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "wheel drift"):
                d.inputs(None, None, Path(temp))
