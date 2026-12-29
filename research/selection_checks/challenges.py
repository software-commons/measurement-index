"""Adverse active selections in a fresh unconnected checkout."""
import json
from pathlib import Path
import sys

from research.selection_lab import CLAIMS, REPORT, SELECTION, digest, prepare, require
from research.selection_withdrawal import ADVISORY
from research.shadow import Session

BASE = "729f7a9e3fcfe2ad7eb83f88a8e5fb6fa430b158"
PINS = {
    SELECTION: "8adec3e81fa0a04c92ae0eee25d783f5285fa1dc2e10a9b78bc8107000ff1672",
    REPORT: "578c4c8aac01ffea96389d0979bab239ead976609ee0f6f3bd5c09c5370ba0df",
    CLAIMS: "7612e859a96f6882b4f151d5e1ee557e9bedb5d5c3816960fb0022ee780fee96",
    ADVISORY: "940ce45b1f16c45c0c96bdca21a2c07115cd835f7d30109afd8cf122bfbbf1f7",
}


def challenge(selected, withdrawn, policy, destination):
    destination.mkdir()
    root = destination / "disposable"
    prepare(root)
    for path, pin in PINS.items():
        source = withdrawn if path == ADVISORY else selected
        data = (source / path).read_bytes()
        require(digest(data) == pin, "wrong fixture input " + path)
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        with (root / path).open("xb") as stream:
            stream.write(data)
    session = Session(investigations=True, selection_pin=PINS[SELECTION])

    def reject(name, expected):
        pair = session.compare(root, policy, BASE)
        raw = json.dumps(pair, sort_keys=True, separators=(",", ":")).encode()
        (destination / (name + ".json")).write_bytes(raw)
        result = pair["result"]
        require(not result["ok"] and result["error"][1] == expected
                and result == pair["alternate"] and "builds" not in result
                and session.previous is None and session.decisions is None
                and not pair["shadow"]["witnesses"], "wrong rejection " + name)
        print(name, expected, digest(raw), flush=True)

    reject("withdrawn", "withdrawn-release: mi-local-rehearsal")
    with (root / CLAIMS).open("ab") as stream:
        stream.write(b" ")
    reject("changed", "artifact-digest: " + CLAIMS)
    (root / CLAIMS).rename(root / "omitted.json")
    reject("incomplete", "incomplete-release: mi-local-rehearsal")


if __name__ == "__main__":
    challenge(*(Path(arg).resolve() for arg in sys.argv[1:]))
