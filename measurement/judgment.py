"""Anchored single-item judgments. Do not infer scale distance or construct validity."""

from commons_engine import UnsupportedOperation, digest, encode, parse

from .expression import STATES, fields, name, pointer, require
from .method import check_ref, consistent_pins
from .scales import labels, recoding

PROFILE = "measurement/judgment/1"
RUBRIC = "measurement/rubric/1"


def _rubric(raw, pin):
    doc = parse(raw)
    require(digest(encode(doc)) == pin, "", "unexpected rubric digest")
    require(type(doc) is dict and "profile" in doc, "", "missing rubric profile")
    if name(doc["profile"], "/profile") != RUBRIC:
        raise UnsupportedOperation("/profile: unknown rubric profile")
    refs = ("manual", "instructions", "training", "monitoring", "construct",
            "population", "validity", "administration", "scoring")
    fields(doc, ("profile", "language", "use", "scale", "categories", "anchors",
                 "resolution", "operations", *refs), "")
    for k in refs:
        check_ref(doc[k], "/" + k)
    name(doc["language"], "/language")
    name(doc["use"], "/use")
    if name(doc["scale"], "/scale") not in ("nominal", "ordinal"):
        raise UnsupportedOperation("/scale: unknown rubric family")
    if name(doc["resolution"], "/resolution") != "unanimous":
        raise UnsupportedOperation("/resolution: unsupported resolution procedure")
    order = labels(doc["categories"], "/categories")
    fields(doc["anchors"], order, "/anchors")
    for k in order:
        name(doc["anchors"][k], pointer("/anchors", k))
    ops = labels(doc["operations"], "/operations")
    require(set(ops) <= {"order", "equality"}, "/operations", "invalid permission")
    require(doc["scale"] == "ordinal" or "order" not in ops,
            "/operations", "unordered categories")
    return doc, order


def _ratings(row, rubric, path):
    fields(row, ("rubric", "observation", "administration", "population", "panel", "ratings"), path)
    for k in ("observation", "administration", "population"):
        check_ref(row[k], pointer(path, k))
    panel = row["panel"]
    require(type(panel) is dict and panel, path, "expected rater roster")
    if len(panel) > 4096:
        raise UnsupportedOperation(f"{path}: rater count")
    for key in sorted(panel):
        check_ref(panel[key], pointer(path, name(key, path)))
        require(panel[key]["id"] == key, path, "rater identity mismatch")
    ratings = row["ratings"]
    require(type(ratings) is dict and ratings.keys() <= panel.keys(), path, "unlisted rater")
    observed, gaps = {}, {}
    for key in sorted(panel):
        if key not in ratings:
            gaps[key] = dict(status="unobserved", reason="missing response")
            continue
        result = ratings[key]
        if type(result) is str:
            require(result in rubric["anchors"], path, "undeclared category")
            observed[key] = result
        else:
            fields(result, ("status", "reason"), path)
            require(name(result["status"], path) in STATES, path, "unrecognized state")
            name(result["reason"], path)
            gaps[key] = result
    mismatches = [k for k in ("population", "administration") if row[k] != rubric[k]]
    categories = sorted(set(observed.values()))
    conflict = len(categories) > 1
    out = dict(observation=row["observation"], ratings=observed, gaps=gaps,
               conflict=conflict, mismatches=mismatches)
    if not gaps and not conflict:
        out["category"] = categories[0]
    return out


