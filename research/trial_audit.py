"""Recheck an isolated trial stream without trusting its own pass flags."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tarfile

from .decision_basis import DECISIONS
from .ledger import ROOT, build, rows
from .packet import encode
from .shadow_trials import BASE, EARLY, MANIFEST, edits
from .shadow_graph import graph
from .check_eligibility import BUNDLE, VALIDATOR

FROZEN = "806c9eed085ac5f64b68528ead9c064bb8647baff4d4df5d9d5dbec1008cc5d5"
PREFIX = ["registry", "history-and-publication", "eligible", "edition-screen", "coverage",
          "decision-basis"]


def check_inventory(spec, report, obligations, history):
    clean = report["result"]
    name = spec["id"]
    checks = PREFIX + ["investigation/" + key for key in DECISIONS]
    if name in ("add", "rename", "cycle", "dangling", "record", "malformed"):
        checks = checks[:1]
    elif name == "history":
        checks = checks[:2]
    elif name in ("delete", "edge", "expired"):
        checks = checks[:3]
    elif name in ("related", "scope", "denominator", "inverse", "compound"):
        first = dict(related="02", scope="19", denominator="06", inverse="01", compound="19")[name]
        checks = checks[:checks.index("investigation/" + first)+1]
    require(clean["checks"] == checks, "wrong check sequence")
    if "history-and-publication" in checks:
        names = history[report["context"]["base"]]
        if name == "history":
            names = names[:names.index("sces/records/source/jcgm-200-2012--1.json")+1]
        require(clean["history"] == [[p, report["inputs"][p]] for p in names], "history mismatch")
    if name == "expired":
        require(clean["time"] == "2030-01-01T00:00:00+00:00", "expiry not exercised")
    paths = sorted(p for p in report["inputs"] if p.startswith("sces/records/") and p.endswith(".json"))
    schema = [["adoption", "sces/adoption.json"]] + [[p.split("/")[2], p] for p in paths]
    if name in ("rename", "malformed"):
        last = "relocated" if name == "rename" else "finite-center"
        schema = schema[:paths.index(f"sces/records/claim/{last}--1.json")+2]
    elif "eligible" in checks:
        schema *= 2
    require(clean["schema"] == schema, "incomplete schema checks")
    if "coverage" in checks:
        candidates = [k for k, d in clean["evidence"]["dispositions"]
                      if k[0] == "claim" and d["evidence"] == "supported"
                      and d["verification"] == "independently-reviewed"]
        require(candidates and candidates == clean["eligible"] ==
                [item["claim"] for item in clean["editions"]], "edition coverage")
        require(clean["coverage"].keys() == obligations.keys(), "incomplete coverage")
        for key, expected in obligations.items():
            observed = clean["coverage"][key]
            require(all(observed[k] == v for k, v in expected.items()), "changed obligation")
        actual = [k.split("/")[1] for k in checks if k.startswith("investigation/")]
        require(report["full"]["investigations"]["rebuilt"] == actual, "clean rebuild missing")
        require(set(clean["snapshots"]) == set(actual), "snapshot prefix")
        if clean["ok"]:
            require(report["snapshot_graph"] == graph(report["inputs"], clean["coverage"],
                                                      report["context"]), "incorrect graph")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                       allow_nan=False) + "\n").encode()


def digest(data):
    return sha256(data).hexdigest()


def committed(candidate):
    """Read a Git snapshot without trusting a report directory or extracting paths."""
    raw = subprocess.check_output(["git", "-C", str(ROOT.parent), "archive", "--format=tar", candidate])
    result = {}
    with tarfile.open(fileobj=BytesIO(raw), mode="r:") as archive:
        for item in archive:
            require(item.isdir() or item.isfile(), "unexpected committed file type")
            name = item.name + ("/" if item.isdir() else "")
            require(name not in result, "duplicate archive entry")
            result[name] = "directory" if item.isdir() else digest(archive.extractfile(item).read())
    return result


def expected_edits(spec, original):
    # Restrict the transform to the pinned implementation and unchanged source inputs.
    class Reader:
        def __truediv__(self, path):
            source = ROOT.parent / path
            require(original.get(path) == digest(source.read_bytes()), "source drift " + path)
            return source

    data = edits(spec["edits"].split(), Reader())
    return {k: digest(v) if v is not None else None for k, v in data.items()}


def certificates(graph):
    # Reconstruct in reviewed decision order, independently of JSON key order.
    require(graph.keys() == DECISIONS.keys(), "graph coverage")
    result = {}
    for subject, (_, pin) in DECISIONS.items():
        node = graph[subject]
        require(node["expected"] == pin, "decision identity")
        parents = {p: result[p] for p in node["parents"]}
        result[subject] = digest(encode(dict(node=node, parents=parents)))
    return result


def audit_pair(report, previous, spec):
    clean, trial = report["result"], report["alternate"]
    raw = canonical(clean)
    require(raw == canonical(trial) and digest(raw) == report["sha256"], "different result bytes")
    require(not report["full"]["witnesses"], "memoized official schema check")
    require(not report["full"].get("investigations", {}).get("reused"), "memoized official snapshot")
    inputs, context = report["inputs"], report["context"]
    for field in ("files", "inputs"):
        for path, checksum in clean.get(field, {}).items():
            require(inputs.get(path) == checksum, "unbound input " + path)
    for path, checksum in clean.get("history", []):
        require(inputs.get(path) == checksum, "unbound historical read")
    trace = report["shadow"]
    records = trace["witnesses"]
    runs = trace.get("investigations", {})
    hits = runs.get("reused", {})
    if spec["hits"] != "-":
        require(len(hits) == int(spec["hits"]), "unexpected reuse count")
    if previous is None or previous["context"] != context:
        require(not hits and not records, "unseeded reuse")
    else:
        before = previous["result"]
        for name, checksum in records.items():
            require(before["inputs"][name] == inputs[name] == checksum, "changed schema input")
        if hits:
            signed = certificates(previous["snapshot_graph"])
            for name, witness in hits.items():
                require(witness == signed[name], "changed certificate")
                old = before["snapshots"][name]
                require(encode(old) == encode(clean["snapshots"][name]), "changed snapshot")
                for group in ("files", "records"):
                    for path, checksum in old[group].items():
                        require(inputs[path] == checksum, "changed snapshot input")
                for path, artifact in old["artifacts"].items():
                    require(inputs[path] == artifact["sha256"], "changed snapshot artifact")
    if clean["ok"]:
        nodes = report["snapshot_graph"]
        certificates(nodes)
        require(clean["snapshots"].keys() == nodes.keys(), "snapshot inventory")
        require(clean["decisions"].keys() == clean["coverage"].keys(), "missing obligations")
        require(set(runs["rebuilt"]) == nodes.keys() - hits.keys(), "incomplete rebuild")
        require(not (set(runs["rebuilt"]) & hits.keys()), "rebuild overlap")
        for name, snapshot in clean["snapshots"].items():
            require(digest(encode(snapshot)) == DECISIONS[name][1], "unverified snapshot")
        if spec["id"] == "warm":
            require(records == clean["inputs"] and trace.get("batch") == len(clean["history"]) > 0,
                    "incomplete warm control")
        if spec["mode"] in ("cache", "missing"):
            require(runs.get("fallback") and not hits, "missing fallback")
        if spec["mode"] == "edge":
            require(set(runs["rebuilt"]) == {"02", "D", "L"}, "incorrect transitive invalidation")
    return dict(outcome="pass" if clean["ok"] else clean["error"][1].split(":")[0],
                semantic=digest(raw), schemas=len(records), snapshots=len(hits),
                checks=clean["checks"], error=clean.get("error"),
                full_ns=report["full"]["ns"], trial_ns=trace["ns"])


def audit_stop(report, mode):
    if mode in ("stale", "omission"):
        details = report["details"]
        clean, trial = details["full"], details["shadow"]
        require(canonical(clean) != canonical(trial), "undetected fault")
        if mode == "stale":
            require(not clean["ok"] and trial["ok"] and
                    clean["checks"][-1] == "investigation/02", "wrong stale control")
            expected = dict(clean, ok=True)
            del expected["error"]
        else:
            expected = dict(clean, snapshots=clean["snapshots"].copy())
            del expected["snapshots"]["02"]
        require(canonical(expected) == canonical(trial), "unexpected fault")
        return dict(outcome="divergence", clean=digest(canonical(clean)), trial=digest(canonical(trial)))
    guard = {
        "selection": dict(error="active selection outside shadow scope, run full validation"),
        "policy": dict(error="unexpected SCES validator"),
        "interrupt": {},
        "reader": dict(details="restart with the current reader before comparing"),
        "disabled": dict(details="disabled after mismatch, use full validation"),
    }
    require(mode in guard and report == guard[mode], "unidentified stop")
    return dict(outcome=mode)


WARM = "6ef5d7c444d7f277b153107683f3deee48b0d6d2e325c28614fc602b4e857e85"


def warm_prefix(spec):
    name = spec["id"].removesuffix("-compound")
    if spec["id"] == "related-compound":
        name = "denominator"
    return dict(spec, id=name)


def warm_witnesses(seed, report, name):
    baseline = seed["result"]["inputs"]
    expected = {k: v for k, v in report["result"]["inputs"].items() if baseline.get(k) == v}
    require(expected and expected == report["shadow"]["witnesses"], "incomplete warm schema prefix")
    hits = report["shadow"].get("investigations", {}).get("reused", {})
    counts = dict(warm=37, scope=28, denominator=1, assignment=37, query=37, related=4)
    counts["missing-edge"] = 34
    require(len(hits) == counts.get(name, 0), "unexpected snapshot count")
    observed = report["result"].get("snapshots", {})
    rebuilt = report["shadow"].get("investigations", {}).get("rebuilt", [])
    require(hits.keys() <= observed.keys() and
            rebuilt == [k for k in DECISIONS if k in observed and k not in hits],
            "incomplete warm rebuild prefix")


def audit_blind(details, seed, obligations, history):
    clean, trial = details["full"], details["shadow"]
    require(not clean["ok"] and clean["error"] == ["ValueError", "changed investigation inputs"]
            and trial["ok"] and "error" not in trial, "wrong blind fault")
    require(clean["time"] == trial["time"], "different fault clocks")
    check_inventory(dict(id="related"), dict(result=clean, inputs=details["inputs"],
                    context=details["context"], full=details["full_trace"]), obligations, history)
    require(not details["full_trace"]["witnesses"] and
            not details["full_trace"]["investigations"]["reused"], "unclean fault reference")
    require(trial == dict(seed["result"], time=clean["time"]), "unexpected stale result")
    require(details["trace"]["investigations"]["reused"] == certificates(seed["snapshot_graph"]),
            "missing stale witnesses")
    require(details["trace"]["witnesses"] == details["expected"] == seed["result"]["inputs"],
            "missing schema witnesses")
    return dict(outcome="divergence", clean=digest(canonical(clean)), trial=digest(canonical(trial)))


def audit(stream, candidate, *, warm=False):
    path = "warm-trials.psv" if warm else MANIFEST
    manifest = digest((ROOT / path).read_bytes())
    specs = list(rows(ROOT, path, "id edits mode expected hits"))
    require((manifest, len(specs)) == ((WARM, 38) if warm else (FROZEN, 43)), "changed trial manifest")
    require(len(candidate) == 40 and all(c in "0123456789abcdef" for c in candidate), "candidate")
    previous = None
    original = committed(candidate)
    readers = {p.split("/")[1]: v for p, v in original.items()
               if p.startswith("research/") and p.count("/") == 1 and p.endswith(".py")}
    obligations = build()
    history = {base: sorted(k for k in committed(base) if not k.endswith("/")
                            and k.startswith(("sces/records/", "sces/artifacts/",
                                              "sces/releases/", "sces/advisories/")))
               for base in (BASE, EARLY)}
    machine = None
    files = ["shadow_trials.py", path, "decision_basis.py", "packet.py"]
    if warm:
        files.append("warm_trials.py")
    for file in files:
        require(original["research/" + file] == digest((ROOT / file).read_bytes()), "tool drift")
    summary = {}
    log = sha256()
    last = []
    for spec in specs:
        line = stream.readline()
        require(line.endswith(b"\n"), "incomplete trial")
        log.update(line)
        row = json.loads(line)
        name = spec["id"]
        require(row["spec"] == spec and name not in summary, "wrong case or order")
        require(row["candidate"] == candidate and row["manifest"] == manifest, "identity mismatch")
        require(row["changes"] == expected_edits(spec, original), "unverified edits")
        require(row["previous"] == last, "wrong predecessor")
        last = sorted(row["changes"])
        base = EARLY if spec["mode"] == "early" else BASE
        require(row["base"] == base, "wrong history")
        report = row["report"]
        criteria = {"outcome", "reset", "reuse"}
        if spec["mode"] in ("cache", "missing"):
            criteria.add("fallback")
        if spec["mode"] == "edge":
            criteria.add("dirty")
        if name == "warm":
            criteria.add("schemas")
        if warm:
            criteria = {"outcome", "reset"}
            if name != "seed" and "result" in report:
                criteria.add("warm")
            if name == "blind":
                criteria.add("detected")
        require(row["criteria"].keys() == criteria, "incomplete criteria")
        context = report.get("context", report.get("details", {}))
        if isinstance(context, dict) and "context" in context:
            context = context["context"]
        if "result" in report or spec["mode"] in ("stale", "omission", "blind"):
            require(context["policy"] == BUNDLE and context["validator"] == VALIDATOR
                    and context["reader"] == readers and context["base"] == base, "context drift")
            identity = {k: v for k, v in context.items() if k != "base"}
            if machine is None:
                machine = identity
            require(machine == identity, "environment drift")
            expected = original.copy()
            for path, pin in row["changes"].items():
                if pin is None:
                    del expected[path]
                else:
                    expected[path] = pin
            retained = report if "result" in report else report["details"]
            require(expected == retained["inputs"], "unexpected input changes")
        if "result" in report:
            check_inventory(warm_prefix(spec) if warm else spec, report, obligations, history)
            item = audit_pair(report, previous, spec)
            if warm and name != "seed":
                warm_witnesses(previous, report, warm_prefix(spec)["id"])
            else:
                previous = report if item["outcome"] == "pass" else None
        elif warm and name == "blind":
            item = audit_blind(report["details"], previous, obligations, history)
        else:
            item = audit_stop(report, spec["mode"])
            if not warm:
                previous = None
        require(item["outcome"] == spec["expected"] == row["outcome"], "wrong outcome " + name)
        require(row["criteria"] and all(v is True for v in row["criteria"].values()), "failed trial " + name)
        summary[name] = item
    require(not stream.read(1), "extra trials")
    return dict(log=log.hexdigest(), candidate=candidate, manifest=manifest, cases=summary,
                status="preselection experiment only")


if __name__ == "__main__":
    if len(sys.argv) != 3 and not (len(sys.argv) == 4 and sys.argv[3] == "--warm"):
        raise SystemExit("supply the exact JSONL file and expected candidate commit [--warm]")
    with Path(sys.argv[1]).open("rb") as stream:
        sys.stdout.buffer.write(encode(audit(stream, sys.argv[2], warm=len(sys.argv) == 4)))
