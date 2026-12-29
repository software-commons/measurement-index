"""Join a pre-seal projection to the reviewed controls. No authority is granted."""
from copy import deepcopy
from pathlib import Path
import sys
from zipfile import ZipFile

from commons_engine import Engine, digest, encode, parse

from .candidate_inputs import REGISTER
from . import conflict_replay
from .foundation import FILE, POLICY, ROOT

ARCHIVE = "45f986294e01b33db1fa7cfb76a4e341aa0ae08cfb940d811ab429dd8ad15f9c"
DOCUMENT = "ff886310b7ca1dba48d89ba1dc0756085555a2774f260adbb150ded19d70db3a"
CASES = "f36035c920fb19c405182ca8f3ce31ff9cf30d786a4acd956f4ea0da0730f9c4"
TRACES = "7001abfe15f12a0b8ebd24729695d0633a43bc7db11f8147f78cdd69203281b8"
SUPPLEMENT = "b2042e85e67a25cdc3b8fead23c50ae42eaf0b79ebd028bd10b5f47c6d4b3a23"


def pinned(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError("changed review input " + str(path))
    return parse(raw)


def bind(doc, files, register, supplement):
    if digest(encode(register)) != REGISTER:
        raise ValueError("different operation register")
    if digest(encode(supplement)) != SUPPLEMENT:
        raise ValueError("different conflict supplement")
    profile = parse(files[FILE])["records"]
    names = {"op/" + rule["kind"]: name for name, rule in doc["rules"]["operations"].items()}
    bindings = {}
    used = set()
    for row in doc["records"]:
        key = row["id"]
        entry = profile[key]
        if entry["kind"] != "operation":
            continue
        raw = files["measurement/records/" + key + ".json"]
        body = parse(raw)
        slot = body["selector"]
        proposal = register["operations"][slot]
        task = proposal["task"]
        extra = supplement["cases"].get(slot.removeprefix("op/"))
        if (slot in bindings or slot not in row["aliases"] or
                digest(raw) != row["facts"]["body_sha256"]["value"] or
                (extra is None) != ("conflict" in proposal["branches"]) or
                set(body["branches"]) != set(proposal["branches"]) | {"conflict"} or
                body["task"] != dict(question=task["decision"], scope=task["required"],
                                     route=task["owner"], challenge=task["test"]) or
                (task["owner"] == "common") != (slot in names)):
            raise ValueError("operation mismatch " + slot)
        labels = set(proposal["opening_constraints"])
        for branch, plan in proposal["branches"].items():
            for case in plan["cases"]:
                control = register["controls"][case]
                if control["operation"] != slot or control["branch"] != branch:
                    raise ValueError("misdirected control " + case)
                used.add(case)
                for group in control["proposed"].values():
                    labels.update(group)
        revisions = {POLICY: "2"}
        for name in labels:
            claim = register["claims"][name]
            revision = str(claim["revision"])
            if doc["evidence"][name] != dict(status="provisional", revision=revision,
                                              locator="sces:claim/" + name):
                raise ValueError("claim mismatch " + name)
            revisions[name] = revision
        if (row["evidence"] != [POLICY, *sorted(labels)] or
                any(entry["evidence"][field] != revisions for field in ("task", "branches"))):
            raise ValueError("incomplete operation evidence " + slot)
        bindings[slot] = dict(record=key, revision=entry["revision"], body=digest(raw),
                              rule=entry["rule"], schema=entry["schema"], labels=revisions,
                              projection=names.get(slot), proposal=proposal, supplemental_conflict=extra)
    if set(bindings) != register["operations"].keys() or used != register["controls"].keys():
        raise ValueError("incomplete operation coverage")
    return bindings


def search_audit(records, query, expected):
    """Independently partition every candidate, including records omitted by search."""
    population = {}
    for record in records:
        names = [record["id"], record["label"], *record["aliases"]]
        hits = [i for i, name in enumerate(names) if query.casefold() in name.casefold()]
        population[record["id"]] = dict(fields=names, matches=hits, evidence=record["evidence"])
    ordered = sorted((k for k, v in population.items() if v["matches"]),
                     key=lambda k: (population[k]["fields"][1].casefold(), k))
    if len(population) != len(records) or ordered != expected:
        raise ValueError("search population or ordering mismatch")
    return population


def replay(engine, doc, case, oracle):
    name, args = case["operation"], case["inputs"]
    op = doc["rules"]["operations"][name]
    result = engine.run(name, **args)
    keys = set(oracle["evidence"])
    population = None
    if op["kind"] == "search":
        population = search_audit(doc["records"], args["query"], case["expect"]["value"])
        all_keys = set(op["evidence"])
        matched = set(op["evidence"])
        for record in population.values():
            all_keys.update(record["evidence"])
            if record["matches"]:
                matched.update(record["evidence"])
        if keys != all_keys:
            raise ValueError("incomplete independent population")
        keys = matched
    evidence = {k: doc["evidence"][k] for k in keys}
    expected = dict(identity=engine.identity, operation=name, input_sha256=digest(encode(args)),
                    operation_sha256=digest(encode(op)), explanation=oracle["explanation"],
                    unknown=oracle["unknown"], trace=[dict(identity=engine.identity, evidence=evidence)],
                    **case["expect"])
    if encode(result) != encode(expected):
        raise ValueError("response disagreement " + name + "/" + case["case"])
    return dict(case=case, independent_trace=oracle, response=result, population=population,
                convention="matches-plus-separate-population" if population is not None else "direct")


def authority_trials(doc, case):
    name = case["operation"]
    changed = deepcopy(doc)
    rule = changed["rules"]["operations"][name]
    authority = "authority-" + rule["kind"]
    if authority not in rule["evidence"] or changed["evidence"][authority]["status"] != "provisional":
        raise ValueError("missing provisional authority " + name)
    trials = {}
    for state, status in (("conflicting", "conflicting"), ("withdrawn", "unresolved")):
        changed["evidence"][authority]["status"] = state
        result = Engine(changed).run(name, **case["inputs"])
        pin = digest(encode(changed))
        if (result["value"] is not None or result["status"] != status or
                result["identity"]["sha256"] != pin or
                result["trace"][0]["evidence"][authority] != changed["evidence"][authority]):
            raise ValueError("authority trial failed " + name)
        trials[state] = dict(document=pin, authority=authority, inputs=case["inputs"], response=result)
    return trials


def review(path, register):
    if digest(path.read_bytes()) != ARCHIVE:
        raise ValueError("different foundation archive")
    engine, files = Engine.open_product(path, sha256=DOCUMENT)
    with ZipFile(path) as z:
        doc = parse(z.read("knowledge.json"))
    bindings = bind(doc, files, register, conflict_replay.report())
    cases = pinned(ROOT / "second-cases.json", CASES)
    traces = pinned(ROOT / "trace-expected.json", TRACES)
    runs = [replay(engine, doc, c, t) for c, t in zip(cases, traces, strict=True)]
    trials = {c["operation"]: authority_trials(doc, c) for c in cases if c["case"] == "positive"}
    if trials.keys() != doc["rules"]["operations"].keys() or digest(encode(doc)) != DOCUMENT:
        raise ValueError("missing trials or changed original")
    return dict(archive=ARCHIVE, document=DOCUMENT, register=REGISTER, cases=CASES, traces=TRACES,
                supplement=SUPPLEMENT, bindings=bindings, runs=runs, counterfactuals=trials,
                selection=None, approval=None)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("supply the candidate ZIP and operation register")
    data = review(Path(sys.argv[1]), pinned(Path(sys.argv[2]), REGISTER))
    sys.stdout.buffer.write(encode(data))
