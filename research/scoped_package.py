"""Single offline rebuild through the reviewed MI-1 pre-seal successor."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from commons_engine import VERSION, digest, encode, package_bytes
from measurement import reviewed
from . import branch_decisions, candidate_inputs as ci, common_assessment, common_challenges
from . import coordinate_assessment, foundation, identities, projection_review, reference_assessment
from . import reviewed_bodies as scoped, sample_assessment, scalar_assessment, series_assessment
from . import use_resolution

SOURCE = "e8ccc98af946806019e345fcdf40100d31c72f14"
EDITION = "1.0.0-candidate.3"
BODIES = "b7b6811521bd59124e03d8eab641ea5d514bfe56d75140b3a3808c6724820399"


def reconstruct(policy, historical=None):
    return reconstruction(policy, historical)[1]


def reconstruction(policy, historical=None):
    """Retain the exact ledger used for the build when reconciling decisions."""
    eligibility = ci.assess(ci.ROOT.parent, policy)
    ledger = ci.decision_basis._resolve(ci.ROOT.parent, eligibility, ci.coverage(), ci.decision_basis._snapshot)
    return ledger, from_decisions(eligibility, ledger, historical)


def from_decisions(eligibility, ledger, historical=None):
    """Pre-seal reconstruction from a single path's freshly checked review decisions."""
    run = ci.joint.operation_briefs.report()
    packets = ci.joint.packets(run, eligibility)
    register = ci.joint.reconcile(run, packets)
    inputs = ci.assemble(ledger, register, ci.reference_replay.replay(), eligibility)
    original, files = foundation.project(inputs)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "original.zip"
        path.write_bytes(package_bytes(original, files))
        projection = projection_review.review(path, register)
        if historical is not None:
            with historical.open("xb") as stream:
                stream.write(path.read_bytes())
    reports = dict(
        common=common_assessment.assess(packets["common"], projection, common_challenges.review(original), original),
        sample=sample_assessment.assess("sample", packets["sample"], register, projection),
        scalar=scalar_assessment.assess(packets["scalar"], register, projection),
        series=series_assessment.assess(packets["series"], register, projection),
        coordinate=coordinate_assessment.assess(packets["coordinate"], register, projection))
    branches = branch_decisions.join(register, projection, reports)
    references = reference_assessment.join(inputs, branches)
    resolution = use_resolution.resolve(inputs, branches, references, reports)
    return inputs, resolution, branches, references


def package(inputs, resolution, branches, references):
    if VERSION != "1.1.1":
        raise ValueError("different engine")
    records, bodies, sources, tasks = scoped.prepare(inputs, resolution, branches, references)
    result = reviewed.check(bodies, owner=identities.OWNER, expected_digest=BODIES)
    if result["pending"] != ["21"] or result["admission"] != "inspection-only":
        raise ValueError("different review scope")
    doc, files = foundation.render(records, bodies, tasks, resolution, sources, 3,
                                   scoped.SCHEMA, scoped.RULE, EDITION, SOURCE)
    raw = package_bytes(doc, files)
    return raw, dict(source=SOURCE, edition=EDITION, engine=VERSION, resolution=scoped.RESOLUTION,
                     bodies=BODIES, knowledge=digest(encode(doc)), archive=digest(raw), size=len(raw),
                     records=len(records), claims=len(result["claims"]), uses=result["uses"],
                     pending=result["pending"], attachments=len(files), published=False)


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4, 5):
        raise SystemExit("expected policy checkout, new ZIP, optional historical ZIP and review JSON")
    policy, output, *history = map(Path, sys.argv[1:4])
    review = Path(sys.argv[4]) if len(sys.argv) == 5 else None
    if review and (review.suffix != ".json" or review.exists()):
        raise SystemExit("expected new review JSON")
    if output in history or any(p.suffix != ".zip" or p.exists() for p in (output, *history)):
        raise SystemExit("expected distinct new ZIP paths")
    ledger, reports = reconstruction(policy, *history)
    data, receipt = package(*reports)
    if review:
        from .obligation_review import reconcile
        result = reconcile(ledger, reports, data)
        with review.open("xb") as stream:
            stream.write(encode(result))
    with output.open("xb") as stream:
        stream.write(data)
    sys.stdout.buffer.write(encode(receipt))
