"""Recheck the packaged reader and external host with site imports disabled."""

from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

HOST = "80d095d1297b12ad8cb3efb5ddd6ce7fea0f630562a5952cb079eaef13403021"
LIBRARY = "2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def verified(path, pin):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == pin, path.name)
    return raw


def check(folder, report, expected, temp):
    require(sys.flags.isolated and sys.flags.no_site, "use -I -S")
    data = json.loads(verified(report, expected))
    require(data["host"] == HOST and data["library"] == LIBRARY, "wrong installation")
    lib, host = temp / "library.zip", temp / "recorded.py"
    lib.write_bytes(verified(folder / "library.zip", LIBRARY))
    host.write_bytes(verified(Path(__file__).resolve().parents[2] / "measurement/recorded.py", HOST))
    sys.path[:0] = [str(lib), str(temp)]
    import recorded
    from commons_engine import Engine, digest, encode

    package = folder / "foundation.zip"
    verified(package, data["archive"])
    engine, _ = Engine.open_product(package, sha256=data["document"])
    installation = digest(encode(dict(library=LIBRARY, host=HOST)))
    actions = {r["case"]["operation"]: r["case"]["inputs"] for r in data["runs"]
               if r["case"]["case"] == "positive"}
    require(len(actions) == 7 and len(data["guards"]) == 28, "scope")
    for row in data["runs"]:
        case = row["case"]
        result = engine.run(case["operation"], **case["inputs"])
        require(encode(result) == encode(row["response"]), "trace drift")
    for label, answer in data["guards"].items():
        operation, basis = label.split("/")
        actual = recorded.read(operation, encode(actions[operation]), purpose="inventory",
                               refresh=lambda: (engine, installation, basis, None, None))
        require(actual["result"] is None and encode(actual) == encode(answer), "guard drift")
    require(Path(recorded.__file__) == host, "different host")
    for name, module in tuple(sys.modules.items()):
        if name.split(".")[0] in {"measurement", "commons_engine"}:
            require(Path(module.__file__).is_relative_to(lib), "unexpected import " + name)
    print("Isolated library reproduced 28 traces and 28 refusals.")


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        check(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(temp).resolve())
