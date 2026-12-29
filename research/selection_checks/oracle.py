"""Read-only offline audit of one pinned active rehearsal's cold and warm logs.

Run with Python -I -B selection-oracle.py SELECTED_ROOT LOG_DIRECTORY
using the original observation paths. This reads no validator or reader code
as executable and confers neither scientific nor publication authority.
"""
import ast
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import stat
import sys

BASE = "b71d3d5cdc4644060b8e86d856e8cd270937633b"
INPUTS = "66e3e036850ad9c3f4f29801061dfc3308b1a6524b846b1faaa97b9d84b82815"
READERS = "eed58b3b4c71587b7d9a3b6acdbea29583d8f162f19f99b9a5c3f39f4f92e6d0"
POLICY = "14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce"
VALIDATOR = "d9cc54c045722a9449f9dcdecfa0c1a73f15e7cf14a27e8b79b56cce6157822f"
SELECTION = "sces/publication.json"
SELECTED = "8adec3e81fa0a04c92ae0eee25d783f5285fa1dc2e10a9b78bc8107000ff1672"
STEM = "sces/releases/mi-local-rehearsal/"
CLAIMS = STEM + "claims.json"
REPORT = STEM + "qualification.json"
OUTPUTS = {CLAIMS: "7612e859a96f6882b4f151d5e1ee557e9bedb5d5c3816960fb0022ee780fee96",
           REPORT: "578c4c8aac01ffea96389d0979bab239ead976609ee0f6f3bd5c09c5370ba0df"}


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(raw):
    return sha256(raw).hexdigest()


def encode(obj, pretty=False):
    options = dict(indent=2) if pretty else dict(separators=(",", ":"))
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, **options) + "\n").encode()


def pin(obj):
    return digest(encode(obj, True))


def exact(actual, expected, label):
    require(encode(actual) == encode(expected), label)


def load(path):
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "duplicate field")
        return dict(pairs)
    raw = path.read_bytes()
    return json.loads(raw, object_pairs_hook=unique), digest(raw)


def tree(root):
    manifest = {}
    def visit(folder):
        for child in folder.iterdir():
            key = child.relative_to(root).as_posix()
            if key == ".git":
                continue
            info = child.lstat()
            require(not (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT), key)
            if stat.S_ISDIR(info.st_mode):
                manifest[key + "/"] = "directory"
                visit(child)
            else:
                require(stat.S_ISREG(info.st_mode), key)
                manifest[key] = digest(child.read_bytes())
    visit(root)
    files = {p: h for p, h in manifest.items() if not p.endswith("/")}
    require(digest(encode(files)) == INPUTS, "changed rehearsal checkout")
    return manifest


def assignment(root, file, name):
    module = ast.parse((root / "research" / file).read_bytes())
    return next(n.value for n in module.body if isinstance(n, ast.Assign)
                and getattr(n.targets[0], "id", None) == name)


def pins(root):
    # Read the first literal declaration before the file-list augmentation.
    special = assignment(root, "decision_basis.py", "REALIZATION_PIN").value
    table = assignment(root, "decision_basis.py", "DECISIONS")
    values = {k.value: (special if k.value == "01" else v.elts[1].value)
              for k, v in zip(table.keys, table.values, strict=True)}
    require(len(values) == 37, "decision inventory")
    return values


def selected(root, files):
    require(files[SELECTION] == SELECTED and all(files[k] == v for k, v in OUTPUTS.items()), "pins")
    selection = load(root / SELECTION)[0]
    report = load(root / REPORT)[0]
    claims = load(root / CLAIMS)[0]
    keys = selection["claims"]
    require(selection["source_commit"] == BASE and len(keys) == 218
            and len({k["id"] for k in keys}) == 218, "selected set")
    exact({k: report[k] for k in selection}, selection, "report projection")
    require(report["policy_sha256"] == POLICY and report["selection_sha256"] == SELECTED
            and report["inputs_sha256"] == "34c21f125e5ef4bcd91a0b4da593eabb0816366c8ad426dc29b54eaeb15d9c45",
            "report bindings")
    for ref, item in zip(keys, claims, strict=True):
        key = f"sces/records/claim/{ref['id']}--{ref['revision']}.json"
        exact(item["claim"], load(root / key)[0], key)
    return selection


