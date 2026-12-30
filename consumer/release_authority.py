"""Host-side checks for an independently approved distribution. Never issue a receipt."""

from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from commons_engine import Approval, DataError, Engine, VERSION, digest, encode, parse, read_package


def require(ok, reason):
    if not ok:
        raise DataError(reason)


def instant(text):
    require(type(text) is str and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", text),
            "expected UTC seconds")
    try:
        return datetime.fromisoformat(text)
    except ValueError as error:
        raise DataError("invalid instant") from error


def inspect_release(distribution, event, *, distribution_pin, event_pin):
    """Start with separately authenticated immutable bytes. This grants no authority."""
    require(type(distribution) is bytes and type(event) is bytes and digest(distribution) == distribution_pin
            and digest(event) == event_pin, "untrusted release inputs")
    proof = parse(event)
    require(proof["distribution"] == distribution_pin and proof["approval"] is None
            and proof["candidate"] != proof["source"], "different event")
    with ZipFile(BytesIO(distribution)) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), "ambiguous distribution")
        index = parse(archive.read("inventory.json"))
        require(index["files"] == {k: digest(archive.read(k)) for k in names if k != "inventory.json"},
                "different distribution inventory")
        manifest = parse(archive.read("candidate.json"))
        report = parse(archive.read("selection/qualification.json"))
        files = index["files"]
        require(index["stage"] == "distribution" and index["approval"] is manifest["approval"] is None
                and files["candidate.json"] == index["manifest"] == proof["distribution_manifest"]
                and index["tracked_blobs"] == manifest["tracked_blobs"] == proof["tracked_blobs"]
                and manifest["source"] == index["source"] == report["source_commit"] == proof["source"]
                and files["selection/qualification.json"] == index["report"] == proof["report"]
                and files["selection/publication.json"] == report["selection_sha256"]
                and report["artifacts"] == [dict(path="sces/releases/" + report["release"] + "/claims.json",
                                                sha256=files["selection/claims.json"])],
                "different selection")
        expected = {"foundation.zip", "library.zip", "cases.json", "routing.json"}
        require(manifest["files"] == {k: files[k] for k in expected}, "different product")
        prefix = "sces/releases/" + report["release"] + "/"
        require(manifest["selection"] == {
            "sces/publication.json": files["selection/publication.json"],
            prefix + "claims.json": files["selection/claims.json"],
            prefix + "qualification.json": proof["report"]}, "different selected payload")
        with TemporaryDirectory() as tmp:
            product = Path(tmp) / "foundation.zip"
            product.write_bytes(archive.read("foundation.zip"))
            doc = read_package(product)
            Engine(doc, sha256=index["document"])
    require(digest(encode(doc)) == index["document"] == manifest["document"]
            and doc["source"] == proof["source"] and doc["dataset"] == report["dataset"]
            and doc["edition"] == report["dataset_version"], "different document")
    return dict(owner=report["repository"], source=proof["source"], candidate=proof["candidate"],
                distribution=distribution_pin, event=event_pin, report=proof["report"],
                policy=report["policy_sha256"], engine=VERSION, dataset=doc["dataset"],
                edition=doc["edition"], document=index["document"], evidence=digest(encode(doc["evidence"])),
                foundation=files["foundation.zip"], library=files["library.zip"])


def scope(release, *, domain, adapter, build, dependencies, interpretation, installation):
    """The host authenticates the external evidence and the observed installation."""
    records = dict(domain=domain, adapter=adapter, build=build, dependencies=dependencies,
                   interpretation=interpretation, installation=installation)
    require(all(type(data) is bytes and data for data in records.values()), "missing scope evidence")
    return digest(encode(dict(release=release, evidence={k: digest(v) for k, v in records.items()})))


class _BoundApproval(Approval):
    """Keep the independent decision's narrower interval on subsequent Engine checks."""

    def __init__(self, raw, decision, replay_at):
        self.window = instant(decision["from"]), instant(decision["until"])
        self.historical = None if replay_at is None else instant(replay_at)
        super().__init__(raw, expected_sha256=decision["receipt"], replay_at=replay_at)

    def check_time(self):
        super().check_time()
        at = self.historical or datetime.now(timezone.utc)
        require(self.window[0] <= at < self.window[1], "outside decision interval")


def admit(release, receipt, *, evidence, review, trusted, replay_at=None):
    """Check one fresh independently supplied trust-list projection, never package metadata."""
    require(type(trusted) is tuple and len(trusted) == 1, "missing or conflicting authority")
    decision, = trusted
    require(type(decision) is dict and set(decision) ==
            {"status", "receipt", "review", "scope", "from", "until", "replay_at"}
            and decision["status"] == "approved" and decision["replay_at"] == replay_at,
            "wrong authority or mode")
    require(type(review) is bytes and review and digest(review) == decision["review"]
            and scope(release, **evidence) == decision["scope"], "different review or release scope")
    require(type(receipt) is bytes, "expected raw receipt")
    approval = _BoundApproval(receipt, decision, replay_at)
    fields = parse(receipt)
    require(all(fields[key] == release[key] for key in
                ("engine", "dataset", "edition", "document", "evidence", "report", "policy"))
            and fields["review"] == decision["review"], "different receipt binding")
    approval.check_time()
    return approval


if __name__ == "__main__":
    import sys

    directory, dist, proof, source, candidate, report, policy = sys.argv[1:]
    root = Path(directory)
    release = inspect_release((root / "distribution.zip").read_bytes(), (root / "event.json").read_bytes(),
                              distribution_pin=dist, event_pin=proof)
    require((release["owner"], release["dataset"], release["edition"], release["source"],
             release["candidate"], release["report"], release["policy"]) ==
            ("software-commons/measurement-index", "measurement-index", "1.0.0", source,
             candidate, report, policy), "different first edition")
    print("release inputs", digest(encode(release)), "host", digest(Path(__file__).read_bytes()),
          "no approval")
