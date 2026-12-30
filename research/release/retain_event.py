"""Retain an existing selection and check two offline replays against external pins."""

from pathlib import Path
import json
import os
import re
import sys

from . import offline_candidate as offline
from .distribution import project
from .combined_traces import ARCHIVE
from .candidate_verification import selected, exercise
from .first_edition import Edition, read, require


def binding(raw, expected, log):
    require(offline.pin(raw) == expected, "untrusted handoff")
    fields = ("source", "candidate", "report", "manifest", "kit", "traces")
    entry = json.loads(raw)
    public = () if entry["run"] == "local-rehearsal" else ("distribution", "distribution_manifest", "proof")
    require(offline.canonical(entry) == raw and set(entry) == {*fields, *public, "run", "log"},
            "unexpected handoff")
    for k in fields + public:
        length = 40 if k in fields[:2] else 64
        require(re.fullmatch("[0-9a-f]{%d}" % length, entry[k]) and entry[k] != "0"*length,
                "invalid identity")
    require(entry["source"] != entry["candidate"] and entry["log"] == offline.pin(log),
            "different source or log")
    run = entry["run"]
    if run != "local-rehearsal":
        require(re.fullmatch("software-commons/measurement-index/actions/runs/[1-9][0-9]*/attempts/[1-9][0-9]*",
                             run), "unexpected run")
        line = "verified selected " + " ".join(entry[k] for k in fields)
        markers = [s for s in log.decode().splitlines() if re.search(r"(?:^|\s)verified (selected|development) ", s)]
        require(len(markers) == 1 and re.fullmatch(r"(?:\S+Z )?" + re.escape(line), markers[0]),
                "missing or ambiguous event verification")
        expected_line = "distribution " + " ".join(entry[k] for k in public)
        lines = [s for s in log.decode().splitlines() if re.match(r"^(?:\S+Z )?distribution ", s)]
        require(len(lines) == 1 and re.fullmatch(r"(?:\S+Z )?" + re.escape(expected_line), lines[0]),
                "missing or ambiguous distribution")
    else:
        require(bool(log), "missing rehearsal record")
    return entry


def outside(destination, *inputs):
    require(not any(destination.resolve().is_relative_to(path.resolve())
                    for path in (*inputs, offline.ROOT)), "use external output")


def retain(root, handoff, trusted, log, policy, interpretation, engine, wheels, git_deb, reference, destination):
    outside(destination, root, policy, interpretation, engine, wheels, reference)
    baseline = read(reference.resolve(), "foundation.zip")
    require(offline.pin(baseline) == ARCHIVE, "wrong reference")
    raw, evidence = handoff.read_bytes(), log.read_bytes()
    event = binding(raw, trusted, evidence)
    base, head = event["source"], event["candidate"]
    tree = selected(root, base, head, event["report"])
    revisions = dict(index=base, interpretation=offline.POLICY, **offline.PINS)
    files = {name: (wheels / name).read_bytes() for name in offline.WHEELS}
    require(offline.hashes(files) == offline.WHEELS, "wheel drift")
    files["git.deb"] = git_deb.read_bytes()
    require(offline.pin(files["git.deb"]) == offline.GIT, "git package drift")
    for name, path in dict(index=root, policy=policy, interpretation=interpretation, engine=engine).items():
        files[name + ".pack"] = offline.pack(path, revisions[name])
    files["inputs.json"] = offline.canonical(revisions)
    files["worker.py"] = offline.WORKER.read_bytes()
    selection = {Path(name).name: read(root, name) for name in Edition.OUTPUTS}
    selection.update({"candidate.pack": offline.pack(root, head, base),
                      "handoff.json": raw, "verification.log": evidence})
    require(selected(root, base, head, event["report"]) == tree, "checkout drift")
    record = dict(image=offline.IMAGE, options=offline.LIMITS, inputs=offline.hashes(files),
                  selection=offline.hashes(selection), driver=offline.pin(Path(offline.__file__).read_bytes()),
                  retention=offline.pin(Path(__file__).read_bytes()), handoff=trusted, tree=tree,
                  source=base, candidate=head, report=event["report"], approval=None)
    destination.mkdir()
    offline.store(destination / "inputs", files)
    offline.store(destination / "selection", selection)
    offline.store(destination / "reference", {"foundation.zip": baseline})
    saved = offline.canonical(record)
    (destination / "retained.json").write_bytes(saved)
    return offline.pin(saved)


def replay(directory, trusted, handoff, destination, reviewed=None):
    outside(destination, directory)
    reference = directory / "reference"
    offline.restore(reference, {"foundation.zip": ARCHIVE})
    raw = (directory / "retained.json").read_bytes()
    require(offline.pin(raw) == trusted, "wrong retention pin")
    record = json.loads(raw)
    require(record["retention"] == offline.pin(Path(__file__).read_bytes())
            and record["handoff"] == handoff, "different retention method or handoff")
    selection = offline.restore(directory / "selection", record["selection"])
    event = binding(selection["handoff.json"], handoff, selection["verification.log"])
    require((reviewed is None) == (event["run"] == "local-rehearsal"), "expected advance review copy")
    if reviewed is not None:
        approved_bytes = reviewed.read_bytes()
        require(offline.pin(approved_bytes) == event["distribution"], "different advance review copy")
    require(all(record[k] == event[k] for k in ("source", "candidate", "report")),
            "retained identity mismatch")
    offline.rebuild(directory, trusted, destination)
    distribution = None
    for label in ("first", "second"):
        folder = destination / label
        kit = read(folder, "consumer.zip")
        require(offline.pin(kit) == event["kit"], "wrong kit")
        manifest = read(folder, "candidate.json")
        require(offline.pin(manifest) == event["manifest"] and json.loads(manifest)["selection"] ==
                {key: offline.pin(selection[Path(key).name]) for key in Edition.OUTPUTS},
                "different retained selection")
        if event["run"] != "local-rehearsal":
            data, proof = project(kit, event["source"], event["candidate"], record["tree"],
                                  event["report"], event["manifest"], event["kit"])
            require(data == approved_bytes and offline.pin(proof) == event["proof"]
                    and json.loads(proof)["distribution_manifest"] == event["distribution_manifest"],
                    "different distribution")
            current = {"distribution.zip": data, "event.json": proof}
            require(distribution is None or distribution == current, "different distribution copies")
            distribution = current
            offline.store(destination / (label + "-distribution"), current)
    traces = exercise(destination / "first", reference, event["source"], event["candidate"],
                      event["report"], event["manifest"], record["tree"], destination / "traces.json")
    require(traces == event["traces"], "different event traces")
    result = offline.canonical(dict(run=event["run"], handoff=handoff, retained=trusted, traces=traces,
                                    reproduction=offline.pin(read(destination, "reproduction.json")),
                                    distribution=offline.hashes(distribution) if distribution else None,
                                    approval=None))
    (destination / "comparison.json").write_bytes(result)
    return offline.pin(result)


if __name__ == "__main__":
    os.environ["GIT_OPTIONAL_LOCKS"] = "0"
    mode, *args = sys.argv[1:]
    if mode == "retain":
        print("retained", retain(Path(args[0]).resolve(), Path(args[1]), args[2], *map(Path, args[3:])))
    elif mode == "replay":
        print("compared", replay(Path(args[0]).resolve(), args[1], args[2], Path(args[3]).resolve(),
                                 *map(Path, args[4:])))
    else:
        raise ValueError("expected retain or replay")
