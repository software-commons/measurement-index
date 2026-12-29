"""Replay laboratory cases using only the packaged Measurement and Engine modules."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from zipimport import zipimporter

READER = "a5ef96efb6f4ffa499ee966a9423f184d91cb971df079143ffc4b7db5997fbd2"
ARCHIVE = "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b"
ROWS = "e963c4ff53fc4e725c4ef73778d5146348300558d6f57e4bd53383b0dcf143ba"
BRIEFS = "44705542323e2ec10f920c038943bb1d23b7b3affe7c0f54829b1f6ed6fa487c"
REFERENCES = "0ecd62f0221054885af774b59f2b8f1f678bb0b5807cc3b34be625924e10805e"
DIAGNOSTICS = "008bee7ba2e1315e84b6954d26eb72faa062bc381d7f010d9a7f0b243d8631ee"
FINITE = "0ad915d5c3296c632c73e8e5f0fe3ac41206ee18497c3c6fc19c0048f2e7f72a"


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def pin(value):
    from commons_engine import encode
    return sha256(encode(value)).hexdigest()


def verified(path, expected):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == expected, "different input " + path.name)
    return raw


def receipts(run):
    prefixes = {"scalar_grants": "scalar-grant/", "mixed_grants": "mixed-grant/", "adverse": "challenge/"}
    result = {}
    for family, group in run.items():
        if not isinstance(group, dict) or "controls" not in group:
            continue
        source = group["controls"]
        items = ((v["id"], v) for v in source) if family == "scalar" else source.items()
        for key, value in items:
            address = prefixes.get(family, "") + key
            check(address not in result and value["matched"] is True, "unmatched case " + address)
            result[address] = value
    return result


def controls(rows, bodies, runs, diagnostics):
    expected = {}
    for slot, row in rows.items():
        for key, item in row["controls"].items():
            check(key not in expected, "duplicate receipt")
            expected[key] = (slot, item)
    result = {}
    for slot, body in bodies.items():
        for key, control in body.get("controls", {}).items():
            check(key in runs and key in expected, "unexpected case " + key)
            target, item = expected.pop(key)
            branch = control["branch"]
            location = slot if branch == "conflict" else slot + "/" + branch
            actual = runs.pop(key)
            check(target == location and control["operation"] == slot and pin(control) == item["review"]
                  and pin(actual) == control["receipt"] == item["receipt"], "receipt mismatch " + key)
            roles = any(control["roles"].values())
            check(roles == item["roles"] and item["decision"] == control["decision"], "role mismatch")
            row = dict(operation=slot, branch=branch, scope=rows[target]["scope"],
                       receipt=control["receipt"], review=item["review"], roles=roles,
                       origin=control["origin"], restriction=control["decision"])
            if not roles:
                row.update(limit=control["reason"], result=actual["actual"])
            if item["diagnostic"]:
                history = diagnostics["historical"][key]
                probe = diagnostics["cases"][history["case"]]
                check(history["previous"] == item["diagnostic"] and probe["actual"] == actual["actual"]
                      and history["result"] == "distinct-locations", "different location " + key)
                row.update(reported=probe["reported"], inspect=probe["inspect"],
                           historical_agreement=item["diagnostic"]["agreement"])
            result[key] = row
    check(not runs and not expected and len(result) == 573, "incomplete control replay")
    check({k for k, v in result.items() if "reported" in v} == diagnostics["historical"].keys(),
          "missing diagnostic")
    return result


def transition(old, new, uses):
    """Require unchanged operational content and the exact reviewed evidence edits."""
    fields = old.keys() - {"revision", "evidence"}
    check(old.keys() == new.keys() and new["revision"] == old["revision"] + 1 and
          all(pin(old[k]) == pin(new[k]) for k in fields), "changed method or scope")
    decisions = {}
    for left, right in zip(old["evidence"], new["evidence"], strict=True):
        claim = left["claim"]
        path = "sces/records/claim/{id}--{revision}.json".format(**claim)
        status = "accept" if left == right else "narrow"
        check(claim == right["claim"] and path in uses and path not in decisions,
              "different evidence identity")
        row = uses[path]
        check(row["prior_definition"] == pin(old) and row["definition"] == pin(new)
              and row["decision"] == status and right["use"] == row["use"]
              and (status == "accept" or right["use"] == row["reason"]), "different evidence use")
        decisions[path] = dict(decision=status, binding=pin(row))
    check(uses.keys() == decisions.keys(), "unmatched definition uses")
    return dict(behavior=pin({k: new[k] for k in fields}), uses=decisions)


def transfers(bodies, local):
    index = {}
    for path, claim in bodies["specification"]["bindings"].items():
        for use in claim["uses"]:
            check(use.get("control") not in local, "local-only control acquired a claim")
            if "reference" in use:
                refs = index.setdefault(use["reference"], {})
                check(path not in refs, "duplicate reference use")
                refs[path] = use
    root = Path(__file__).resolve().parents[1] / "registry/candidates/reference"
    result = {}
    for slot, body in bodies.items():
        if body["kind"] != "reference":
            continue
        old = json.loads(verified(root / (slot.split("/")[1] + ".json"), body["prior"]["raw"]))
        new = json.loads(body["definition"])
        check(pin(old) == body["prior"]["canonical"] and pin(new) == body["sha256"],
              "definition mismatch")
        result[slot] = transition(old, new, index.pop(slot))
    check(not index and len(result) == 7, "unmatched reference")
    return result


def references(rows, bodies, replay):
    from research.reference_replay import duration
    expected = {k for k, row in rows.items() if row["cases"]}
    result = {}
    for slot in sorted(expected):
        body = bodies[slot]
        check(pin(body) == rows[slot]["body"], "different reference")
        for key, record in rows[slot]["cases"].items():
            case = replay["cases"][key]
            check(case["matched"] and "ref/" + case["reference"] == slot
                  and body["prior"]["canonical"] == case["definition"]
                  and pin(case["request"]) == record["request"] and pin(case["result"]) == record["result"]
                  and key not in result, "reference binding " + key)
            result[key] = dict(slot=slot, prior=case["definition"], current=body["sha256"],
                               scope=rows[slot]["scope"], case=record, status=case["result"]["status"])
    check(result.keys() == replay["cases"].keys() and len(result) == 38, "incomplete references")
    original = replay["cases"]["d6"]["request"]
    unknown = dict(original, aligned=None)
    aligned = dict(original, aligned=True)
    missing = duration(unknown)
    known = duration(aligned)
    check(original["aligned"] is False and result["d6"]["status"] == "invalid"
          and result["d6"]["case"]["predicted"] == "insufficient"
          and missing == dict(status="insufficient", reason="alignment unknown")
          and known["status"] == "conditional" and known["value"] == dict(numerator="3", denominator="1"),
          "different alignment behavior")
    return result, dict(unknown=dict(request=pin(unknown), result=missing),
                        aligned=dict(request=pin(aligned), result=known))


def finite(result):
    from fractions import Fraction
    answers = dict(s01="3/2", s02="0", m07="-1/7", q08="-5", q09="3", q10="-4/3")
    local = {key: row for key, row in result.items() if not row["roles"]}
    check(len(local) == 41 and {k for k, v in local.items() if v["branch"] == "supported"}
          == answers.keys(), "different finite scope")
    for key, row in local.items():
        observation = row["result"]
        check(row["limit"] and ("value" in observation) == (key in answers), "unexpected result " + key)
        if key in answers:
            rational = Fraction(answers[key])
            check(observation["status"] == "conditional" and observation["evidence_status"] == "unverified"
                  and observation["value"] == dict(numerator=str(rational.numerator),
                                                   denominator=str(rational.denominator)),
                  "different conditional example " + key)
    for key, contributor, rank in (("m07", "a", 1), ("q08", "b", 1),
                                   ("q09", "a", 3), ("q10", "a", 1)):
        trace = local[key]["result"]
        check(trace["contributors"] == [contributor] * 2 and trace["ranks"] == [rank] * 2
              and trace["upper_weight"] == dict(numerator="0", denominator="1"), "different rank " + key)
    for key, path in (("m03", "/values/b"), ("w03", "/values/a")):
        refusal = local[key]["result"]
        check(refusal["status"] == "insufficient" and refusal["gaps"].keys() == {path}
              and refusal["gaps"][path]["status"] == "unknown", "different gap " + key)
    check(local["challenge/sum-counterexample"]["result"] ==
          dict(error="invalid", reason="/eligible: duplicate opportunity"), "duplicate not rejected")
    return sorted(local)


def imports(kit):
    loaded = []
    for name, module in list(sys.modules.items()):
        if name.split(".")[0] in ("measurement", "commons_engine"):
            loader = module.__loader__
            check(isinstance(loader, zipimporter) and Path(loader.archive) == kit, "outside kit " + name)
            loaded.append(name)
    check({"measurement", "commons_engine"} <= set(loaded), "missing reader")
    return sorted(loaded)


def replay(kit, raw, rows):
    from research import operation_briefs, diagnostic_review, reference_replay
    with ZipFile(BytesIO(raw)) as archive:
        bodies = {}
        for name in archive.namelist():
            if name.startswith("measurement/records/"):
                body = json.loads(archive.read(name))
                bodies[body["selector"]] = body
    run = operation_briefs.report()
    diagnostics = diagnostic_review.report()
    original = reference_replay.replay()
    check(pin(run) == BRIEFS and pin(diagnostics) == DIAGNOSTICS and pin(original) == REFERENCES,
          "different laboratory outputs")
    results = controls(rows, bodies, receipts(run), diagnostics)
    cases, alignment = references(rows, bodies, original)
    local = finite(results)
    return dict(kit=READER, candidate=ARCHIVE, ledger=ROWS, diagnostics=DIAGNOSTICS, briefs=BRIEFS,
                collection=REFERENCES, controls=results, references=cases, alignment=alignment,
                local_only=local, transfers=transfers(bodies, local), finite_review=FINITE, modules=imports(kit),
                selection=None, authority=None)


def main(reader, archive, report):
    check(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "use -I -B -S")
    here = Path(__file__).resolve().parent
    verified(here / "finite-examples.md", FINITE)
    raw = verified(archive, ARCHIVE)
    rows = json.loads(verified(report, ROWS))["rows"]
    with TemporaryDirectory() as folder:
        kit = Path(folder).resolve() / "reader.zip"
        kit.write_bytes(verified(reader, READER))
        sys.path.extend([str(kit), str(here.parent)])
        from commons_engine import encode
        result = replay(kit, raw, rows)
        verified(kit, READER)
        sys.stdout.buffer.write(encode(result))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