def certificates(root, pair, expected):
    result, files = pair["result"], pair["inputs"]
    coverage, decisions = result["coverage"], result["decisions"]
    require(len(coverage) == 584 and coverage.keys() == decisions.keys(), "obligation inventory")
    common = {p: h for p, h in files.items() if "/" not in p or p.startswith(("sces/", ".github/"))
              or (p.lower().startswith("research/") and p.lower().endswith(".py"))
              or p in ("docs/governance.md", "research/claim-links.psv")}
    shared = pin(dict(files=common, context=pair["context"], layout=1))
    witnesses, graph = {}, {}
    require(result["snapshots"].keys() == expected.keys(), "snapshot coverage")
    for key, h in expected.items():
        snapshot = result["snapshots"][key]
        require(pin(snapshot) == h and snapshot["subject"] == key, "snapshot " + key)
        q = coverage[key]
        exact(snapshot["question"], q, "question " + key)
        assignments = {p: r["premises"] for p, r in coverage.items()
                       if p.startswith(("gap/", "search/")) and key in r["premises"]}
        exact(snapshot["assignments"], assignments, "assignments")
        for group in ("files", "records", "artifacts"):
            for path, entry in snapshot[group].items():
                require(files[path] == (entry["sha256"] if group == "artifacts" else entry), path)
        parents = q["premises"]
        exact(snapshot.get("parents", {}), {k: expected[k] for k in parents}, "parent pins")
        graph[key] = dict(parents=parents, common=shared, expected=h, files=snapshot["files"],
                          question=pin(q), assignments=pin(assignments))
        witnesses[key] = pin(dict(node=graph[key], parents={k: witnesses[k] for k in parents}))
    exact(pair["snapshot_graph"], graph, "graph")
    groups = ast.literal_eval(assignment(root, "assignments.py", "PINS"))
    restricted = {"composite-importance", "inference-perturb", "metrology-single",
                  "operational-calibration", "process-need", "process-tailoring",
                  "process-validity", "sensitivity-cluster"}
    closed = 0
    for key, row in coverage.items():
        target = row.copy()
        if key in expected or (key.startswith(("gap/", "search/"))
                               and key not in {"search/process", "search/governance"}):
            closed += 1
            del target["blocker"]
            target["review"] = "closed-within-scope"
            if key in expected:
                target["basis"] = expected[key]
                target["eligible_links"] = sum(k["evidence"] != "superseded" for k in row["claim_links"])
            else:
                target["basis"] = groups[key.split("/")[0]]
                target["discovery_only"] = [["claim", c["id"], 1] for c in row.get("claim_links", [])
                                            if c["id"] in restricted and c["revision"] == 1]
        exact(decisions[key], target, "decision " + key)
    require(closed == 84, "historical closure")
    return witnesses


