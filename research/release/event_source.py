"""Route a checked-out Actions event before running the source suite."""

import json
import os
from pathlib import Path
import re
import subprocess


def route(name, event, head, present):
    if name == "pull_request":
        target = event["pull_request"]["base"]
        ref, base = "refs/heads/" + target["ref"], target["sha"]
    elif name == "merge_group":
        group = event["merge_group"]
        ref, base = group["base_ref"], group["base_sha"]
    elif name == "push":
        ref, base = event["ref"], event["before"]
    else:
        raise ValueError("unsupported event")
    if ref != "refs/heads/main" or any(
            not re.fullmatch("[a-f0-9]{40}", k) or k == "0"*40 for k in (base, head)):
        raise ValueError("expected main and full commit identities")
    if present(base):
        raise ValueError("selected predecessor requires a separate protocol")
    return base if present(head) else head


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args]).strip()


def publication(commit):
    return bool(git("ls-tree", "--name-only", commit, "--", "sces/publication.json"))


if __name__ == "__main__":
    sha = os.environ["GITHUB_SHA"]
    if git("rev-parse", "HEAD").decode() != sha:
        raise ValueError("wrong checkout")
    payload = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_bytes())
    print(route(os.environ["GITHUB_EVENT_NAME"], payload, sha, publication))
