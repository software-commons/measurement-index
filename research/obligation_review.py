"""Reconcile historical reviews with the scoped inspection bodies, without promotion."""

from collections import defaultdict
from io import BytesIO
from zipfile import ZipFile

from commons_engine import digest, encode, parse
from . import impact, ledger, scoped_review, scoped_package, reviewed_bodies


def pin(item):
    return digest(encode(item))


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def read_bodies(raw):
    check(digest(raw) == scoped_review.ARCHIVE, "different inspection archive")
    with ZipFile(BytesIO(raw)) as archive:
        index = parse(archive.read("measurement/profile.json"))
        bodies = {}
        for key in index["records"]:
            body = parse(archive.read("measurement/records/" + key + ".json"))
            check(body["selector"] not in bodies, "duplicate selector")
            bodies[body["selector"]] = body
    check(pin(bodies) == scoped_package.BODIES, "different body inventory")
    return bodies


def affected(rows, seeds):
    check(set(seeds) <= rows.keys(), "unknown impact seed")
    return sorted(k for k, v in rows.items() if k in seeds or set(v["ancestors"]).intersection(seeds))


def owners(use):
    slot = use.get("subject") or use.get("operation") or use["reference"]
    branch = use.get("branch")
    if branch is None or branch == "conflict":
        return [slot]
    check(branch in ledger.BRANCHES, "unknown branch")
    return [slot, slot + "/" + branch]


def occurrences(inputs, resolution, bodies):
    """Partition the original population and verify every successor use at its destination."""
    pending = {(p, i): use for p, claim in inputs["claims"].items()
               for i, use in enumerate(claim["uses"])}
    links = defaultdict(list)
    changes = set()
    claims = bodies["specification"]["bindings"]
    check(claims.keys() == resolution["claims"].keys(), "different retained claims")

    def record(path, use, state):
        key = path, use["original_index"]
        check(key in pending, "missing or repeated occurrence")
        original = pending.pop(key)
        slots = owners(use)
        check(slots == owners(original), "changed owner")
        if state != "retained":
            changes.update(slots)
        for slot in slots:
            links[slot].append(dict(path=path, index=key[1], state=state, control=use.get("control"),
                                    binding=pin(use)))

    for use in resolution["withheld"]:
        check(bool(use["limit"]), "unexplained exclusion")
        record(use["path"], use, "withheld")
    for path, entry in claims.items():
        proposal = resolution["claims"][path]
        for source, use in zip(proposal["uses"], entry["uses"], strict=True):
            expected = source.copy()
            if "subject" in source:
                expected["basis"] = bodies[source["subject"]]["basis"]
            elif "reference" in source:
                expected.update(prior_definition=source["definition"],
                                definition=bodies[source["reference"]]["sha256"])
            else:
                control = bodies[source["operation"]]["controls"][source["control"]]
                check(control["assessment"] == source["assessment"] and
                      control["branch"] == source["branch"], "mismatched control")
            check(use == expected, "different effective binding")
            record(path, use, "narrowed" if use.get("decision") == "narrow" else "retained")
    check(not pending, "unaccounted use")
    return links, changes


def cases(branches, resolution, references, bodies, rows):
    controls = {}
    extra = {}
    for op, review in branches["operations"].items():
        body = bodies[op]
        check(review["premises"] == rows[op]["direct"] and
              review["supplement"] == body["supplemental_conflict"], "different operation premises")
        for branch, keys in review["branches"].items():
            target = op if branch == "conflict" else op + "/" + branch
            for key in keys:
                control = resolution["controls"][key]
                check(key not in controls and body["controls"][key] == control and
                      (control["operation"], control["branch"]) == (op, branch), "different control")
                controls[key] = target
        if review["supplement"]:
            extra[op] = review["supplement"]
    check(controls.keys() == resolution["controls"].keys(), "missing controls")
    disputes = {}
    for name, ref in references["references"].items():
        deps = {d for d in rows[name]["direct"] if d in branches["operations"]}
        check(deps == ref["operations"].keys(), "different reference dependencies")
        for op, review in ref["operations"].items():
            check(pin(branches["operations"][op]) == review["review"], "different premise review")
        for case, finding in ref["cases"].items():
            if not finding["match"]:
                disputes[case] = name
    check(sorted(disputes) == references["discrepancies"], "different reference discrepancies")
    return controls, extra, disputes


def lead_limits(decisions, rows, resolution):
    """Exclude unavailable leads even when the same discovery item was reviewed earlier."""
    result, retained = defaultdict(dict), defaultdict(dict)
    for slot, row in rows.items():
        restricted = {tuple(k) for k in decisions[slot].get("discovery_only", [])}
        for path, link in row["leads"].items():
            identity = link["kind"], link["id"], link["revision"]
            if identity in restricted:
                result[slot][path] = "discovery-only"
            elif path in resolution["dropped"]:
                result[slot][path] = "removed-from-successor"
            elif row["basis"]:
                allowed = [slot] if slot in ledger.SUBJECTS else row["direct"]
                parents = [p for p in allowed if path in resolution["slots"][p]]
                check(parents and link["sha256"] == resolution["records"][path],
                      "missing or changed premise")
                retained[slot][path] = dict(digest=link["sha256"], subjects=parents)
    return result, retained


