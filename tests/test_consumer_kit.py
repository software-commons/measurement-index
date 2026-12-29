from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from consumer import __main__ as reader
from research import consumer_kit as kit


class Kit(unittest.TestCase):
    def test_guides(self):
        files = {"docs/product.md", "docs/a.md", "schemas/domain/b.json"}
        local = b"[a](a.md) [b](../schemas/domain/b.json) [local](#p) [external](https://example.com)"
        self.assertEqual(kit.guide("docs/product.md", local, files), local)
        expected = f"[test](https://github.com/software-commons/measurement-index/blob/{kit.READER}/tests/a.py#p)"
        self.assertEqual(kit.guide("docs/product.md", b"[test](../tests/a.py#p)", files), expected.encode())
        with self.assertRaises(ValueError):
            kit.guide("docs/product.md", b"[other](../../outside)", files)

    def test_changed_sources(self):
        with TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "LICENSE").write_bytes(b"different")
            with self.assertRaisesRegex(ValueError, "different kit source LICENSE"):
                kit.sources(root)

    def test_reproducible_container(self):
        example = {"example/host.json": encode({"candidate": "different"}),
                   "example/plan.json": b"plan", "example/owner.zip": b"fixture"}
        with patch.object(kit, "sources", side_effect=lambda _: {}), patch.object(
                kit, "example", return_value=example):
            first = kit.build(None, None)
            self.assertEqual(first, kit.build(None, None))
        with ZipFile(BytesIO(first)) as archive:
            files = {k: archive.read(k) for k in archive.namelist()}
            self.assertEqual(list(files), sorted(files))
            manifest = parse(files["kit.json"])
            self.assertEqual(manifest["files"], {k: digest(v) for k, v in files.items() if k != "kit.json"})
        with TemporaryDirectory() as directory:
            path = Path(directory) / "reader.zip"
            path.write_bytes(first)
            with self.assertRaisesRegex(ValueError, "different candidate"):
                reader.inspect(path, path)
            for mutation in ("missing", "changed", "extra"):
                altered = files.copy()
                if mutation == "missing":
                    del altered["example/plan.json"]
                elif mutation == "changed":
                    altered["example/plan.json"] += b" "
                else:
                    altered["other"] = b"more"
                with ZipFile(path, "w") as archive:
                    for key, data in altered.items():
                        archive.writestr(key, data)
                with self.assertRaisesRegex(ValueError, "different kit"):
                    reader.files(path)
