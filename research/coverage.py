"""Map research leads to exact claim revisions without promoting any obligation."""

from hashlib import sha256
import json

from .ledger import ROOT, build, rows
from .packet import identifier, path


def search_mentions(root, inventory):
    """Locate literal queries. A mention cannot certify a search or its closure."""
    logs = []
    for path in sorted((root / "discovery").glob("*.md")):
        data = path.read_bytes()
        logs.append((path.relative_to(root).as_posix(), sha256(data).hexdigest(),
                     data.decode("utf-8").splitlines()))
    for key, row in inventory.items():
        if not key.startswith("search/"):
            continue
        prefix = "" if row["owner"] == "OpenAlex" else f"site:{row['owner']} "
        literal = "`" + prefix + row["decision"] + "`"
        row["query_mentions"] = [
            dict(path=path, sha256=digest, line=n)
            for path, digest, lines in logs
            for n, line in enumerate(lines, start=1) if literal in line
        ]


def coverage(root=ROOT):
    inventory = build(root)
    search_mentions(root, inventory)
    base = root.parent
    registry = base / "sces/records"
    latest = {}
    for file in sorted((registry / "disposition").glob("*.json")):
        entry = json.loads(file.read_bytes())
        target = entry["target"]
        if target["kind"] != "claim":
            continue
        key = target["id"], target["revision"]
        if key not in latest or entry["revision"] > latest[key]["revision"]:
            latest[key] = entry
    seen = set()
    for row in rows(root, "claim-links.psv", "claim revision obligations use"):
        key = identifier(row["claim"]), int(row["revision"])
        if key in seen:
            raise ValueError(f"duplicate link group {key}")
        seen.add(key)
        ref = {"kind": "claim", "id": key[0], "revision": key[1]}
        raw = (base / path(ref)).read_bytes()
        claim = json.loads(raw)
        if any(claim[k] != v for k, v in ref.items()):
            raise ValueError("claim identity mismatch")
        decision = latest.get(key, {})
        link = dict(ref, sha256=sha256(raw).hexdigest(), use=row["use"],
                    evidence=decision.get("evidence", "unexamined"),
                    verification=decision.get("verification", "unverified"))
        obligations = row["obligations"].split()
        if len(set(obligations)) != len(obligations) or not set(obligations) <= inventory.keys():
            raise ValueError(f"unknown or repeated obligation {key}")
        for obligation in obligations:
            inventory[obligation].setdefault("claim_links", []).append(link.copy())
    files = set((registry / "claim").glob("*.json"))
    mapped = {base / path(dict(kind="claim", id=k, revision=r)) for k, r in seen}
    if files != mapped:
        raise ValueError("unmapped claim revision")
    return inventory


if __name__ == "__main__":
    print(json.dumps(coverage(), sort_keys=True, indent=2))
