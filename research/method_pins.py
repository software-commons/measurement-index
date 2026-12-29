"""Build the companion premise table without modifying reviewed method bytes."""

from hashlib import sha256
import json
import sys

from .ledger import ROOT
from .packet import check_artifact, key, path, read


def table(root=ROOT.parent):
    records = root / "sces/records"
    derived = {}
    for source in sorted((records / "claim").glob("*.json")):
        record = json.loads(source.read_bytes())
        if record["category"] == "derived":
            claim = key(record)
            if source != root / path(claim):
                raise ValueError("claim path")
            check_artifact(root, record["method"])
            derived[path(claim)] = record["method"]
    header = "method|method_sha256|claim|claim_sha256|dependency|dependency_sha256|premise|premise_sha256"
    lines, covered = [], set()
    for source in sorted((records / "dependency").glob("*.json")):
        edge = json.loads(source.read_bytes())
        if edge["relation"] != "premise":
            continue
        claim = path(edge["claim"])
        if (source != root / path(key(edge)) or claim not in derived
                or edge["basis"]["kind"] != "claim"):
            raise ValueError("unexpected premise")
        method = derived[claim]
        row = [method["path"], method["sha256"]]
        for ref in (edge["claim"], key(edge), edge["basis"]):
            _, pin = read(root, ref)
            row.extend([path(ref).as_posix(), pin])
        covered.add(claim)
        lines.append("|".join(row))
    if not covered or covered != derived.keys():
        raise ValueError("missing method premise")
    return ("\n".join([header, *sorted(lines), ""])).encode()


def verify(root=ROOT.parent):
    data = table(root)
    if data != (root / "research/method-premises.psv").read_bytes():
        raise ValueError("changed method input table")
    return sha256(data).hexdigest()


if __name__ == "__main__":
    sys.stdout.buffer.write(table())
