from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

from commons_engine import digest, encode
from research import distribution_inventory as inventory


def archive(files):
    buf = BytesIO()
    with ZipFile(buf, "w") as stream:
        for name, content in files.items():
            stream.writestr(name, content)
    return buf.getvalue()


def data():
    item = encode({"owner": "example"})
    return archive({"knowledge.json": encode(dict(attachments={"record.json": digest(item)})),
                    "record.json": item})


def application(files):
    manifest = dict(stage="inspection-only", engine=inventory.consumer_kit.ENGINE,
                    files={k: digest(v) for k, v in files.items()})
    return archive(dict(files, **{"kit.json": encode(manifest)}))


class Distribution(TestCase):
    def test_engine_bytes_even_when_manifest_updated(self):
        engine = {"commons_engine/LICENSE": b"license", "commons_engine/NOTICE": b"notice"}
        files = {"example/owner.zip": data(), **engine}
        result = inventory.archives(application(files), "reader", engine)
        self.assertEqual(result["example"]["sha256"], digest(files["example/owner.zip"]))
        for name in engine:
            for changed in (files | {name: b"changed"}, {k: v for k, v in files.items() if k != name}):
                with self.assertRaisesRegex(ValueError, "engine distribution"):
                    inventory.archives(application(changed), "reader", engine)
        added = files | {"example/new.zip": data()}
        with self.assertRaisesRegex(ValueError, "nested archive"):
            inventory.archives(application(added), "reader", engine)

    def test_unlisted_data_or_pdf(self):
        for name in ("extra.json", "source.pdf"):
            other = archive({"knowledge.json": encode(dict(attachments={})), name: b"{}"})
            with self.assertRaises(ValueError):
                inventory.archives(other, "foundation")

    def test_original_or_missing_terms(self):
        raw = b"synthetic source"
        item = dict(path=inventory.SI, sha256=digest(raw))
        record = dict(artifact=item, locator="synthetic locator", reuse="synthetic terms")
        with patch.object(inventory, "SI_PIN", digest(raw)):
            files = {inventory.SI: raw}
            self.assertEqual(inventory.originals({"s": record}, files), {inventory.SI: ["s"]})
            for change in ({"reuse": " "}, {"locator": ""}, {"artifact": dict(item, sha256="other")}):
                with self.assertRaises(ValueError):
                    inventory.originals({"s": record | change}, files)
            with self.assertRaisesRegex(ValueError, "inventory"):
                inventory.originals({"s": record}, files | {"sces/artifacts/sources/x": raw})
