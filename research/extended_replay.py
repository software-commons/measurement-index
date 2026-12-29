"""Verify the pinned app before import and compare isolated results to prior reviews."""

from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

READER = "4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec"
OUTPUT = "439c362db1f823bbb1282e1edd4e37c86d68eb6d5fb59da9139a15fbf660303f"
INSPECTION = "ff86732309cde3e26569947db264434b1d2139bf5cdd6d57acdc687f53b50fd2"
DESIGN = "aa6cd2c52eac35cecd24940b49ae6e1c300052abd48e2e038e528cfb45a27139"
DURATION = "3d8b7750c72dfcccae6c1791bcb95c378ec5f7ba4cf6fd4ce709c9884213b876"
FINITE = "00860f59daeea37235dcbe2bf93c65ed2167bb7b74e7c0c89510ece0c114c61d"


def main(reader, base, archive, ledger):
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("use -I -B -S")
    with TemporaryDirectory() as folder:
        root = Path(folder).resolve()
        app, data, rows = (root / name for name in ("app.zip", "data.zip", "rows.json"))
        raw = reader.read_bytes()
        if sha256(raw).hexdigest() != READER:
            raise ValueError("wrong extended application")
        app.write_bytes(raw)
        sys.path.extend([str(app), str(Path(__file__).resolve().parents[1])])
        from research import reader_replay as prior
        from research.reader_replay import check, verified, pin, imports
        from commons_engine import encode, parse
        data.write_bytes(verified(archive, prior.ARCHIVE))
        rows.write_bytes(verified(ledger, prior.ROWS))
        from io import BytesIO
        with ZipFile(BytesIO(verified(base, prior.READER))) as old, ZipFile(app) as new:
            for name in old.namelist():
                if name not in ("kit.json", "README.md"):
                    target = "inspection.py" if name == "__main__.py" else name
                    check(old.read(name) == new.read(target), "changed historical member " + target)

        cmd = [sys.executable, "-I", "-B", "-S", str(app), str(data)]
        raw = subprocess.check_output(cmd, cwd=root)
        check(sha256(raw).hexdigest() == OUTPUT, "changed application output")
        answer = parse(raw)
        check(pin(answer["inspection"]) == INSPECTION, "changed historical inspection")
        data.write_bytes(b"wrong foundation")
        rejected = subprocess.run(cmd, cwd=root, capture_output=True)
        check(rejected.returncode != 0 and not rejected.stdout and
              b"different candidate" in rejected.stderr, "wrong foundation accepted")
        data.write_bytes(verified(archive, prior.ARCHIVE))

        from research import design_checks, elapsed_checks, finite_checks
        from research.reference_replay import FAMILIES
        designs = design_checks.verify(data, rows)
        duration = elapsed_checks.verify(data, rows)
        finite = finite_checks.verify(data, rows)
        check((pin(designs), pin(duration), pin(finite)) == (DESIGN, DURATION, FINITE),
              "different laboratory replay")
        expected = {}
        for prefix, name in FAMILIES.items():
            slot = "ref/" + name
            cases = duration if prefix == "d" else finite
            expected[slot] = dict(comparison=designs["references"][slot]["cases"]["agree"]["result"],
                                  calculation=cases["cases"][prefix + "1"]["result"])
        check(answer == dict(inspection=answer["inspection"], synthetic=True,
                             examples=expected, approval=None), "different worked examples")
        loaded = imports(app)
        check({"measurement.design", "measurement.elapsed", "measurement.finite"} <= set(loaded),
              "missing adapters")
        verified(app, READER)
        verified(data, prior.ARCHIVE)
        verified(rows, prior.ROWS)
        sys.stdout.buffer.write(encode(dict(reader=READER, output=OUTPUT, modules=loaded,
                                            design=DESIGN, duration=DURATION, finite=FINITE,
                                            authority=None, synthetic=True)))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
