"""Pre-seal common branch decisions for candidate 2. No authorization."""
from copy import deepcopy
from pathlib import Path
import sys

from commons_engine import digest, encode

from .ledger import BRANCHES, ROOT, rows
from .projection_review import DOCUMENT, pinned

REVIEW = ("common-science.md", "common-science.psv", "projection-adverse.md",
          "common_challenges.py", "common_assessment.py")
COMMON = "db56fa4f5bff1fbc64a7d12c96b33a65a7f70bcc9a0309664e0de1e0dec47059"
REPLAY = "916c7e456029cc98f61ea52efc609987500c8ad1c8a8052a945f93bb416379d7"
ADVERSE = "92613f5db9255d8bb7053f40ba1269d043fd15c33265ff0d1074f1033de278b2"
THRESHOLD = {"lte": [{"input": "minimum"}, {"field": "revision"}]}
CONJUNCTION = {"predicate-conjunction", "predicate-conjunction-input", "guard-decisive"}


def thresholds(common, doc):
    for name in ("select", "check"):
        rule = doc["rules"]["operations"][name]
        if (rule["expression"] != THRESHOLD or rule["inputs"] != {"minimum": "integer"}
                or doc["schema"]["fields"]["revision"] != "integer"):
            raise ValueError("different predicate")
    for case in common["raw"]["controls"].values():
        version = case["request"]["document"]
        ops = version["rules"]["operations"]
        if (ops["select"]["expression"] != THRESHOLD or
                ops["check"]["expression"] != {"all": [THRESHOLD, {"field": "shared"}]} or
                version["schema"]["fields"]["revision"] != "integer" or
                any(ops[n]["inputs"] != {"minimum": "integer"} for n in ("select", "check"))):
            raise ValueError("different control premise")


def observations(key, name, branch, projection, adverse):
    if branch == "supported":
        calls = [r for r in projection["runs"] if r["case"]["operation"] == name]
        if len(calls) != 4:
            raise ValueError("missing baseline")
    elif branch in ("conflict", "unauthorized"):
        state = "conflicting" if branch == "conflict" else "withdrawn"
        calls = [projection["counterfactuals"][name][state]]
    else:
        calls = [adverse["runs"][key]]
    return [digest(encode(r)) for r in calls]


def assess(common, projection, adverse, doc):
    for report, pin in ((common, COMMON), (projection, REPLAY), (adverse, ADVERSE), (doc, DOCUMENT)):
        if digest(encode(report)) != pin:
            raise ValueError("changed review basis")
    thresholds(common, doc)
    decisions = {}
    for review in rows(ROOT, "common-science.psv", "control decision reason"):
        key = review["control"]
        _, kind, branch = key.split("/")
        slot = "op/" + kind
        binding = projection["bindings"][slot]
        name = binding["projection"]
        if (key in decisions or branch not in {*BRANCHES, "conflict"} or
                review["decision"] != ("narrow" if key == "op/rule/supported" else "accept")):
            raise ValueError("unresolved control " + key)
        source = common["dossiers"][slot]["cases"][branch]
        if (source["control"] != key or source["receipt"] != digest(encode(common["raw"]["controls"][key]))
                or doc["rules"]["operations"][name]["kind"] != kind):
            raise ValueError("unexpected operation " + key)
        roles = deepcopy(source["proposed"])
        controls = roles["controlling"]
        # The candidate rule checks only an inclusive revision threshold.
        if kind == "rule":
            controls[:] = [c for c in controls if c not in CONJUNCTION]
        if key == "op/filter/supported":
            controls.remove("authority-gaps")  # Complete projection with no missing revisions.
        extra = None
        if key == "op/traverse/counterexample":
            # Preserve both tests. The first cannot reach execution.
            extra = dict(operation="op/dependencies", controlling="authority-dependencies",
                         receipt=digest(encode(adverse["runs"][key])), response=[])
            key_for_call = "op/traverse/external"
        else:
            key_for_call = key
        if any(k not in binding["labels"] for group in roles.values() for k in group):
            raise ValueError("unbound role " + key)
        decisions[key] = dict(control=review, synthetic=source["receipt"], record=binding["record"],
                              projection=name, roles=roles, coupled_rejection=extra,
                              observations=observations(key_for_call, name, branch, projection, adverse))
    if decisions.keys() != common["raw"]["controls"].keys():
        raise ValueError("incomplete decisions")
    return dict(scope="candidate-2-common-branch-research", document=DOCUMENT, common=COMMON,
                projection=REPLAY, adverse=ADVERSE, decisions=decisions, approval=None,
                review={n: digest((ROOT / n).read_bytes()) for n in REVIEW})


if __name__ == "__main__":
    from zipfile import ZipFile
    from commons_engine import parse
    from .projection_review import ARCHIVE
    archive, packet, projection, adverse = map(Path, sys.argv[1:])
    if digest(archive.read_bytes()) != ARCHIVE:
        raise ValueError("changed candidate")
    with ZipFile(archive) as z:
        doc = parse(z.read("knowledge.json"))
    report = assess(pinned(packet, COMMON), pinned(projection, REPLAY), pinned(adverse, ADVERSE), doc)
    sys.stdout.buffer.write(encode(report))
