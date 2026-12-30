"""Trace reconstruction and counterfactuals on a pinned fourth projection."""

from copy import deepcopy
from pathlib import Path
import sys

from commons_engine import Engine, digest, encode, parse, read_package

from measurement import recorded
from .. import common_challenges, projection_review as prior
from ..selection_lab import require
from .combined_projection import MAP, cases, lab, op

ARCHIVE = "a11770666fc6f1f15dbf25e25d6d7c7f2bc34d00801afa8d091a030bb9190d87"
DOCUMENT = "193a77eb28c8aec7dd0461bbf7d5ae2c52659a26b9d427a0f3538a6438167648"
EXCLUDED = {"aggregate-allocation", "predicate-conjunction", "predicate-conjunction-input",
            "sensitivity-units"}


def authority(doc, case, key, state):
    copy = deepcopy(doc)
    copy["evidence"][key]["status"] = state
    name = case["operation"]
    result = Engine(copy).run(name, **case["inputs"])
    pin = digest(encode(copy))
    expected = "conflicting" if state == "conflicting" else "unresolved"
    require(result["identity"]["sha256"] == pin and result["value"] is None
            and result["status"] == expected and result["trace"][0]["evidence"][key]
            == copy["evidence"][key], "unjustified answer " + name + "/" + state)
    return dict(document=pin, evidence=key, state=state, response=result)


def trace(engine, doc, corpus, oracles, installation):
    runs, challenges, changes, guards = [], {}, {}, {}
    lost = {key for row in oracles for key in row["evidence"] if key not in doc["evidence"]}
    require(lost == EXCLUDED, "unexpected evidence loss or reinstatement")
    for case, oracle in zip(corpus, oracles, strict=True):
        name = case["operation"]
        rule = doc["rules"]["operations"][name]
        keys = [MAP if k == op.POLICY else k for k in oracle["evidence"]]
        require(MAP in keys and len(set(keys)) == len(keys), "missing or repeated structural trace")
        mapped = dict(oracle, evidence=[k for k in keys if k not in EXCLUDED])
        runs.append(prior.replay(engine, doc, case, mapped))
        if case["case"] != "positive":
            continue
        for branch in ("malformed", "unsupported", "missing", "counterexample", "external"):
            if branch == "external" and name != "direct":
                continue
            challenges[name + "/" + branch] = common_challenges.trial(doc, case, branch)
        for key in (MAP, "authority-" + rule["kind"]):
            for state in ("conflicting", "withdrawn", "insufficient"):
                changes["/".join((name, key, state))] = authority(doc, case, key, state)
        for basis in (recorded.RECORDED, "allocation-choice", "prerequisite-choice", "routing-choice"):
            report = recorded.read(name, encode(case["inputs"]), purpose="inventory",
                                   refresh=lambda: (engine, installation, basis, None, None))
            reason = "no-receipt" if basis == recorded.RECORDED else "unestablished-or-discretionary-basis"
            require(report["result"] is None and report["start"]["reason"] == reason, "guard failure")
            guards[name + "/" + basis] = report
    require((len(runs), len(challenges), len(changes), len(guards)) == (28, 29, 42, 28),
            "incomplete controls")
    return dict(runs=runs, challenges=challenges, changes=changes, guards=guards)


def check(folder, archive=ARCHIVE, document=DOCUMENT):
    package = folder / "foundation.zip"
    require(digest(package.read_bytes()) == archive, "archive substitution")
    engine, _ = Engine.open_product(package, sha256=document)
    doc = read_package(package)
    corpus = cases((lab.REPO / "research/third-cases.json").read_bytes(), archive == ARCHIVE)
    require(corpus == (folder / "cases.json").read_bytes(), "case substitution")
    oracle = prior.pinned(lab.REPO / "research/trace-expected.json", prior.TRACES)
    library = digest((folder / "library.zip").read_bytes())
    require(library == "2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772",
            "wrong library")
    host = digest(Path(recorded.__file__).read_bytes())
    installation = digest(encode(dict(library=library, host=host)))
    report = trace(engine, doc, parse(corpus), oracle, installation)
    require(digest(encode(doc)) == document and digest(package.read_bytes()) == archive, "archive drift")
    return dict(report, document=document, archive=archive, cases=digest(corpus), library=library, host=host,
                original_oracle=prior.TRACES, authority=None)


if __name__ == "__main__":
    folder, target = map(Path, sys.argv[1:])
    data = encode(check(folder))
    with target.open("xb") as output:
        output.write(data)
    print(digest(data))