def check(root, manifest, selection, expected, pair, warm):
    ctx, result = pair["context"], pair["result"]
    exact(pair["inputs"], manifest, "input tree")
    require(ctx["base"] == BASE and ctx["root"] == str(root) and ctx["selection"] == SELECTED
            and ctx["validator"] == VALIDATOR and ctx["policy"] == POLICY
            and digest(encode(ctx["reader"])) == READERS, "context")
    exact(pair["alternate"], result, "differential mismatch")
    require(result["ok"] is True and digest(encode(result)) == pair["sha256"], "semantic digest")
    require(result["publication"] == "qualified mi-local-rehearsal (218 selected claims)"
            and result["previous"] is None and result["releases"] == [], "active status")
    exact(result["builds"], [dict(selection=SELECTED, claims=selection["claims"], outputs=OUTPUTS)] * 2,
          "rebuild receipts")
    eligible = {tuple(k) for k in result["eligible"]}
    editions = {tuple(k["claim"]): k for k in result["editions"]}
    require(eligible == editions.keys() and len(eligible) == len(result["editions"]) == len(result["eligible"]),
            "edition inventory")
    for item in selection["claims"]:
        entry = editions[("claim", item["id"], item["revision"])]
        require(entry["pending"] is False and not entry["discovery_only"] and entry["sources"]
                and all(s["status"] == "within" for s in entry["sources"]), item["id"])
    files = {k: v for k, v in manifest.items() if k.startswith("sces/") and v != "directory"}
    records = {k: v for k, v in files.items() if k.startswith("sces/records/")}
    history = [[k, files[k]] for k in sorted(files) if k.startswith(("sces/artifacts/", "sces/records/"))]
    exact(result["files"], files, "registry reads")
    exact(result["inputs"], records, "record inventory")
    exact(result["history"], history, "history order and coverage")
    exact(result["checks"], ["registry", "history-and-publication", "eligible", "edition-screen",
                            "coverage", "decision-basis"] + ["investigation/" + k for k in expected], "check order")
    schema = [["adoption", "sces/adoption.json"]] + [[p.split("/")[2], p] for p in sorted(records, key=Path)]
    between = [["qualification", REPORT], ["selection", SELECTION]] + [["qualification", "generated report"]] * 2
    exact(result["schema"], schema + between + schema, "schema inventory")
    dirty = set(records) | {"schema/" + p for p in records} | {"context", "policy", "membership", "registry"}
    exact(pair["changed"], [] if warm else sorted(dirty), "invalidation")
    require(pair["exercised"] is warm and pair["shadow"]["batch"] == len(history), "history batch")
    exact(pair["prior_graph"], pair["snapshot_graph"] if warm else None, "prior graph")
    witnesses = certificates(root, pair, expected)
    for side in ("full", "shadow"):
        trace = pair[side]
        reuse = warm and side == "shadow"
        calls = [dict(registry="registry" if i <= len(schema) else "eligible", ordinal=i, kind=kind, path=path,
                      sha256=records[path], action="reuse" if reuse else "check")
                 for i, (kind, path) in enumerate(result["schema"], 1) if path in records]
        exact(trace["calls"], calls, "record call sequence")
        exact(trace["witnesses"], records if reuse else {}, "schema witnesses")
        exact(trace["investigations"], dict(reused=witnesses if reuse else {}, rebuilt=[] if reuse else list(expected),
                                             invalidated=[] if reuse else sorted(expected)), "snapshot witnesses")
        require("fallback" not in trace and trace["ns"] > 0, "trace")
    require(datetime.fromisoformat(selection["evaluated_at"]) <= datetime.fromisoformat(result["time"])
            <= datetime.now(timezone.utc), "clock")
    return pair["sha256"]


def main(root, logs):
    root = root.resolve(strict=True)
    manifest = tree(root)
    expected = pins(root)
    selection = selected(root, manifest)
    times, pins_out = [], {}
    for name in ("cold", "warm"):
        pair, raw = load(logs / (name + ".json"))
        semantic = check(root, manifest, selection, expected, pair, name == "warm")
        pins_out[name] = dict(raw=raw, semantic=semantic, full_ns=pair["full"]["ns"], trial_ns=pair["shadow"]["ns"])
        times.append(datetime.fromisoformat(pair["result"]["time"]))
        shared = dict(pair["result"])
        del shared["time"]
        if name == "cold":
            baseline = pair["context"], shared
        else:
            exact([pair["context"], shared], baseline, "cold versus warm")
    require(times[0] < times[1], "no distinct clock check")
    exact(tree(root), manifest, "tree changed")
    print(json.dumps(pins_out, sort_keys=True))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
