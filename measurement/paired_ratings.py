"""Conditional exact agreement and ordering for a complete two-rater roster."""

from fractions import Fraction
from itertools import combinations

from commons_engine import UnsupportedOperation, digest, encode, parse

from .exact import render
from .expression import fields, name, require
from .judgment import _ratings, _rubric
from .method import check_ref, consistent_pins

PROFILE = "measurement/paired-ratings/1"
SCOPE = ("roster", "design", "uncertainty")


def summarize(raw, expected_digest, rubric_bytes):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected ratings digest")
    require(type(doc) is dict and "profile" in doc, "", "missing profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown paired ratings profile")
    fields(doc, ("profile", "rows", "rubric", *SCOPE), "")
    rubric, ranks = _rubric(rubric_bytes, doc["rubric"])
    refs = [v for k, v in rubric.items() if k != "anchors" and type(v) is dict]
    for key in SCOPE:
        check_ref(doc[key], "/" + key)
        refs.append(doc[key])
    rows = doc["rows"]
    require(type(rows) is list and rows, "/rows", "expected a nonempty roster")
    if len(rows) > 256:
        raise UnsupportedOperation("/rows: roster bound")
    seen, hashes, gaps, mismatch, pairs = set(), set(), {}, {}, []
    panel = None
    for i, row in enumerate(rows):
        path = f"/rows/{i}"
        require(type(row) is dict and row.get("rubric") == doc["rubric"], path,
                "expected one pinned rubric")
        read = _ratings(row, rubric, path)
        raters = row["panel"]
        require(len(raters) == 2 and len({r["sha256"] for r in raters.values()}) == 2,
                path, "expected two distinct rater pins")
        if panel is None:
            panel = raters
        require(panel == raters, path, "changed rater panel")
        obs = read["observation"]
        require(obs["id"] not in seen and obs["sha256"] not in hashes, path,
                "duplicate or aliased observation")
        seen.add(obs["id"])
        hashes.add(obs["sha256"])
        refs.extend([obs, row["administration"], row["population"], *raters.values()])
        if read["mismatches"]:
            mismatch[path] = read["mismatches"]
        if read["gaps"]:
            gaps[path] = read["gaps"]
        else:
            pairs.append(tuple(ranks[read["ratings"][r]] for r in sorted(panel)))
    consistent_pins(refs)
    report = dict(request=pin, authority="conditional", evidence_status="unverified",
                  raters=sorted(panel), planned=len(rows), complete=len(pairs),
                  gaps=gaps, mismatches=mismatch)
    if mismatch or gaps:
        return dict(report, status="incompatible-scope" if mismatch else "incomplete")
    n = len(pairs)
    if "equality" in rubric["operations"]:
        equal = sum(a == b for a, b in pairs)
        report["agreement"] = dict(equal=equal, total=n, fraction=render(Fraction(equal, n)))
    if "order" in rubric["operations"]:
        counts = dict(concordant=0, discordant=0, first_only_tied=0,
                      second_only_tied=0, both_tied=0)
        for (a, b), (c, d) in combinations(pairs, 2):
            if a == c:
                group = "both_tied" if b == d else "first_only_tied"
            elif b == d:
                group = "second_only_tied"
            else:
                group = "concordant" if (a < c) == (b < d) else "discordant"
            counts[group] += 1
        strict = counts["concordant"] + counts["discordant"]
        report["ordering"] = dict(**counts, total=n*(n-1)//2, strict=strict,
                                  fraction=render(Fraction(counts["concordant"], strict))
                                  if strict else None,
                                  status="defined" if strict else "undefined")
    return dict(report, status="conditional")
