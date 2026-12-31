"""Check the event tree for the reviewed MI-1 qualification amendment.

This verifier makes no release decision. The original validator still runs
on the original source and selection. Review this file and the caller jointly.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess


REPO = "software-commons/measurement-index"
MAIN = "refs/heads/main"
SOURCE = "9f04256a05b1ddaf9bd2769cdabeb4a94507a02d"
SELECTED = "9949d26bbcb8ceb02ae7940d37b80cc1e7b3e94c"
DOCS = "61ca62bebc6d626d45f8d41c22531aa94bb7e32a"
MAINTAINED = "f353e3a15b8dc485c54b1e0ba499f713b9243773"
PREVIOUS = "cb04201a5b3c2441ac33096ffb137e163a96d87d"
AMENDMENT = "docs/qualification-environment.md"
AMENDMENT_PIN = "077e349b6c14c3cdbd06d31fb58b5be177aaab55a1be05dbd0d4814ee1fb6066"
WORKFLOW = ".github/workflows/domain.yml"
ROUTER = "research/release/maintenance_event.py"
TESTS = "tests/test_maintenance_event.py"
DOCUMENTS = {
    "ATTRIBUTION.md": "61f14afc2febcdc7700045397276aa4897650d9f43806137a16a5035fcd0bcd8",
    "DATA-LICENSE": "9e5f1b3c610b9c2da5c313bf81d577a7d1acec686bdb0384edefa6df0f90cd94",
    "README.md": "6ed7dadf2ae2231f9baea35b738045789e12f5486795eac3b9672b87dafa9fd6",
}
TEST_PIN = "a6ff90da50a2b2c825eca1b8552bb119d24440cd19162add4d1c943af693a56b"
WORKFLOW_PIN = "2aca3b17b14ffb73c247fc5e7f456f5dca1b2a2e72601409b49dab721825e838"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args])


def commit(value):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{40}", value)
            and value != "0"*40, "full commit required")
    return value


def event(name, payload, ref, head, parents):
    """Bind a main-targeting PR merge, one-item queue merge or resulting merge push."""
    commit(head)
    require(payload["repository"]["full_name"] == REPO, "wrong event repository")
    require(len(parents) == 2 and parents[0] == MAINTAINED, "expected reviewed maintenance base")
    tip = commit(parents[1])
    if name == "pull_request":
        pr = payload["pull_request"]
        base, branch = pr["base"], pr["head"]
        require(payload["action"] in ("opened", "reopened", "synchronize")
                and re.fullmatch(r"refs/pull/[1-9][0-9]*/merge", ref)
                and ref == f"refs/pull/{payload['number']}/merge"
                and base["ref"] == "main" and base["sha"] == MAINTAINED
                and branch["sha"] == tip and base["repo"]["full_name"] == REPO
                and branch["repo"]["full_name"] == REPO, "wrong PR identities")
    elif name == "merge_group":
        group = payload["merge_group"]
        require(payload["action"] == "checks_requested"
                and group["base_ref"] == MAIN and group["base_sha"] == MAINTAINED
                and group["head_ref"] == ref and ref.startswith("refs/heads/gh-readonly-queue/main/")
                and group["head_sha"] == head, "wrong queue identities")
    elif name == "push":
        require(ref == payload["ref"] == MAIN and payload["before"] == MAINTAINED
                and payload["after"] == head and all(payload[k] is False for k in
                ("created", "deleted", "forced")), "wrong push identities")
    else:
        raise ValueError("unsupported maintenance event")
    return tip


def parents(commit_id):
    return git("show", "-s", "--format=%P", commit_id).decode().split()


def inventory(rev):
    files = {}
    for row in git("ls-tree", "-rz", rev).split(b"\0")[:-1]:
        meta, path = row.decode("ascii").split("\t", 1)
        require(meta.startswith("100644 blob ") and path not in files, "unexpected tree entry")
        files[path] = meta.split()[2]
    return files


def changes(before, after, expected):
    require(before.keys() <= after.keys() and
            {p for p in after if before.get(p) != after[p]} == expected,
            "unexpected maintenance delta")


def digest(raw):
    return sha256(raw).hexdigest()


def review(files):
    for name, pin in {**DOCUMENTS, TESTS: TEST_PIN, AMENDMENT: AMENDMENT_PIN}.items():
        require(digest(files[name]) == pin, "different reviewed file " + name)
    # The caller checks the router before execution. Bind the entire caller,
    # normalizing only that exact pin to avoid a recursive digest.
    field = b"router_sha256=" + digest(files[ROUTER]).encode()
    workflow = files[WORKFLOW]
    require(workflow.count(field) == 1 and
            digest(workflow.replace(field, b"router_sha256=ROUTER_PIN")) == WORKFLOW_PIN,
            "different reviewed workflow or router")


def verify(env, payload):
    head = commit(env["GITHUB_SHA"])
    require(env["GITHUB_REPOSITORY"] == REPO and
            git("rev-parse", "HEAD").decode().strip() == head, "wrong repository or checkout")
    tip = event(env["GITHUB_EVENT_NAME"], payload, env["GITHUB_REF"], head, parents(head))
    require(parents(tip) == [MAINTAINED] and parents(MAINTAINED) == [SELECTED, PREVIOUS]
            and parents(PREVIOUS) == [DOCS] and parents(DOCS) == [SELECTED]
            and parents(SELECTED)[0] == SOURCE, "unexpected maintenance lineage")
    require(git("rev-parse", tip + "^{tree}") == git("rev-parse", head + "^{tree}"),
            "merge differs from reviewed branch")
    require(not git("status", "--porcelain", "--untracked-files=all", "--ignored"),
            "unexpected working files")
    require(git("rev-parse", MAINTAINED + "^{tree}") == git("rev-parse", PREVIOUS + "^{tree}"),
            "previous maintenance tree differs")
    base, docs, prior, current = (inventory(rev) for rev in (SELECTED, DOCS, MAINTAINED, head))
    changes(base, docs, set(DOCUMENTS))
    changes(docs, prior, {WORKFLOW, ROUTER, TESTS})
    changes(prior, current, {WORKFLOW, ROUTER, TESTS, AMENDMENT})
    files = {}
    for name in (*DOCUMENTS, AMENDMENT, WORKFLOW, ROUTER, TESTS):
        path = Path(name)
        raw = git("cat-file", "blob", current[name])
        require(path.is_file() and path.resolve() == path.absolute() and
                path.read_bytes() == raw, "different checkout bytes " + name)
        files[name] = raw
    review(files)
    return tip


if __name__ == "__main__":
    payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    branch = verify(os.environ, payload)
    print("documentation event", MAINTAINED, branch, os.environ["GITHUB_SHA"])
