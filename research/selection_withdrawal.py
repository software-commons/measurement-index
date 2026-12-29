"""Exercise withdrawal in a fresh detached checkout with a real local predecessor."""

from pathlib import Path
import subprocess
import sys

from commons_engine import encode, parse

from .selection_lab import (
    CLAIMS, RELEASE, REPORT, REPOSITORY, SELECTION, SOURCE, digest, git, load_policy,
    prepare, require, stamp,
)
from .selection_projection import project, read, verify

CHECKER = "40b336eb833a6e783f1fed557d040ab6cacf8037d17180f9b534c1f380a7b8da"
SCHEMA = "ba4595425a61990a9eca639f45df3b01d77b8f029b1a18019f9fd604649397e5"
CASES = "5b4918aeb6479e498b99dd02bbc9dd522cfd7af4562ecd4a85414e67e63f3ed3"
ADVISORY = "sces/advisories/" + RELEASE + ".json"


def common(policy, root, package, pin, error=None):
    checker = policy / "tools/qualification/knowledge.py"
    cases = Path(__file__).with_name("third-cases.json")
    require(digest(checker.read_bytes()) == CHECKER
            and digest((policy / "knowledge/v1/schema.json").read_bytes()) == SCHEMA
            and digest(cases.read_bytes()) == CASES, "different interpretation inputs")
    result = subprocess.run([sys.executable, "-I", "-B", str(checker), str(package), str(cases),
                             "--index", str(root), "--report-sha256", pin],
                            capture_output=True, text=True)
    if error:
        require(result.returncode == 2 and result.stderr.strip().endswith(error), result.stderr or "accepted")
        print("refused", error, flush=True)
    else:
        require(result.returncode == 0, result.stderr)
        receipt = parse(result.stdout.encode())
        require(receipt["published"] is False and receipt["selected_bindings"] == 218
                and receipt["cases"] == 28 and receipt["report_sha256"] == pin, "different coverage")
        print(result.stdout, flush=True)


def predecessor(root, selected):
    prepare(root)
    names = (SELECTION, REPORT, CLAIMS)
    for name in names:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(read(selected, name))
    require(not git(root, "branch", "--show-current") and not git(root, "remote"), "attached checkout")
    git(root, "add", "--", *names)
    git(root, "-c", "user.name=Local rehearsal", "-c", "user.email=local@example.invalid",
        "commit", "--no-gpg-sign", "-m", "Disposable rehearsal predecessor")
    require(git(root, "rev-parse", "HEAD^") == SOURCE and not git(root, "status", "--porcelain")
            and set(git(root, "diff", "--name-only", SOURCE, "HEAD").splitlines()) == set(names),
            "different predecessor")
    return git(root, "rev-parse", "HEAD")


def withdraw(selected, root, sces, policy, inventory, ancestor, package, pin):
    load_policy(sces)
    claims = verify(selected, inventory.read_bytes(), pin)
    require(package.read_bytes() == project(ancestor.read_bytes(), claims)[0], "different package")
    common(policy, selected, ancestor, pin, "document differs from SCES identity")
    common(policy, selected, package, "0" * 64, "unexpected SCES report digest")
    base = predecessor(root, selected)
    require(verify(root, inventory.read_bytes(), pin) == claims, "different predecessor inputs")
    common(policy, root, package, pin)
    advisory = dict(report=dict(path=REPORT, sha256=pin), affected=claims,
                    reason="Isolated rehearsal only. Withdraw all selected bindings.", recorded=stamp())
    path = root / ADVISORY
    path.parent.mkdir(exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encode(advisory))
    common(policy, root, package, pin, "inactive or mismatched release")
    (root / SELECTION).rename(root / "archived-selection.json")
    common(policy, root, package, pin, "missing SCES record: publication.json")
    print("SCES withdrawal", base, stamp(), digest(read(root, ADVISORY)), flush=True)
    subprocess.run([sys.executable, "-I", "-B", str(sces / "tools/sces/validate.py"),
                    "--repo", str(root), "--repository", REPOSITORY, "--base", base], check=True)
    require(read(root, "archived-selection.json") == read(selected, SELECTION)
            and all(read(root, name) == read(selected, name) for name in (REPORT, CLAIMS)),
            "history drift")
    common(policy, selected, package, pin)
    print("withdrawal complete", stamp())


if __name__ == "__main__":
    withdraw(*(Path(p).resolve() for p in sys.argv[1:-1]), sys.argv[-1])
