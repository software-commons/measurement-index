"""Offline replay from retained, independently audited rehearsal logs only."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from commons_engine import encode
from research import active_traces, integrated_shadow as integrated, selection_projection as projection
from research.check_eligibility import require_editions
from research.selection_lab import REPORT, SELECTION, SOURCE, digest, require
from research.shadow_graph import inventory

REPORT_PIN = "578c4c8aac01ffea96389d0979bab239ead976609ee0f6f3bd5c09c5370ba0df"
SELECTION_PIN = "8adec3e81fa0a04c92ae0eee25d783f5285fa1dc2e10a9b78bc8107000ff1672"
ZIP_PIN = "348c9bfebee735af7484ffadbde22a403321c29f0e71adb852321c21c2bccb4b"
TRACE_PIN = "e3c72357fdcee6f4aa56f0850f908d6f714afafe7dd317fd539a140272608888"
ORACLE = "c3b19c7c18498e1e5a8529bca0f3313b9780f4fff4fb7a765bee12f5ddc874a3"


def restore(result):
    result["eligible"] = list(map(tuple, result["eligible"]))
    for row in result["editions"]:
        row["claim"] = tuple(row["claim"])
        row["discovery_only"] = list(map(tuple, row["discovery_only"]))
        for ref in row["sources"]:
            ref["source"] = tuple(ref["source"])
    return result


def replay(result, selected, policy):
    require(result["ok"] and len(result["builds"]) == 2 and result["builds"][0] == result["builds"][1],
            "no successful pair of builds")
    build = result["builds"][0]
    require(build["selection"] == SELECTION_PIN and build["outputs"][REPORT] == REPORT_PIN,
            "different selection or report")
    keys = [(c["kind"], c["id"], c["revision"]) for c in build["claims"]]
    require_editions(result["editions"], keys)
    artifacts, error = integrated.build(result)
    require(error is None and {k: digest(v) for k, v in artifacts.items()} == integrated.OUTPUTS,
            "inspection replay drift")
    claims = projection.verify(selected, artifacts["resolution"], REPORT_PIN)
    require(encode(claims) == encode(build["claims"]), "different claim population")
    artifacts["active"], _ = projection.project(artifacts["candidate"], claims)
    with TemporaryDirectory() as tmp:
        original, package = (Path(tmp) / name for name in ("prior.zip", "selected.zip"))
        original.write_bytes(artifacts["candidate"])
        package.write_bytes(artifacts["active"])
        artifacts["traces"] = encode(active_traces.check(selected, policy, original, package,
                                                         REPORT_PIN, ZIP_PIN))
    require(digest(artifacts["traces"]) == TRACE_PIN, "changed active trace")
    return artifacts


def run(selected, policy, logs, destination):
    destination.mkdir()
    checker = Path(__file__).with_name("oracle.py")
    require(digest(checker.read_bytes()) == ORACLE, "different independent oracle")
    receipt = subprocess.check_output([sys.executable, "-I", "-B", str(checker), str(selected), str(logs)])
    require(digest(checker.read_bytes()) == ORACLE, "oracle drift")
    (destination / "oracle.json").write_bytes(receipt)
    observed = json.loads(receipt)
    manifest = inventory(selected)
    require(manifest[SELECTION] == SELECTION_PIN and manifest[REPORT] == REPORT_PIN, "input drift")
    times = {}
    baseline = None
    for mode in ("cold", "warm"):
        raw = (logs / (mode + ".json")).read_bytes()
        require(digest(raw) == observed[mode]["raw"], "different log")
        pair = json.loads(raw)
        require(pair["inputs"] == manifest and pair["context"]["base"] == SOURCE
                and pair["context"]["selection"] == SELECTION_PIN, "wrong context")
        for key in ("result", "alternate"):
            start = perf_counter_ns()
            outputs = replay(restore(pair[key]), selected, policy)
            times[mode + "/" + key] = perf_counter_ns() - start
            if baseline is None:
                baseline = outputs
            require(outputs == baseline and inventory(selected) == manifest, "replay mismatch")
    for name, raw in baseline.items():
        (destination / name).write_bytes(raw)
    return dict(outputs={name: digest(raw) for name, raw in baseline.items()}, elapsed_ns=times,
                selection=SELECTION_PIN, approval=None, oracle=ORACLE, observation=digest(receipt),
                replay=digest(Path(__file__).read_bytes()), logs=observed)


if __name__ == "__main__":
    selected, policy, logs, destination = (Path(s).resolve() for s in sys.argv[1:])
    result = run(selected, policy, logs, destination)
    (destination / "complete.json").write_bytes(encode(result))
    print(digest(encode(result)))
