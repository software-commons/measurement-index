"""Offline catalog, inspection and same-read attachment development controls."""

from base64 import b64decode, b64encode
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile, ZipInfo

from commons_engine import (Approval, DataError, Engine, UnsupportedOperation, digest,
                            discover, encode, package_bytes)
from measurement import product
from .limits_example import pin
from .product_example import SYSTEM, SPACE, SEMANTICS, COMPUTATIONS, example, project
from .series import replay, request_pins

OPS = dict(D="discover", C="describe", O="open_product")
REQUESTS = "e3475656ea48824b19a42fd442f8bc946cb5ab754f44d7ab3795b0b3ab45f2fd"


def fingerprint(data):
    return digest(encode(data))


def malformed_zip(raw, files):
    # Deliberately bypass the valid-package writer for negative attachment fixtures.
    out = BytesIO()
    with ZipFile(out, "w") as archive:
        for key, data in [("knowledge.json", raw), *sorted(files.items())]:
            item = ZipInfo(key, (1980, 1, 1, 0, 0, 0))
            item.create_system = 3
            item.external_attr = 0o100644 << 16
            archive.writestr(item, data, compress_type=ZIP_STORED)
    return out.getvalue()


ORACLE = "1f1ad372bab34face74f23038a47b0828f67702d6e44aef4c7ac5a6235ec64de"
OWNER = "synthetic-access"
REPLAY = "2026-01-01T00:00:00Z"
BODY = "measurement/records/" + SYSTEM + ".json"
FUTURE = "future-interpretation"


def package(label):
    profile, bodies = example(owner=OWNER)
    if label == "F":
        profile["records"][SYSTEM]["operations"]["derive"]["required"].append(pin(FUTURE))
    doc, files = project(OWNER, profile, bodies)
    doc["edition"] = "1.0.1" if label == "B" else "1.0.0"
    doc["evidence"]["fixture"]["status"] = "supported"
    if label == "X":
        doc["records"][0]["label"] = "different"
    if label == "U":
        doc["requires"].append("future")
        doc["rules"]["operations"]["future"] = dict(kind="future", explanation="Future kind",
                                                    evidence=["fixture"])
    doc["attachments"] = {key: digest(data) for key, data in files.items()}
    return doc, files


def receipt(doc):
    record = dict(status="approved", dataset=OWNER, edition=doc["edition"], document=fingerprint(doc),
                  policy="1"*64, report="2"*64, review="3"*64, engine="1.1.1",
                  until="2026-02-01T00:00:00Z", evidence=fingerprint(doc["evidence"]))
    record["from"] = "2025-12-01T00:00:00Z"
    return record


def archive(k, doc, files):
    raw = encode(doc)
    if k in ("D5", "C5"):
        raw = b'{"edition":"1.0.0",' + raw[1:]
    elif k in ("C4", "O4"):
        del files[product.FILE if k == "C4" else BODY]
    elif k == "O5":
        files[BODY] = files[BODY][:-1] + b" "
    else:
        return package_bytes(doc, files)
    return malformed_zip(raw, files)


def request(k):
    labels = {"D1": "BA", "D2": "BA", "D3": "B", "D6": "U", "D8": "AX",
              "C2": "B", "C6": "U", "C8": "X", "O2": "B", "O3": "B",
              "O6": "F", "O8": "X"}.get(k, "A")
    archives, approvals = [], {}
    for label in labels:
        doc, files = package(label)
        archives.append(b64encode(archive(k, doc, files)).decode("ascii"))
        key = fingerprint(doc)
        if (k.startswith("D") and k != "D4") or k in ("C1", "C3", "C7", "O1", "O7"):
            actual = receipt(package("B")[0] if k in ("D7", "C7", "O7") else doc)
            trusted = receipt(doc) if k == "C7" else actual
            approvals[key] = dict(record=actual, trusted=fingerprint(trusted))
    return dict(archives=archives, approvals=approvals, replay=REPLAY,
                edition="1.0.0" if k in ("D1", "D3") else None, dataset=OWNER,
                expected=None if k[0] == "D" else fingerprint(package("A")[0]) if labels == "X" else key)

def access(k, case, root, archives):
    paths = []
    for i, encoded in enumerate(archives):
        path = root / (str(i) + ".zip")
        path.write_bytes(b64decode(encoded, validate=True))
        paths.append(path)
    stage = "approval"
    try:
        approvals = {key: Approval(encode(item["record"]), expected_sha256=item["trusted"],
                                   replay_at=case["replay"])
                     for key, item in case["approvals"].items()}
        if k[0] == "D":
            stage = "discover"
            found = discover(paths, dataset=case["dataset"], approvals=approvals, edition=case["edition"])
            return dict(stage=stage, eligible={edition: engine.identity for edition, engine in found.items()})
        key = case["expected"]
        options = dict(sha256=key, approval=approvals.get(key))
        if k[0] == "C":
            stage = "open"
            engine = Engine.open(paths[0], **options)
            stage = "describe"
            catalog = engine.describe()
            result = dict(stage=stage, catalog=catalog)
            if k == "C3":
                result["host"] = "withheld" if "calculate" not in catalog["operations"] else "available"
            return result
        stage = "open_product"
        engine, files = Engine.open_product(paths[0], **options)
        result = dict(stage=stage, identity=engine.identity,
                      files={name: b64encode(data).decode("ascii") for name, data in files.items()})
        if k == "O3":
            result["host"] = "withheld" if engine.identity["approval"] is None else "review-required"
        if k == "O6":
            stage = "inspect"
            source = product.Input(paths[0], key, OWNER, (SPACE,))
            view = product.inspect([source], SYSTEM, "derive", semantics=SEMANTICS, computations=COMPUTATIONS)
            dep, = view["dependencies"]
            result["inspection"] = dict(identity=view["packages"][0]["identity"],
                                        capability=view["capability"], admission=view["admission"],
                                        missing=dep["missing"], unavailable=dep["unavailable"])
        return result
    except (DataError, UnsupportedOperation) as error:
        return dict(stage=stage, error=type(error).__name__, detail=str(error))


