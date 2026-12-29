"""Ask the pinned SCES registry to assess reviewed candidate claims before selection."""

from datetime import datetime, timezone
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

VALIDATOR = "d9cc54c045722a9449f9dcdecfa0c1a73f15e7cf14a27e8b79b56cce6157822f"
BUNDLE = "14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce"


def load_policy(policy):
    path = (policy / "tools/sces/validate.py").resolve(strict=True)
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != VALIDATOR:
        raise ValueError("unexpected SCES validator")
    spec = spec_from_file_location("measurement_sces", path)
    module = module_from_spec(spec)
    # Execute only the exact reviewed validator bytes, never a cached module.
    exec(compile(raw, str(path), "exec"), module.__dict__)
    if module.policy_bundle() != BUNDLE:
        raise ValueError("unexpected SCES bundle")
    return module


def eligible(registry, now):
    candidates = []
    for key, state in sorted(registry.dispositions.items()):
        if (key[0] == "claim" and state["verification"] == "independently-reviewed"
                and state["evidence"] == "supported"):
            registry.check_eligibility(key, now)
            candidates.append(key)
    return candidates


def check(root, policy):
    module = load_policy(policy)
    now = datetime.now(timezone.utc)
    registry = module.Registry(root, BUNDLE, now, repository="software-commons/measurement-index")
    return eligible(registry, now)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("supply the pinned SCES checkout")
    keys = check(Path(__file__).resolve().parents[1], Path(sys.argv[1]))
    for _, name, revision in keys:
        print(f"{name} r{revision}")
    print(f"{len(keys)} currently eligible candidates. No selection or release decision.")
