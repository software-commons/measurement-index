"""Bind supplied assessments to actual receipts. Never infer scientific outcomes."""

from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re


def encode(item):
    return (json.dumps(item, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def key(row):
    return {field: row[field] for field in ("kind", "id", "revision")}


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch("[a-z][a-z0-9]*(?:-[a-z0-9]+)*", value):
        raise ValueError("invalid identifier")
    return value


def path(ref):
    if type(ref["revision"]) is not int or ref["revision"] <= 0:
        raise ValueError("invalid revision")
    return Path("sces/records", identifier(ref["kind"]),
                f"{identifier(ref['id'])}--{ref['revision']}.json")


def read(root, ref):
    raw = (root / path(ref)).read_bytes()
    item = json.loads(raw)
    if key(item) != ref:
        raise ValueError("identity mismatch")
    return item, sha256(raw).hexdigest()


def check_artifact(root, artifact):
    parts = artifact["path"].split("/")
    if (parts[:2] != ["sces", "artifacts"] or len(parts) < 3 or
            any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", p) for p in parts)):
        raise ValueError("invalid artifact path")
    target = root.joinpath(*parts)
    if target.resolve() != target.absolute():
        raise ValueError("artifact changed")
    raw = target.read_bytes()
    if sha256(raw).hexdigest() != artifact["sha256"]:
        raise ValueError("artifact changed")
    return raw


def require_premise_scope(claim, premise):
    """Check dimension inheritance before sending a proposed derivation to review."""
    mismatch = sorted(k for k, v in premise["scope"].items() if claim["scope"].get(k) != v)
    if mismatch:
        raise ValueError("inapplicable premise " + premise["id"] + " dimensions " + ", ".join(mismatch))


def require_separate_runs(research, review):
    """Preflight a pair before writing. The pinned SCES validator remains authoritative."""
    if (research["phase"], review["phase"]) != ("research", "independent-review"):
        raise ValueError("wrong assessment order")
    first, second = research["run"], review["run"]
    times = [datetime.fromisoformat(run[key]) for run in (first, second)
             for key in ("started", "completed")]
    if any(t.utcoffset() is None for t in times) or times != sorted(times):
        raise ValueError("unverified or overlapping assessment times")
    if (first["execution"] == second["execution"] or research["id"] == review["id"] or
            {r["capture"] for r in research["receipts"]} & {r["capture"] for r in review["receipts"]}):
        raise ValueError("reused assessment execution, trace or receipt")


def assemble(root, packet):
    """Bind each assessment to an inspected source or a pinned premise."""
    run = packet["run"]
    if set(run) != {"execution", "agent", "model", "harness", "started", "completed"}:
        raise ValueError("incomplete execution metadata")
    receipts = {}
    for item in packet["receipts"]:
        fields = {"execution", "event", "capture", "source", "locator", "retrieved_at"}
        if set(item) not in (fields, fields | {"sha256"}):
            raise ValueError("unexpected receipt fields")
        if item["event"] != "direct-inspection" or item["execution"] != run["execution"]:
            raise ValueError("execution mismatch")
        if not run["started"] <= item["retrieved_at"] <= run["completed"]:
            raise ValueError("outside execution")
        source, _ = read(root, item["source"])
        if source["kind"] != "source" or source["locator"] != item["locator"]:
            raise ValueError("source mismatch")
        expected = source.get("captured_sha256", source.get("artifact", {}).get("sha256"))
        if expected and item.get("sha256") != expected:
            raise ValueError("source digest changed")
        if item["capture"] in receipts:
            raise ValueError("duplicate receipt")
        receipts[item["capture"]] = item
    trace = Path("sces/artifacts/inspections", identifier(packet["id"]) + ".jsonl")
    data = b"".join((json.dumps(r, sort_keys=True) + "\n").encode() for r in receipts.values())
    files = {trace: data}
    used = set()
    for decision in packet["decisions"]:
        if packet["phase"] == "independent-review" and not decision.get("challenge"):
            raise ValueError("independent challenge required")
        claim, fingerprint = read(root, decision["claim"])
        if claim["kind"] != "claim" or fingerprint != decision["claim_sha256"]:
            raise ValueError("claim bytes changed")
        if claim["category"] == "derived":
            check_artifact(root, claim["method"])
            if packet["phase"] == "independent-review":
                check_artifact(root, decision["reproduction"]["artifact"])
        acquisitions, assessments = [], []
        premises = set()
        for assessment in decision["assessments"]:
            binding, _ = read(root, assessment["dependency"])
            if binding["kind"] != "dependency" or binding["claim"] != key(claim):
                raise ValueError("wrong dependency")
            if binding["basis"]["kind"] == "claim":
                premise, pin = read(root, binding["basis"])
                if (claim["category"] != "derived" or binding["relation"] != "premise"
                        or "capture" in assessment or assessment.get("premise_sha256") != pin
                        or key(premise) == key(claim) or pin in premises):
                    raise ValueError("invalid premise binding")
                if packet["phase"] == "research" and decision["conclusion"] == "supported":
                    require_premise_scope(claim, premise)
                premises.add(pin)
                assessments.append({k: v for k, v in assessment.items() if k != "premise_sha256"})
                continue
            receipt = receipts[assessment["capture"]]
            if binding["basis"] != receipt["source"]:
                raise ValueError("wrong source")
            if (packet["phase"] == "research" and decision["conclusion"] == "supported"
                    and binding["relation"] in ("support", "corroboration")):
                source, _ = read(root, binding["basis"])
                require_premise_scope(claim, source)
            used.add(receipt["capture"])
            acquisitions.append(dict(dependency=key(binding), **{
                k: v for k, v in receipt.items() if k not in ("execution", "event")}))
            assessments.append({k: v for k, v in assessment.items() if k != "capture"})
        if claim["category"] == "derived" and not premises:
            raise ValueError("derived claim needs a premise")
        record = dict(decision, kind="verification", phase=packet["phase"],
                      assessments=assessments, acquisitions=acquisitions,
                      run=dict(run, trace={"path": trace.as_posix(),
                                           "sha256": sha256(data).hexdigest()}))
        if path(record) in files:
            raise ValueError("duplicate verification")
        files[path(record)] = encode(record)
    if not receipts or set(receipts) != used:
        raise ValueError("receipt coverage")
    return files


def write_new(root, files):
    for name in files:
        if (root / name).exists():
            raise FileExistsError(name)
    for name, raw in files.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as out:
            out.write(raw)
