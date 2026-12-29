"""Resolve candidate 2 uses individually before constructing a successor."""
from collections import Counter, defaultdict
from pathlib import Path
import sys

from commons_engine import digest, encode
from . import branch_decisions, foundation, identities, reference_assessment
from .projection_review import pinned
from .review_basis import ReviewBasis

REFERENCES = "edbd620e691bf7f6e1a832adde110fc2e024e411719f557e29ba9d9c24158e46"
ORACLE = "ff4fb7a89d01050a90d0bfafc1dfbad5af87d40ec6da4c593887e62ea46127b9"
EDITS = {
    "08": [("Use sensitivity-units for the distinction\nbetween group assignment and individual inference.",
            "Specify the target separately from the assignment unit.\n"
            "For a finite illustration assign treatment by group. One group has\n"
            "one member with value 0 and another has three members each with\n"
            "value 1. The equally weighted group means average to (0+1)/2 = 1/2.\n"
            "The member mean is (0+1+1+1)/4 = 3/4. Assignment by group alone\n"
            "cannot choose the target. Neither average establishes a treatment\n"
            "effect here. Require an independent justification for inference.")],
    "I": [("All seven direct links", "All six retained direct links"),
          ("Use sensitivity-units for the level of\ninference under group assignment.",
           "Declare the target of inference separately.\n"
           "The two-group example in [08](08.md) changes the target averaging\n"
           "unit without changing the assignment partition.")],
}


def revised_texts():
    docs = foundation.documents()
    output = {}
    for slot, edits in EDITS.items():
        source = docs["research/decisions/" + slot + ".md"]
        revised = source
        for original, replacement in edits:
            if revised.count(original) != 1:
                raise ValueError("different subject wording")
            revised = revised.replace(original, replacement)
        if "sensitivity-units" in revised:
            raise ValueError("unresolved original citation")
        output[slot] = dict(original=digest(source.encode()), proposed=digest(revised.encode()),
                            text=revised, review_required=True)
    return output


def decisions(branches, families):
    controls = {}
    if families.keys() != branch_decisions.PINS.keys():
        raise ValueError("incomplete family set")
    for family, report in families.items():
        if digest(encode(report)) != branch_decisions.PINS[family]:
            raise ValueError("different family decision " + family)
        for key, review in report["decisions"].items():
            decision = branches["controls"][key]
            if (key in controls or decision["family"] != family or
                    decision["assessment"] != digest(encode(review))):
                raise ValueError("different control decision " + key)
            note = review["control"] if family == "common" else review
            controls[key] = dict(**decision, reason=note["reason"], roles=review["roles"],
                                 coupled_rejection=review.get("coupled_rejection"))
    if controls.keys() != branches["controls"].keys():
        raise ValueError("incomplete control coverage")
    return controls


def restrict(binding, label, path, inputs, branches, references, controls):
    if "control" in binding:
        key, role = binding["control"], binding["role"]
        control = controls[key]
        if any(binding[k] != control[k] for k in ("operation", "branch")):
            raise ValueError("control mismatch")
        binding["assessment"] = control["assessment"]
        removal = branches["omitted_roles"].get(key, {}).get(label)
        if removal:
            if removal["original"] != role or label in control["roles"][role]:
                raise ValueError("inconsistent removal")
            return removal["limit"]
        if control["roles"][role].count(label) != 1:
            raise ValueError("unreviewed role")
    elif "operation" in binding:
        if (label, binding["operation"], binding["role"]) != (
                "predicate-conjunction-input", "op/rule", "opening"):
            raise ValueError("unexpected opening")
        return "synthetic-conjunction-only"
    elif "reference" in binding:
        review = references["references"][binding["reference"]]["uses"][path]
        if (review["original"], review["sha256"]) != (binding["use"], inputs["records"][path]):
            raise ValueError("different reference use")
        binding.update(decision=review["decision"], reason=review["reason"])
        if review["decision"] == "narrow":
            binding["use"] = review["reason"]
    elif label == "sensitivity-units":
        if binding["subject"] not in EDITS:
            raise ValueError("unresolved citation")
        return "withheld-original-unavailable"
    return None


def resolve(inputs, branches, references, families):
    if (digest(encode(inputs)) != identities.INPUTS or
            digest(encode(branches)) != reference_assessment.BRANCHES or
            digest(encode(references)) != REFERENCES):
        raise ValueError("different resolution basis")
    entries = identities.verify(inputs, identities.inventory())
    controls = decisions(branches, families)
    retained, withheld, labels = {}, [], {}
    grouped = defaultdict(set)
    total = Counter()
    for path, claim in sorted(inputs["claims"].items()):
        label, rev = Path(path).stem.rsplit("--", 1)
        labels[path] = dict(kind="claim", id=label, revision=int(rev))
        active = []
        for index, use in enumerate(claim["uses"]):
            slot = use.get("subject") or use.get("operation") or use["reference"]
            if path not in entries[slot]["claims"]:
                raise ValueError("wrong allocation")
            binding = dict(use, original_index=index)
            exclude = restrict(binding, label, path, inputs, branches, references, controls)
            if exclude:
                withheld.append(dict(path=path, limit=exclude, **binding))
                total["withheld"] += 1
            else:
                active.append(binding)
                grouped[slot].add(path)
                total["retained"] += 1
                if binding.get("decision") == "narrow":
                    total["narrowed"] += 1
        if active:
            retained[path] = dict(claim, uses=active)
    dropped = {p: inputs["records"][p] for p in labels.keys() - retained.keys()}
    slots = {s: sorted(paths) for s, paths in grouped.items()}
    if (digest(encode(slots)) != ORACLE or len(dropped) != 4 or
            slots.keys() != entries.keys() - {identities.SPEC} or
            total != {"withheld": 35, "retained": 2359, "narrowed": 20}):
        raise ValueError("unresolved uses or empty record")
    basis = ReviewBasis()
    closure = basis.collect(labels[p] for p in retained)
    records = {p: row["sha256"] for p, row in closure.items()}
    if ({p for p in records if p.startswith("sces/records/claim/")} != retained.keys()
            or any(inputs["records"].get(p) != sha for p, sha in records.items())):
        raise ValueError("unreviewed or lost prerequisite")
    artifacts = basis.artifacts(closure)
    for p, row in artifacts.items():
        original = inputs["artifacts"][p]
        if (row["sha256"] != original["sha256"] or row["size"] != original["size"]
                or row["owners"] != [o for o in original["owners"] if o in records]):
            raise ValueError("different artifact or owner")
    return dict(scope="successor-proposal", inputs=identities.INPUTS, references=REFERENCES,
                branches=reference_assessment.BRANCHES, revisions=revised_texts(),
                claims=retained, records=records, artifacts=artifacts, controls=controls,
                withheld=withheld, dropped=dropped, counts=dict(total),
                slots=slots, selection=None, approval=None)


def report(folder):
    return resolve(pinned(folder / "candidate-inputs.json", identities.INPUTS),
                   pinned(folder / "branch-decisions.json", reference_assessment.BRANCHES),
                   pinned(folder / "reference-assessment.json", REFERENCES),
                   {k: pinned(folder / (k + "-assessment.json"), v)
                    for k, v in branch_decisions.PINS.items()})


if __name__ == "__main__":
    folder, = map(Path, sys.argv[1:])
    sys.stdout.buffer.write(encode(report(folder)))
