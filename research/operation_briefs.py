"""Construct development briefs from local executions. Never issue a decision."""

from hashlib import sha256
import sys

from . import access_controls as access
from . import adverse_controls as adverse
from . import binding_controls as binding
from . import bounds_controls as bounds
from . import common_controls as common
from . import diff_controls as diff
from . import history_controls as history
from . import linear_controls as linear
from . import mapping_controls as mapping
from . import membership_controls as membership
from . import mixed_grants
from . import order_controls as order
from . import quantity_controls as quantity
from . import sample_controls as sample
from . import scalar_controls as scalar
from . import scalar_grants
from . import specialist_controls as specialist
from . import trace_controls as trace
from .coverage import coverage
from .ledger import ROOT, BRANCHES, rows
from .review_basis import inventory

ORACLE = "da32005194afffa6800b1605fd8e7fc12c7454029cee0d0d7500e1bb814d3eaa"
STATIC = "6dc0e159b989174c075464091e2269e3c90176696a53b3756d65df95c5e51d83"
STATIC_REVIEW = "beead706ad34d977a9bf097f59440831f3a477eb9ae0573335ae8cd608452d20"
SCALAR_GRANTS = "6494c54e05464a6635ddbe646e36eddc44190e2a99c52c57c41774d4aca75baf"
MIXED_GRANTS = "8511afe73c80aa52a14f2f2cbd3917c6e5b36216ab7ba5faf786695044dfa8cd"
ADVERSE = "2b95fe1f8f84c456408a84bb0c39bc70c376ad389e19c62ee9c529db982ba7ab"
POLICY = "efaa64cf272f219f03ea78433f0db3d05182d8a3"
SCOPED = dict(history=history, order=order, mapping=mapping, bounds=bounds, binding=binding)


def static_review(report):
    name = "scalar-static-pins.psv"
    if (sha256((ROOT / name).read_bytes()).hexdigest() != STATIC or
            sha256((ROOT / "scalar-static-review.md").read_bytes()).hexdigest() != STATIC_REVIEW):
        raise ValueError("changed static scalar review")
    pending = {p + "/" + op: b for op in scalar.SCOPE
               for p, b in (("arity", "malformed"), ("type", "unsupported"))}
    pins = {}
    for row in rows(ROOT, name, "id branch sha256"):
        if pending.pop(row["id"], None) != row["branch"]:
            raise ValueError("unexpected static scalar review")
        pins[row["id"]] = row["sha256"]
    if pending:
        raise ValueError("missing static scalar review")
    result = {}
    for row in report["controls"]:
        k = row["id"]
        if "/" not in k:
            continue
        pin = sha256(scalar.wire(row)).hexdigest()
        if pins.pop(k, None) != pin:
            raise ValueError("changed static scalar replay")
        arity = k.startswith("arity/")
        result[k] = dict(row_sha256=pin, review="research/scalar-static-review.md",
                         predicted_class="DataError" if arity else "UnsupportedOperation",
                         predicted_path="/result/args" if arity else "/result/args/0/type",
                         observed_path=row["actual"]["message"].split(":", 1)[0],
                         agreement="class-only", release_decision=None)
    if pins:
        raise ValueError("missing static scalar replay")
    return result


def checked_scalar(report):
    if report["sources"]["research/scalar-oracle.psv"] != ORACLE:
        raise ValueError("scalar answer sheet changed")
    original = {key: (op, reason, doc, inputs, expected)
                for key, op, reason, doc, inputs, expected in scalar.cases(ROOT)}
    seen = set()
    for row in report["controls"]:
        key = row["id"]
        if key in seen:
            raise ValueError("duplicate scalar control")
        seen.add(key)
        expected = row["expected"]
        values = (row["operation"], row["explanation"], row["program"], row["inputs"], expected)
        if key not in original or scalar.wire(values) != scalar.wire(original[key]):
            raise ValueError("scalar control changed")
        if "/" in key:
            branch = {"arity": "malformed", "type": "unsupported"}[key.split("/")[0]]
            origin = "developer"
        else:
            branch = {"known": "supported", "unknown": "missing", "conflicting": "conflict",
                      "undefined": "counterexample"}[expected["status"]]
            origin = "independent-answer"
        yield "op/" + row["operation"], branch, key, origin, row["matched"]
    if original.keys() != seen:
        raise ValueError("unreconciled scalar inventory")


