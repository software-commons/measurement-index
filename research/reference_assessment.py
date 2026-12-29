"""Bind the independent reference reviews to candidate 2. No publication authority."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from commons_engine import digest, encode
from . import candidate_inputs, identities, reference_conditions, reference_replay
from .ledger import ROOT, rows
from .projection_review import pinned

BRANCHES = "f0ecfafd2418688ea11c913e16c542121feb5e641f5e5f5b5e2b105c2518ab25"
DESIGNS = "d63464e27c5c1d553ba1e4162b3d991df02a2665a45ebdbd37bc7344c8e920fa"
FILES = {
    "reference-reexecution.json": "4cd872b71239fa50a7ab67ccb8acb11c1bc4443cb3f7c0340f59e22704ceaa5f",
    "reference-reexecution.py": "6862dfa157af13167beb80939212b0ed777ca21cd44cb8d882ef1ee44d3ceba6",
    "reference-reexecution.md": "3cbf8169d1be0c733786bcce5f36f96981e53d090a7fd4d214548e44f930add1",
    "reference-science.md": "55cc7f09c0f5a19204990af02967fffa25287661e4fee80b40cb3c480a682c00",
    "reference-science.psv": "8869bce710a19eef16c7adc0d05a95f717366fd33dc4fea85a6423dbdd814f80",
}


def reproduce(packet):
    for name, pin in FILES.items():
        if digest((ROOT / name).read_bytes()) != pin:
            raise ValueError("different independent review " + name)
    raw = encode(packet)
    if digest(raw) != candidate_inputs.REFERENCES:
        raise ValueError("different reference requests or results")
    questions = {key: {k: row[k] for k in ("reference", "definition", "request")}
                 for key, row in packet["cases"].items()}
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        script = "reference-reexecution.py"
        (tmp / script).write_bytes((ROOT / script).read_bytes())
        (tmp / "reference-packet.json").write_bytes(raw)
        (tmp / "reference-questions.json").write_text(
            json.dumps(questions, sort_keys=True, separators=(",", ":")), encoding="ascii")
        subprocess.run([sys.executable, "-B", str(tmp / script)], cwd=ROOT.parent,
                       stdout=subprocess.PIPE, check=True, timeout=120)
        result = pinned(tmp / "reference-reexecution.json", FILES["reference-reexecution.json"])
    if (result["packet"] != candidate_inputs.REFERENCES or result["discrepancies"] != ["d6"]
            or result["cases"].keys() != packet["cases"].keys() or not result["byte_replay"]):
        raise ValueError("unresolved replay")
    return result


def join(inputs, branches):
    if digest(encode(inputs)) != identities.INPUTS or digest(encode(branches)) != BRANCHES:
        raise ValueError("different assessment basis")
    entries = identities.verify(inputs, identities.inventory())
    packet = reference_replay.replay()
    independent = reproduce(packet)
    designs = reference_conditions.rules()
    if digest(encode(designs)) != DESIGNS:
        raise ValueError("changed strict design")
    decisions = {}
    for row in rows(ROOT, "reference-science.psv", "reference claim revision decision reason"):
        key = row["reference"], row["claim"], row["revision"]
        if key in decisions or row["decision"] not in ("accept", "narrow"):
            raise ValueError("duplicate or unresolved use")
        decisions[key] = row
    references = {}
    counts = Counter()
    for name, definition in packet["candidates"].items():
        slot = "ref/" + name
        entry = entries[slot]
        uses = {}
        for item in definition["evidence"]:
            claim = item["claim"]
            path = f"sces/records/claim/{claim['id']}--{claim['revision']}.json"
            expected = dict(reference=slot, definition=definition["sha256"], use=item["use"])
            if (path in uses or claim["sha256"] != inputs["records"][path]
                    or independent["files"][path] != claim["sha256"]
                    or inputs["claims"][path]["uses"].count(expected) != 1):
                raise ValueError("different reference premise " + path)
            decision = decisions.pop((name, claim["id"], str(claim["revision"])))
            counts[decision["decision"]] += 1
            uses[path] = dict(**decision, sha256=claim["sha256"], original=item["use"],
                              disposition=inputs["claims"][path]["disposition"])
        if sorted(uses) != sorted(entry["claims"]):
            raise ValueError("incomplete premise review")
        operations = {}
        for op in definition["operations"]:
            key = "op/" + op
            review = branches["operations"][key]
            operations[key] = dict(id=entries[key]["id"], review=digest(encode(review)),
                                   restrictions={k: v for k, v in branches["omitted_roles"].items()
                                                 if branches["controls"][k]["operation"] == key})
        cases = {k: independent["cases"][k] for k, case in packet["cases"].items()
                 if case["reference"] == name}
        references[slot] = dict(id=entry["id"], lead=entry["lead"], revision=definition["revision"],
                                definition=definition["sha256"], uses=uses, operations=operations,
                                cases=cases, design=designs[name])
    if decisions or counts != {"accept": 17, "narrow": 20} or sum(
            len(row["cases"]) for row in references.values()) != 38:
        raise ValueError("incomplete reference assessment")
    return dict(scope="pre-seal-reference-review", inputs=identities.INPUTS, branches=BRANCHES,
                packet=candidate_inputs.REFERENCES, reviews=FILES.copy(), designs=DESIGNS,
                decisions=dict(counts), references=references, discrepancies=independent["discrepancies"],
                selection=None, approval=None)


if __name__ == "__main__":
    policy, branch_file = map(Path, sys.argv[1:])
    sys.stdout.buffer.write(encode(join(candidate_inputs.report(policy), pinned(branch_file, BRANCHES))))