def execute(k, case):
    with TemporaryDirectory() as folder:
        paths = case["archives"]
        result = access(k, case, Path(folder), paths)
        if k == "D8":
            return dict(forward=result, reverse=access(k, case, Path(folder), paths[::-1]))
        return result


def identity(doc, receipt):
    approval = None
    if receipt:
        approval = dict(receipt=fingerprint(receipt), report=receipt["report"], review=receipt["review"],
                        policy=receipt["policy"], replay_at=REPLAY.replace("Z", "+00:00"))
    return dict(dataset=doc["dataset"], edition=doc["edition"], source=doc["source"],
                sha256=fingerprint(doc), engine="1.1.1", contract="software-commons/1.0",
                schema=doc["schema"]["id"], schema_edition=doc["schema"]["edition"],
                schema_sha256=fingerprint(doc["schema"]), rules_edition=doc["rules"]["edition"],
                rules_sha256=fingerprint(doc["rules"]), approval=approval)


def description(doc, who):
    return dict(who, fields=doc["schema"]["fields"], coverage=doc["coverage"], records=1,
                operations=dict(lookup=dict(kind="get", explanation="Read projected identity",
                                            inputs=dict(id="string"), output="record")))


DUPLICATE = "invalid JSON: duplicate JSON field: edition"
UNKNOWN = "unsupported capabilities: ['future']"
WRONG_RECEIPT = "approval does not cover this dataset and evidence inventory"
MISSING = "missing or undeclared ZIP members"
CHANGED = "unexpected knowledge digest"
ERRORS = {
    "D5": ("discover", DUPLICATE), "D6": ("discover", UNKNOWN), "D7": ("discover", WRONG_RECEIPT),
    "D8": ("discover", "ambiguous edition 1.0.0"),
    "C4": ("open", MISSING), "C5": ("open", DUPLICATE), "C6": ("open", UNKNOWN),
    "C7": ("approval", "untrusted release receipt"), "C8": ("open", CHANGED),
    "O4": ("open_product", MISSING), "O5": ("open_product", "attachment digest mismatch: " + BODY),
    "O7": ("open_product", WRONG_RECEIPT), "O8": ("open_product", CHANGED),
}


def boundary(k):
    if k in ERRORS:
        return ERRORS[k][0]
    return {"C3": "catalog-host", "O3": "qualification-host",
            "O6": "domain-inspection"}.get(k, OPS[k[0]])


def expected(k):
    if k in ERRORS:
        stage, detail = ERRORS[k]
        result = dict(stage=stage, error="UnsupportedOperation" if k.endswith("6") else "DataError",
                      detail=detail)
        return dict(forward=result, reverse=result) if k == "D8" else result
    if k.startswith("D"):
        eligible = {}
        for label in {"D1": "A", "D2": "AB", "D3": "", "D4": ""}[k]:
            doc, _ = package(label)
            eligible[doc["edition"]] = identity(doc, receipt(doc))
        return dict(stage="discover", eligible=eligible)
    label = {"C2": "B", "O2": "B", "O3": "B", "O6": "F"}.get(k, "A")
    doc, files = package(label)
    who = identity(doc, receipt(doc) if label == "A" else None)
    if k[0] == "C":
        result = dict(stage="describe", catalog=description(doc, who))
    else:
        result = dict(stage="open_product", identity=who,
                      files={key: b64encode(data).decode("ascii") for key, data in files.items()})
    if k in ("C3", "O3"):
        result["host"] = "withheld"
    if k == "O6":
        result["inspection"] = dict(identity=who, capability="unsupported-interpretation",
                                    admission="inspection-only", missing=[pin(FUTURE)], unavailable=[])
    return result


def matches(k, case, actual, pins=None):
    if pins is None:
        pins = request_pins("access", REQUESTS, OPS)
    return fingerprint(case) == pins[k] and encode(actual) == encode(expected(k))


def report():
    pins = request_pins("access", REQUESTS, OPS)
    cases = {k: request(k) for k in pins}
    if any(fingerprint(case) != pins[k] for k, case in cases.items()):
        raise ValueError("changed access request")
    return replay("access", ORACLE, OPS, cases.__getitem__, execute,
                  lambda k, case, actual: matches(k, case, actual, pins))