def report():
    ledger = coverage()
    briefs = {}
    for op, item in ledger.items():
        if not op.startswith("op/") or op.count("/") != 1:
            continue
        briefs[op] = dict(task=item, branches={
            b: dict(requirement=ledger[op + "/" + b], controls=[]) for b in BRANCHES
        }, conflicts=[], independent_execution=None, protected_decision=None,
            selection=None, release_edition=None)
    common_run, scalar_run = common.report(), scalar.report()
    if common_run["engine"] != "1.1.1" or scalar_run["engine"] != common_run["engine"]:
        raise ValueError("unexpected interpreter")
    for key, row in common_run["controls"].items():
        op, branch = key.rsplit("/", 1)
        brief = briefs[op]
        brief["profile"] = "research/common-review.md"
        control = dict(id=key, origin="independent-answer", matched=row["matched"],
                       candidate_claims=row["claims"])
        if branch == "conflict":
            brief["conflicts"].append(control)
        else:
            brief["branches"][branch]["controls"].append(control)
    replay = static_review(scalar_run)
    for op, branch, key, origin, matched in checked_scalar(scalar_run):
        brief = briefs[op]
        brief["profile"] = "research/scalar-review.md"
        control = dict(id=key, origin=origin, matched=matched)
        if origin == "developer":
            control["independent_replay"] = replay[key]
        if branch == "conflict":
            brief["conflicts"].append(control)
        else:
            brief["branches"][branch]["controls"].append(control)
    grants = scalar_grants.report()
    if sha256(scalar.wire(grants)).hexdigest() != SCALAR_GRANTS:
        raise ValueError("changed scalar grant replay")
    for op, row in grants["controls"].items():
        brief = briefs["op/" + op]
        brief["branches"]["unauthorized"]["controls"].append(dict(
            id="scalar-grant/" + op, origin="independent-answer", matched=row["matched"],
            boundary="historical-scope", profile="research/scalar-grant-oracle.md"))
    sample_run = sample.report()
    for key, row in sample_run["controls"].items():
        brief = briefs["op/" + row["request"]["op"]]
        brief["profile"] = "research/sample-review.md"
        branch = sample.BRANCH[row["expected"]["status"]]
        brief["branches"][branch]["controls"].append(
            dict(id=key, origin="independent-answer", matched=row["matched"]))
    specialist_run = specialist.report()
    for key, row in specialist_run["controls"].items():
        answer = row["answer"]
        brief = briefs["op/" + answer["operation"]]
        brief["profile"] = "research/specialist-oracle-review.md"
        branch = specialist.BRANCH[answer["scenario"]]
        control = dict(id=key, origin="independent-answer", matched=row["matched"])
        if branch == "conflict":
            brief["conflicts"].append(control)
        else:
            brief["branches"][branch]["controls"].append(control)
    linear_run = linear.report()
    for key, row in linear_run["controls"].items():
        brief = briefs["op/" + row["answer"]["operation"]]
        brief["profile"] = "research/" + row["source"] + "-oracle-review.md"
        brief["branches"][row["branch"]]["controls"].append(
            dict(id=key, origin="independent-answer", matched=row["matched"]))
    mixed = mixed_grants.report(sample_run, linear_run, specialist_run)
    if sha256(scalar.wire(mixed)).hexdigest() != MIXED_GRANTS:
        raise ValueError("changed mixed grant replay")
    for op, row in mixed["controls"].items():
        brief = briefs["op/" + op]
        brief["branches"]["unauthorized"]["controls"].append(dict(
            id="mixed-grant/" + op, origin="independent-answer", matched=row["matched"],
            boundary="historical-inspection" if op in mixed_grants.OPERATIONS else "historical-scope",
            profile="research/mixed-grant-oracle.md"))
    series = dict(quantity=quantity.report(), membership=membership.report(), access=access.report(),
                  diff=diff.report(), trace=trace.report())
    series.update({name: module.report() for name, module in SCOPED.items()})
    for family, run in series.items():
        for key, row in run["controls"].items():
            answer = row["answer"]
            brief = briefs["op/" + answer["operation"]]
            brief["profile"] = "research/" + family + "-oracle.md"
            branch = answer["branch"]
            target = brief["conflicts"] if branch == "conflict" else brief["branches"][branch]["controls"]
            control = dict(id=key, origin="independent-answer", matched=row["matched"])
            if key in ("history-S4", "mapping-L4"):
                control["boundary"] = "host-only"
            if key in ("mapping-O4", "mapping-O8"):
                control["boundary"] = "mapped-judgment"
            if family == "bounds" and "program" in row["request"]:
                control["boundary"] = "scalar-expression"
            if family == "access":
                control["boundary"] = access.boundary(answer["id"])
            if family == "diff":
                control["boundary"] = "inspection-only"
            if family == "trace":
                control["boundary"] = row["actual"]["phase"]
            if family == "binding":
                control["boundary"] = binding.boundary(answer["id"])
            target.append(control)
    challenges = adverse.report()
    if sha256(scalar.wire(challenges)).hexdigest() != ADVERSE:
        raise ValueError("changed adverse replay")
    for key, row in challenges["controls"].items():
        answer = row["answer"]
        brief = briefs["op/" + answer["operation"]]
        brief["branches"][answer["branch"]]["controls"].append(dict(
            id="challenge/" + key, origin="independent-answer", matched=row["matched"],
            boundary="scalar-expression" if "program" in row else "sample",
            profile="research/challenge-oracle.md"))
    missing, failed, independent, tested = [], [], 0, 0
    for op, brief in briefs.items():
        for branch, entry in brief["branches"].items():
            cases = entry["controls"]
            if not cases:
                missing.append(op + "/" + branch)
            entry["sample"] = ("ungraded" if not cases else "matched" if
                               all(c["matched"] for c in cases) else "failed")
        controls = brief["conflicts"] + [c for e in brief["branches"].values() for c in e["controls"]]
        brief["tested"] = len(controls)
        brief["failed"] = [c["id"] for c in controls if not c["matched"]]
        brief["independent_answers"] = sum(c["origin"] == "independent-answer" for c in controls)
        tested += len(controls)
        independent += brief["independent_answers"]
        failed.extend(brief["failed"])
    runs = [common_run, scalar_run, grants, mixed, challenges, sample_run, specialist_run,
            linear_run, *series.values()]
    if tested != sum(r["tested"] for r in runs) or len(failed) != sum(r["failed"] for r in runs):
        raise ValueError("unreconciled case counts")
    files = ["research/" + name for name in (
        "operation_briefs.py", "series.py", "operations.psv", "ledger.py", "coverage.py", "claim-links.psv",
        "charter.md", "common_controls.py", "common_cases.py", "common_example.py",
        "common-answers.json", "common-review.md", "scalar-review.md", "packet.py", "review_basis.py",
        "sample_controls.py", "sample-oracle.psv", "sample-review.md",
        "specialist_controls.py", "specialist-oracle.psv", "specialist-oracle-review.md",
        "limits_example.py", "linear_controls.py", "linear-oracle.psv", "linear-oracle-review.md",
        "covariance-oracle.psv", "covariance-oracle-review.md"
    )] + ["AGENTS.md", "docs/governance.md", "docs/sample.md", "schemas/domain/sample.schema.json",
          "measurement/sample.py", "measurement/method.py", "measurement/units.py"]
    files.extend(["measurement/specialist.py", "docs/specialist.md",
                  "schemas/domain/specialist.schema.json", "research/operation-briefs.md"])
    files.extend(["docs/linear.md", "docs/covariance.md", "measurement/linear.py",
                  "measurement/covariance.py", "schemas/domain/linear.schema.json",
                  "schemas/domain/linear-covariance.schema.json"])
    for family in series:
        files.extend("research/" + family + suffix for suffix in ("_controls.py", "-oracle.psv", "-oracle.md"))
    files.extend(["research/product_example.py", "research/pareto_example.py",
                  "research/mapping-requests.psv", "research/bounds-requests.psv",
                  "research/composite_example.py", "measurement/product.py",
                  "measurement/quantity_access.py", "docs/quantity-access.md",
                  "docs/quantity-methods.md", "docs/units.md", "schemas/domain/quantity-method.schema.json",
                  "schemas/domain/expression.schema.json", "schemas/domain/unit-system.schema.json",
                  "schemas/domain/rational.schema.json"])
    files.extend(["docs/product.md", "schemas/domain/product.schema.json", "research/access-requests.psv"])
    files.extend(["docs/release-diff.md", "measurement/release_diff.py",
                  "research/diff-requests.psv", "research/diff-results.psv"])
    files.extend(["research/trace-requests.psv", "research/trace-results.psv"])
    files.extend(["research/binding-requests.psv", "research/binding-results.psv"])
    files.extend(["research/scalar-static-review.md", "research/scalar-static-pins.psv"])
    files.extend(["research/adverse_controls.py", "research/challenge-oracle.md",
                  "research/challenge-oracle.psv"])
    files.extend(scalar_grants.FILES + ["research/scalar-grant-oracle.psv",
                                       "research/scalar-grant-oracle.md", "docs/operation-admission.md"])
    files.extend(mixed_grants.COMMON + ["research/mixed-grant-oracle.psv",
                                       "research/mixed-grant-oracle.md"])
    for sources in mixed_grants.FILES.values():
        files.extend(sources)
    files.extend(membership.FILES + ["research/scope_probe.py", "measurement/admission.py",
                  "research/admission_example.py", "docs/operation-admission.md"])
    for module in SCOPED.values():
        for sources in module.FILES.values():
            files.extend(sources)
    pins = {p: sha256((ROOT.parent / p).read_bytes()).hexdigest() for p in dict.fromkeys(files)}
    pins.update(scalar_run["sources"])
    return dict(scope="development-only", required_policy=POLICY, sources=pins,
                operation_count=len(briefs), branch_count=len(briefs)*len(BRANCHES),
                ungraded=sorted(missing), failed=sorted(failed), tested=tested,
                independent_answers=independent, developer_answers=tested-independent,
                disputed=None, corrected=None, briefs=briefs, inventory=inventory(),
                common=common_run, scalar=scalar_run, scalar_grants=grants, mixed_grants=mixed,
                sample=sample_run, specialist=specialist_run,
                linear=linear_run, adverse=challenges, **series)


if __name__ == "__main__":
    result = report()
    sys.stdout.buffer.write(scalar.wire(result))
    raise SystemExit(int(bool(result["failed"])))
