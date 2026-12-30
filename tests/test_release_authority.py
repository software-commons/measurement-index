"""Independent receipt expectations on a synthetic document and artificial authority only."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from commons_engine import DataError, Engine, digest, encode, package_bytes, parse
from consumer import release_authority as host
from measurement import recorded
from research.admission_example import Clock, stamp
from research.common_example import example
from research.release.distribution import archive


def fixture(status="supported", *, altered=False):
    doc = example()
    doc["evidence"]["fixture"]["status"] = status
    doc["attachments"] = {"support.json": digest(b"{}")}
    document = digest(encode(doc))
    product = package_bytes(doc, {"support.json": b"{}"})
    if altered:
        product = archive({"knowledge.json": encode(doc), "support.json": b"[]"})
    files = {"foundation.zip": product, "library.zip": b"fixture",
             "cases.json": b"[]", "routing.json": b"{}"}
    prefix = "sces/releases/test/"
    selected = {"sces/publication.json": digest(b"{}"), prefix + "claims.json": digest(b"[]")}
    report = encode(dict(source_commit=doc["source"], repository="test/owner", policy_sha256="7"*64,
                         dataset=doc["dataset"], dataset_version=doc["edition"], release="test",
                         selection_sha256=digest(b"{}"), artifacts=[dict(path=prefix + "claims.json",
                                                                       sha256=digest(b"[]"))]))
    selected[prefix + "qualification.json"] = digest(report)
    info = dict(source=doc["source"], tracked_blobs="d"*64, approval=None)
    manifest = encode(dict(info, document=document, files={k: digest(v) for k, v in files.items()},
                           selection=selected))
    files.update({"candidate.json": manifest, "selection/qualification.json": report,
                  "selection/publication.json": b"{}", "selection/claims.json": b"[]"})
    files["inventory.json"] = encode(dict(info, document=document, stage="distribution",
        files={k: digest(v) for k, v in files.items()}, manifest=digest(manifest), report=digest(report)))
    data = archive(files)
    proof = encode(dict(info, candidate="c"*40, distribution=digest(data), report=digest(report),
                        distribution_manifest=digest(manifest)))
    return doc, data, proof


class Release(unittest.TestCase):
    def setUp(self):
        for module in (host, recorded, "commons_engine.package"):
            if isinstance(module, str):
                self.enterContext(patch(module + ".datetime", Clock))
            else:
                self.enterContext(patch.object(module, "datetime", Clock))
        self.enterContext(patch.object(Clock, "instant", stamp("10:30:00")))
        self.prepare()

    def prepare(self, status="supported"):
        self.doc, self.data, self.proof = fixture(status)
        self.release = host.inspect_release(self.data, self.proof, distribution_pin=digest(self.data),
                                            event_pin=digest(self.proof))
        self.inputs = {k: k.encode() for k in ("domain", "adapter", "build", "dependencies",
                                                "interpretation", "installation")}
        window = {"from": stamp("10:00:00"), "until": stamp("11:00:00")}
        self.fields = dict(status="approved", engine="1.1.1", dataset=self.doc["dataset"],
            edition=self.doc["edition"], document=digest(encode(self.doc)), policy="7"*64,
            report=parse(self.proof)["report"], review=digest(b"independent"),
            evidence=digest(encode(self.doc["evidence"])), **window)
        self.raw = encode(self.fields)
        self.entry = dict(status="approved", scope=host.scope(self.release, **self.inputs),
                          review=digest(b"independent"), receipt=digest(self.raw), replay_at=None, **window)

    def check(self, raw=None, **changes):
        return host.admit(self.release, self.raw if raw is None else raw,
                          **(dict(evidence=self.inputs, review=b"independent", trusted=(self.entry,)) | changes))

    def open_product(self, approval):
        with TemporaryDirectory() as tmp:
            file = Path(tmp) / "product.zip"
            file.write_bytes(package_bytes(self.doc, {"support.json": b"{}"}))
            return Engine.open(file, approval=approval, sha256=self.release["document"])

    def test_real_engine_checks_artificial_document(self):
        self.assertEqual(self.open_product(self.check()).run("read", id="b")["status"], "qualified")
        self.prepare("provisional")
        self.assertEqual(self.open_product(self.check()).run("read", id="b")["status"], "unqualified")

    def test_boundaries_and_delivery(self):
        for moment in ("10:00:00", "10:59:59"):
            Clock.instant = stamp(moment)
            self.check()
        for moment in ("09:59:59", "11:00:00"):
            Clock.instant = stamp(moment)
            with self.assertRaises(DataError):
                self.check()
        Clock.instant = stamp("10:30:00")
        self.check()
        for delta in ({"until": Clock.instant}, {"status": "withdrawn"}, {"from": stamp("10:50:00")}):
            with self.assertRaises(DataError):
                self.check(trusted=(self.entry | delta,))
        for trust in ((), (self.entry, self.entry | {"status": "denied"})):
            with self.assertRaises(DataError):
                self.check(trusted=trust)
        short = self.entry | {"until": stamp("10:31:00")}
        engine = self.open_product(self.check(trusted=(short,)))
        Clock.instant = short["until"]
        with self.assertRaisesRegex(DataError, "decision interval"):
            engine.run("read", id="b")

    def test_inner_attachment_drift(self):
        _, data, proof = fixture(altered=True)
        with self.assertRaises(DataError):
            host.inspect_release(data, proof, distribution_pin=digest(data), event_pin=digest(proof))

    def test_replay_only(self):
        at = Clock.instant
        history = (self.entry | dict(replay_at=at),)
        approval = self.check(trusted=history, replay_at=at)
        self.assertEqual(self.open_product(approval).run("read", id="b")["status"], "historical")
        for opts in (dict(trusted=history), dict(replay_at=at),
                     dict(trusted=history, replay_at=stamp("10:00:00"))):
            with self.assertRaises(DataError):
                self.check(**opts)
        for bad in (stamp("11:00:00"), "2026-02-30T10:00:00Z", stamp("10:00:00.1"),
                    "2026-01-01T10:00:00+00:00"):
            with self.assertRaises(DataError):
                self.check(trusted=(self.entry | dict(replay_at=bad),), replay_at=bad)

    def test_refresh_during_delivery(self):
        raw = encode(dict(id="b"))
        def read(states):
            states = iter(states)
            return recorded.read("read", raw, purpose="inventory", refresh=lambda: next(states))
        def state(authority, decision=None):
            approval = None if not authority else self.check(trusted=authority)
            return (self.open_product(approval), "5"*64, recorded.RECORDED, decision,
                    digest(decision) if decision else None)
        pending = read([state((self.entry,))])
        self.assertIsNone(pending["result"])
        decision = encode(dict(profile=recorded.PROFILE, scope=pending["start"]["scope_sha256"],
            decision="approved", review=dict(id="test/science", revision=1, sha256="4"*64),
            **{"from": stamp("10:00:00"), "until": stamp("11:00:00")}))
        first = state((self.entry,), decision)
        self.assertEqual(read([first, state((self.entry,), decision)])["admission"], "qualified")
        late = read([first, state((), decision)])
        self.assertEqual(late["end"]["reason"], "no-receipt")
        self.assertIsNone(late["result"])

    def test_raw_and_repinned_receipts(self):
        with self.assertRaises(DataError):
            self.check(self.raw + b" ")
        wrong = [encode(self.fields | {k: "f"*64}) for k in self.fields]
        wrong += [encode(self.fields | {"until": stamp(t)}) for t in ("10:00:00", "09:59:59")]
        wrong += [encode(self.fields | dict(extra=True)), encode(self.fields | dict(engine=1)),
                  encode(self.fields | dict(review="x")), b'{"engine":"1.1.1",' + self.raw[1:], b"{}"]
        for raw in wrong:
            with self.assertRaises(DataError):
                self.check(raw, trusted=(self.entry | dict(receipt=digest(raw)),))

    def test_external_scope(self):
        for key in self.inputs:
            with self.assertRaises(DataError):
                self.check(evidence=self.inputs | {key: b"different"})
        with self.assertRaises(DataError):
            self.check(review=b"other")
        changed = encode(parse(self.proof) | dict(candidate="f"*40))
        with self.assertRaises(DataError):
            host.inspect_release(self.data, changed, distribution_pin=digest(self.data),
                                 event_pin=digest(self.proof))
        self.release = host.inspect_release(self.data, changed, distribution_pin=digest(self.data),
                                            event_pin=digest(changed))
        with self.assertRaises(DataError):
            self.check()
