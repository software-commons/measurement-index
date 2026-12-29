"""Historical synthetic host for operation-specific scope substitution tests only."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from commons_engine import Approval, digest, encode, parse
from measurement.admission import PROFILE, admit, finish
from measurement.product import inspect
from .admission_example import grant, stamp
from .ledger import ROOT
from .limits_example import pin
from .product_example import SYSTEM, entry, example, project, write

REPLAY = stamp("10:30:00")
OWNER = "synthetic-methods"


def fingerprint(data):
    return digest(encode(data))


def reader_pin(spec):
    return dict(id=spec["operation"] + "-reader", revision=1,
                sha256=fingerprint(dict(spec=spec, files={
                    p: digest((ROOT.parent / p).read_bytes()) for p in spec["files"]})))


def package(root, spec):
    op = spec["operation"]
    profile, _ = example(owner=OWNER)
    record = entry("synthetic-method", spec)
    required = pin(op + "-meaning")
    calculation = pin(op + "-calculation")
    record["operations"] = {op: dict(required=[required], optional=[], computation=[calculation])}
    profile["records"] = {SYSTEM: record}
    doc, files = project(OWNER, profile, {SYSTEM: spec})
    doc["evidence"]["fixture"].update(status="supported", locator="research/scope_probe.py")
    source = write(root, OWNER, doc, files)
    receipt = dict(status="approved", engine="1.1.1", dataset=OWNER, edition=doc["edition"],
                   document=source.sha256, policy="1"*64, report="2"*64, review="3"*64,
                   until=stamp("12:00:00"), evidence=fingerprint(doc["evidence"]))
    receipt["from"] = stamp("09:00:00")
    approval = Approval(encode(receipt), expected_sha256=fingerprint(receipt), replay_at=REPLAY)
    return dict(inputs=[replace(source, approval=approval)], key=SYSTEM, operation=op,
                use="synthetic-" + op, installed={op: reader_pin(spec)}, replay_at=REPLAY,
                semantics={fingerprint(p) for p in (record["schema"], record["rule"], required)},
                computations={fingerprint(calculation)}), receipt


def probe(spec, request, changed, evaluate):
    """Only local test code supplies spec and evaluate. Product content never selects code."""
    with TemporaryDirectory() as folder:
        host, receipt = package(Path(folder), spec)
        view = inspect(host["inputs"], SYSTEM, spec["operation"], semantics=host["semantics"],
                       computations=host["computations"])
        args = grant(dict(host, raw=encode(request)))
        start = admit(**args)
        if start["admission"] != "historical" or start["outcome"] != "admitted":
            raise ValueError("expected historical start")
        private = evaluate(args["raw"])
        end = finish(start, **args)
        other = dict(args, raw=encode(changed))
        after = admit(**other)
        crossed = finish(start, **other)
        out = dict(start=start, end=end, after=after, crossed=crossed, replacement=changed,
                   receipt=receipt, decision=parse(args["decision"]), inspection_sha256=fingerprint(view))
        if end["admission"] == "historical" and end["outcome"] == "admitted":
            out["calculation"] = private
        return out


def verified(spec, request, changed, result):
    if result.keys() != {"start", "end", "after", "crossed", "replacement", "receipt",
                         "decision", "calculation", "inspection_sha256"}:
        return False
    start, after = result["start"], result["after"]
    if (encode(request) == encode(changed) or encode(result["replacement"]) != encode(changed)
            or encode(start) != encode(result["end"]) or encode(after) != encode(result["crossed"])
            or encode(start["inspection"]) != encode(after["inspection"])):
        return False
    receipt = result["receipt"]
    decision = result["decision"]
    expected = dict(profile=PROFILE, scope=start["scope_sha256"], decision="approved",
                    review=pin("scientific-review"), until=stamp("11:00:00"))
    expected["from"] = stamp("10:00:00")
    if encode(decision) != encode(expected):
        return False
    with TemporaryDirectory() as folder:
        _, original = package(Path(folder), spec)
    if encode(receipt) != encode(original):
        return False
    view = start["inspection"]
    if not (fingerprint(view) == result["inspection_sha256"]
            and view.get("admission") == "inspection-only" and view.get("operation") == spec["operation"]
            and view.get("capability") == "features-present" and len(view.get("dependencies", [])) == 1):
        return False
    dependency, = view["dependencies"]
    if not (dependency["id"] == SYSTEM and dependency["owner"] == OWNER
            and encode(dependency["record"]["body"]) == encode(spec)
            and dependency["declared"] is True and not dependency["missing"] and not dependency["unavailable"]):
        return False
    packages = [dict(owner=OWNER, document=receipt["document"], receipt=fingerprint(receipt))]
    for attempt, data in ((start, request), (after, changed)):
        if attempt.keys() != {"admission", "mode", "replay_at", "inputs", "decision", "inspection",
                              "scope", "scope_sha256", "evaluated_at", "issues", "outcome"}:
            return False
        scope = attempt["scope"]
        target, = scope["targets"]
        if not (attempt["inputs"] == scope["inputs"] == fingerprint(data)
                and scope["operation"] == spec["operation"] and scope["reader"] == reader_pin(spec)
                and target["entry"] == fingerprint(dependency["record"]["entry"])
                and target["body"] == fingerprint(spec) and target["document"] == receipt["document"]
                and target["id"] == scope["key"] == SYSTEM and target["owner"] == OWNER
                and scope["packages"] == packages and attempt["scope_sha256"] == fingerprint(scope)
                and attempt["decision"] == fingerprint(decision) and attempt["mode"] == "historical"
                and attempt["replay_at"] == REPLAY and attempt["evaluated_at"] == "2026-01-01T10:30:00+00:00"):
            return False
    return (decision["scope"] == start["scope_sha256"] and start["outcome"] == "admitted"
            and start["admission"] == "historical" and start["issues"] == []
            and encode(after["scope"]) == encode(dict(start["scope"], inputs=fingerprint(changed)))
            and after["outcome"] == "unauthorized" and after["admission"] == "withheld"
            and after["issues"] == [dict(reason="different-scope")]
            and "calculation" not in after and "value" not in after)
