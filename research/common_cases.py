"""Development requests for each common interpretation branch."""

from commons_engine import digest, encode
from .common_example import example

REQUESTS = {
    "read": (dict(id="a"), dict(id="duration")),
    "find": (dict(query="TIME"), dict(query="*")),
    "fields": (dict(left="a", right="c"), dict(left="a", right="d")),
    "direct": (dict(id="b"), dict(id="d")),
    "closure": (dict(id="d"), dict(id="a")),
    "select": (dict(minimum=2), dict(minimum=3)),
    "check": (dict(id="a", minimum=2), dict(id="d", minimum=2)),
}


def cases():
    for operation, (positive, adverse) in REQUESTS.items():
        for branch in ("supported", "counterexample", "missing", "malformed",
                       "unsupported", "unauthorized", "conflict"):
            doc = example()
            args = dict(positive)
            rule = doc["rules"]["operations"][operation]
            kind = rule["kind"]
            if branch == "counterexample":
                args = dict(adverse)
                if kind == "traverse":
                    rule["relation"] = "remote"
                    doc["records"][0]["links"].append(dict(
                        id="a", relation="remote", evidence=["fixture"],
                        external=dict(dataset="external", edition="1.0.0", digest="a"*64)))
                elif kind == "dependencies":
                    doc["records"][-1]["links"].append(
                        dict(id="d", relation="needs", evidence=["fixture"]))
            elif branch == "malformed":
                args["extraneous"] = True
            elif branch == "unsupported":
                rule["kind"] = "unfamiliar"
                doc["requires"] = sorted(r["kind"] for r in doc["rules"]["operations"].values())
            elif branch in {"missing", "unauthorized", "conflict"}:
                doc["evidence"]["fixture"]["status"] = {
                    "missing": "insufficient", "unauthorized": "withdrawn", "conflict": "conflicting"
                }[branch]
            doc["source"] = digest(encode(doc["records"]))
            yield f"op/{kind}/{branch}", dict(document=doc, operation=operation, arguments=args)
