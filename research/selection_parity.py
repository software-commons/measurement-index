"""Compare the two read-only registry paths on one externally pinned active selection."""
import json
from pathlib import Path
import sys
from .shadow import DECISIONS, Session, fingerprint


def run(root, policy, base, pin, destination, *, inspection=None):
    if destination.resolve().is_relative_to(root.resolve()):
        raise ValueError("external logs required")
    destination.mkdir()
    session = Session(investigations=True, selection_pin=pin, inspection=inspection)
    baseline = None
    for mode in ("cold", "warm"):
        pair = session.compare(root, policy, base)
        data = json.dumps(pair, sort_keys=True, separators=(",", ":")).encode()
        (destination / (mode + ".json")).write_bytes(data)
        result = dict(pair["result"])
        if not result["ok"]:
            raise ValueError(result["error"])
        result.pop("time")
        trace = pair["shadow"]
        decisions = trace["investigations"]
        if not result["history"] or trace.get("batch") != len(result["history"]):
            raise ValueError("history not exercised")
        identity = pair["context"], pair["inputs"], result
        if mode == "cold":
            if trace["witnesses"] or decisions["reused"] or set(decisions["rebuilt"]) != DECISIONS.keys():
                raise ValueError("incomplete cold control")
            baseline = identity
        elif (identity != baseline or not pair["exercised"] or decisions["rebuilt"]
              or decisions["reused"].keys() != DECISIONS.keys()
              or len(trace["witnesses"]) != len(result["inputs"])
              or any(row["action"] != "reuse" for row in trace["calls"])):
            raise ValueError("incomplete warm control")
        print(mode, fingerprint(data), len(result["inputs"]), len(decisions["reused"]),
              pair["full"]["ns"], trace["ns"], flush=True)


if __name__ == "__main__":
    root, policy, base, pin, logs = sys.argv[1:]
    run(Path(root), Path(policy), base, pin, Path(logs))