def compare(raw, expected_digest, left_bytes, right_bytes, *, mapping_bytes=None,
            supported_links=frozenset()):
    doc = parse(raw)
    pin = digest(encode(doc))
    require(pin == expected_digest, "", "unexpected judgment digest")
    require(type(doc) is dict and "profile" in doc, "", "missing judgment profile")
    if name(doc["profile"], "/profile") != PROFILE:
        raise UnsupportedOperation("/profile: unknown judgment profile")
    fields(doc, ("profile", "use", "operation", "left", "right", "link"), "")
    use, op = (name(doc[k], "/" + k) for k in ("use", "operation"))
    sides, rubrics = {}, {}
    for side, data in (("left", left_bytes), ("right", right_bytes)):
        row = doc[side]
        require(type(row) is dict and "rubric" in row, "/" + side, "missing rubric")
        rubric, positions = _rubric(data, row["rubric"])
        if side == "right":
            target_order = positions
        sides[side] = _ratings(row, rubric, "/" + side)
        rubrics[side] = rubric
    left, right = rubrics["left"], rubrics["right"]
    a, b = doc["left"], doc["right"]
    refs = [v for rubric in (left, right) for k, v in rubric.items()
            if type(v) is dict and k != "anchors"]
    for row in (a, b):
        refs.extend([row["observation"], row["population"], row["administration"],
                     *row["panel"].values()])
    if (a["observation"]["id"], a["observation"]["revision"]) == (
            b["observation"]["id"], b["observation"]["revision"]):
        require(a == b, "/right", "conflicting observation identity")
    report = dict(request=pin, operation=op, use=use, evidence_status="unverified",
                  authority="conditional", **sides)
    same = a["rubric"] == b["rubric"]
    link = doc["link"]
    require(type(link) is dict and "status" in link, "/link", "missing status")
    status = name(link["status"], "/link/status")
    if status not in ("same", "unresolved", "incompatible", "mapped"):
        raise UnsupportedOperation("/link: unknown link status")
    require((status == "same") == same, "/link", "link inconsistent with pins")
    require((mapping_bytes is not None) == (status == "mapped"), "/link", "unexpected map binding")
    if status == "same":
        fields(link, ("status",), "/link")
    elif status == "mapped":
        fields(link, ("status", "mapping", "warrant", "uncertainty"), "/link")
        check_ref(link["warrant"], "/link/warrant")
        check_ref(link["uncertainty"], "/link/uncertainty")
        refs.extend([link["warrant"], link["uncertainty"]])
        decision = recoding(mapping_bytes, link["mapping"])
        mapping = parse(mapping_bytes)
        require(mapping["scale"] == left["scale"] == right["scale"] and
                mapping["source"] == left["categories"] and mapping["target"] == right["categories"],
                "/link", "wrong recoding domain")
        require(decision["admissible"], "/link", "inadmissible recoding")
        report["mapping"] = decision
    else:
        fields(link, ("status", "reason", "evidence") if status == "incompatible"
               else ("status", "reason"), "/link")
        name(link["reason"], "/link/reason")
        if status == "incompatible":
            check_ref(link["evidence"], "/link/evidence")
            refs.append(link["evidence"])
    if status in ("mapped", "incompatible"):
        report["link_binding"] = digest(encode(dict(profile=PROFILE, left=a["rubric"],
                                                    right=b["rubric"], use=use,
                                                    operation=op, link=link)))
    consistent_pins(refs)
    require(type(supported_links) in (set, frozenset), "/links", "expected host-resolved pins")
    if op not in ("equality", "order", "mean"):
        return dict(report, outcome="unsupported-interpretation", reason="unknown operation")
    if any(op not in rubric["operations"] for rubric in (left, right)):
        return dict(report, outcome="invalid-comparison", reason="operation excluded")
    if "link_binding" in report and report["link_binding"] not in supported_links:
        return dict(report, outcome="insufficient-evidence", reason="unverified link")
    if any(r["use"] != use for r in (left, right)) or any(r["mismatches"] for r in sides.values()):
        return dict(report, outcome="insufficient-evidence", reason="outside validated scope")
    if status == "incompatible":
        return dict(report, outcome="invalid-comparison", reason=link["reason"])
    if status == "unresolved" or any("category" not in r for r in sides.values()):
        return dict(report, outcome="insufficient-evidence", reason="unresolved link or ratings")
    x, y = sides["left"]["category"], sides["right"]["category"]
    if status == "mapped":
        x = mapping["map"][x]
    relation = "equal" if x == y else "different"
    if op == "order" and x != y:
        relation = "lower" if target_order[x] < target_order[y] else "higher"
    return dict(report, outcome="valid-comparison", relation=relation)
