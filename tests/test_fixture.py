from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from commons_engine import DataError, UnsupportedOperation, digest, encode, package_bytes
from measurement.context import PROFILE as MATCH
from measurement.fixture import compare as probe, FILE, PROFILE

TARGET = {"statistic": "p95", "load": "peak", "population": "successes",
          "boundary": "client", "estimator": "nearest-rank", "protocol": "invoice-v1"}
REQUIRED = ("statistic", "load", "population", "boundary", "estimator", "protocol")
RULE = encode({"profile": MATCH, "operation": "match-summary", "use": "synthetic-probe",
               "conditions": {k: {"meaning": "example/1/" + k, "relation": "same-label",
                                  "requires": []} for k in REQUIRED}})


def compare(*args):
    return probe(*args, rule=RULE, pin=digest(RULE), understood={"example/1/" + k for k in REQUIRED})


def product(directory, dataset, key, values, parent=None, **overrides):
    profile = {"owner": dataset, "id": key, "version": PROFILE,
               "kind": "summary" if parent else "duration", **overrides}
    raw = encode(profile)
    basis = {"evidence": ["fixture"]}
    operations = {"lookup": {"kind": "get", "explanation": "Get fixture.", **basis}}
    links = []
    if parent:
        operations["unit"] = {"kind": "traverse", "relation": "unit",
                              "explanation": "Resolve fixture unit.", **basis}
        links.append({"id": "tick", "relation": "unit", **basis,
                      "external": {"dataset": "base", "edition": "0.1.0", "digest": parent}})
    fields = {k: "integer" if type(v) is int else "string" for k, v in values.items()}
    doc = {"contract": "software-commons/1.0", "dataset": dataset, "edition": "0.1.0",
           "source": digest(encode([profile, values, parent])),
           "requires": [op["kind"] for op in operations.values()],
           "coverage": {"scope": "Synthetic probe", "limitations": ["Test only"],
                        "exclusions": {"inference": "No real observations"}},
           "schema": {"id": PROFILE, "edition": "0.1.0", "fields": fields},
           "rules": {"edition": "0.1.0", "operations": operations},
           "evidence": {"fixture": {"locator": "tests/test_fixture.py", "revision": "1",
                                    "status": "provisional"}},
           "records": [{"id": key, "label": key, "aliases": ["alias"], "links": links,
                        "facts": {k: {"value": v, **basis} for k, v in values.items()}, **basis}],
           "attachments": {FILE: digest(raw)}}
    path = Path(directory, dataset + ".zip")
    path.write_bytes(package_bytes(doc, {FILE: raw}))
    return path, digest(encode(doc))


class Offline(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.base = product(self.root, "base", "tick", {"ticks_per_second": 1000})

    def extension(self, name="consumer", facts=TARGET, **options):
        return product(self.root, name, "summary", facts, self.base[1], **options)

    def test_owner_and_repeatability(self):
        original = self.base[0].read_bytes()
        for name in ("consumer", "new-owner"):
            extension = self.extension(name)
            before = extension[0].read_bytes()
            result = compare(self.base, extension, TARGET, 125)
            self.assertEqual(result["outcome"], "valid-comparison")
            self.assertEqual(result["qualification"], "synthetic-only")
            self.assertEqual(result["seconds"], [1, 8])
            self.assertEqual(result["trace"][1]["identity"]["dataset"], name)
            self.assertEqual(before, self.extension(name)[0].read_bytes())
            self.assertEqual(encode(result), encode(compare(self.base, extension, TARGET, 125)))
        self.assertEqual(original, self.base[0].read_bytes())

    def test_refusals(self):
        incomplete = {k: v for k, v in TARGET.items() if k != "load"}
        with self.assertRaisesRegex(DataError, "/left"):
            compare(self.base, self.extension(facts=incomplete), incomplete, 0)
        result = probe(self.base, self.extension(), TARGET, 125, rule=RULE, pin=digest(RULE),
                       understood=set())
        self.assertEqual(result["outcome"], "unsupported-interpretation")
        self.assertNotIn("seconds", result)
        for field, value in (("statistic", "mean"), ("population", "attempts"),
                             ("boundary", "server"), ("load", None)):
            result = compare(self.base, self.extension(facts={**TARGET, field: value}), TARGET, 0)
            self.assertNotIn("seconds", result)
            self.assertEqual(result["outcome"], "invalid-comparison" if value else "insufficient-evidence")
            self.assertEqual(result["differences" if value else "missing"], [field])

    def test_substitution(self):
        ext = self.extension()
        with self.assertRaises(DataError):
            compare(self.base, (ext[0], "0" * 64), TARGET, 0)
        changed = product(self.root, "base", "tick", {"ticks_per_second": 1})
        with self.assertRaises(DataError):
            compare(changed, ext, TARGET, 0)

    def test_modified_profile_with_valid_zip_crc(self):
        path, pin = self.extension()
        with ZipFile(path) as source:
            manifest = source.read("knowledge.json")
            profile = source.read(FILE)
        with ZipFile(path, "w") as archive:
            archive.writestr("knowledge.json", manifest)
            archive.writestr(FILE, profile + b" ")
        with self.assertRaises(DataError):
            compare(self.base, (path, pin), TARGET, 0)

    def test_identity_and_support(self):
        for options in ({"owner": "other"}, {"id": "alias"}):
            with self.assertRaises(DataError):
                compare(self.base, self.extension(**options), TARGET, 0)
        with self.assertRaises(UnsupportedOperation):
            compare(self.base, self.extension(version="next"), TARGET, 0)
        with self.assertRaises(DataError):
            compare(self.base, self.extension(), TARGET, False)
