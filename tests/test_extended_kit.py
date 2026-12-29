from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from commons_engine import digest, parse
from research import consumer_kit, extended_kit, extended_replay


class ExtendedKit(unittest.TestCase):
    def test_reject_wrong_bytes_before_use(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "wrong.zip"
            path.write_bytes(b"not an application")
            with self.assertRaisesRegex(ValueError, "different input"):
                extended_kit.build(path, None)
            with patch.object(extended_replay.sys, "flags", isolated=True, no_site=True), \
                    patch.object(extended_replay.sys, "dont_write_bytecode", True), \
                    self.assertRaisesRegex(ValueError, "wrong extended application"):
                extended_replay.main(path, None, None, None)

    def test_inventory_and_determinism(self):
        inventory = (consumer_kit.ROOT / "kit-sources.psv").read_text().splitlines()[1:]
        modules = {row.split("|")[0]: b"" for row in inventory if row.startswith("measurement/")}
        with patch.object(consumer_kit, "sources", return_value=modules), \
                patch.object(consumer_kit, "example", return_value={}):
            original = consumer_kit.build(None, None)
        with TemporaryDirectory() as folder, patch.object(extended_kit, "READER", digest(original)), \
                patch.object(extended_kit, "samples", return_value=b"{}"):
            base = Path(folder) / "base.zip"
            base.write_bytes(original)
            raw = extended_kit.build(base, None)
            self.assertEqual(raw, extended_kit.build(base, None))
            self.assertEqual(base.read_bytes(), original)
        with ZipFile(BytesIO(raw)) as archive:
            files = archive.namelist()
            self.assertEqual(files, sorted(set(files)))
            manifest = parse(archive.read("kit.json"))
            self.assertEqual(manifest["base"], digest(original))
            self.assertEqual(manifest["files"], {k: digest(archive.read(k)) for k in files if k != "kit.json"})
            for name in ("elapsed", "design", "finite"):
                self.assertIn("measurement/" + name + ".py", files)
            self.assertEqual(manifest["stage"], "inspection-only")