def bind(rows):
    """Bind successor questions to their exact predecessors without issuing decisions."""
    for slot, row in rows.items():
        row["premises"] = {p: rows[p]["scope"] for p in row["direct"]}
        row["scope"] = pin(dict(slot=slot, inputs=row))


def amendments(rows, revisit):
    """Apply the reviewer's exact limited findings, preserving the original decisions."""
    raw = (ledger.ROOT / "amendment-review.md").read_bytes()
    check(digest(raw) == "3a57349885d94c6bbb36af03074053ca950d114a8a002baa05e4ceef4039c097",
          "different change review")
    reviewed = {}
    for line in raw.decode().splitlines():
        if not line.startswith("| "):
            continue
        name, parents, *tail = line[2:].split(" | ")
        if name not in revisit:
            continue
        row = rows[name]
        expected = [] if parents == "None" else parents.split(", ")
        check(name not in reviewed and expected == row["direct"] and len(tail) == 1,
              "different review parents")
        reviewed[name] = dict(scope=row["scope"], premises=row["premises"],
                              finding=tail[0].removesuffix(" |"))
    check(sorted(reviewed) == revisit and len(reviewed) == 22, "missing change review")
    power = rows["search/power"]
    check(not power["retained_leads"] and power["excluded_leads"] == {
        "sces/records/claim/sensitivity-units--1.json": "removed-from-successor",
        "sces/records/claim/sensitivity-cluster--1.json": "discovery-only"},
        "unresolved search exclusion")
    return dict(report=digest(raw), scope="limited-change-review", findings=reviewed)


def reconcile(decisions, reports, raw):
    inputs, resolution, branches, references = reports
    projected = impact.project(decisions)
    rows = projected["obligations"]
    check(pin(projected) == inputs["investigations"] and pin(inputs) == resolution["inputs"]
          and pin(resolution) == reviewed_bodies.RESOLUTION and pin(branches) == resolution["branches"]
          and pin(references) == resolution["references"], "different review chain")
    bodies = read_bodies(raw)
    check(set(bodies) == set(resolution["slots"]) | {"specification"}, "different slots")
    links, changes = occurrences(inputs, resolution, bodies)
    controls, extra, disputes = cases(branches, resolution, references, bodies, rows)
    grouped = defaultdict(dict)
    for key, target in controls.items():
        control = resolution["controls"][key]
        grouped[target][key] = dict(review=pin(control), receipt=control["receipt"],
                                    decision=control["decision"], roles=any(control["roles"].values()),
                                    coupled=control["coupled_rejection"],
                                    diagnostic=branches["diagnostics"].get(key))
    seeds = dict(holdout={"21"}, amendments=set(resolution["revisions"]), uses=changes,
                 diagnostic={controls[k] for k in branches["diagnostics"]},
                 disagreement=set(disputes.values()))
    exposures = {name: affected(rows, group) for name, group in seeds.items()}
    exclusions, retained = lead_limits(decisions, rows, resolution)
    inventory = {}
    for slot, row in rows.items():
        review = row["basis"]
        record = bodies.get(slot)
        check(row["review"] == "open" or review, "missing historical review")
        if slot in ledger.SUBJECTS:
            prior = record["previous_basis"] or record["basis"]
            check(prior == review and (slot in seeds["amendments"]) ==
                  bool(record["previous_basis"]), "different previous basis")
        ref = references["references"].get(slot)
        reasons = {kind: sorted(group.intersection([slot, *row["ancestors"]]))
                   for kind, group in seeds.items() if slot in exposures[kind]}
        inventory[slot] = dict(
            previous=row["review"], previous_basis=review, direct=row["direct"],
            obligation=pin(row), body=pin(record) if record else None,
            excluded_leads=exclusions.get(slot, {}),
            retained_leads=retained.get(slot, {}), superseded=sorted(row["historical"]),
            scoped_basis=record.get("basis") if record else None,
            uses=links.get(slot, []), controls=grouped.get(slot, {}),
            supplemental_conflict=extra.get(slot), review_triggers=reasons,
            reference=pin(ref) if ref else None, cases=ref["cases"] if ref else {},
            decision=None)
    bind(inventory)
    revisit = sorted(k for k, v in inventory.items() if v["previous_basis"] and v["review_triggers"])
    return dict(scope="pre-seal-obligation-reconciliation", archive=digest(raw),
                historical=pin(projected), resolution=pin(resolution), rows=inventory,
                original_open=projected["open"], reserved=inputs["reserved"],
                direct={k: sorted(v) for k, v in seeds.items()}, affected=exposures,
                revisit=revisit, amendments=amendments(inventory, revisit), approval=None, selection=None)
