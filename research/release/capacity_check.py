"""Serial, isolated reader measurements for an independently verified ZIP."""

from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

from ..disconnected import IMAGE, OPTIONS
from .reader_limits import LIBRARY, LIMITS, check, pin
from . import domain_limits

DRIVER = Path(__file__).with_name("reader_limits.py")
WORKER = """import io,zipfile,sys,os
os.chdir('/tmp')
with zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read())) as z:
 z.extractall()
os.execv(sys.executable,[sys.executable,'-I','-B','-S','test.py','distribution.zip',*sys.argv[1:]])"""


def config(driver, expected):
    return dict(image=IMAGE, options=OPTIONS, worker=WORKER, driver=pin(driver), distribution=expected)


def confirm(raw, name, expected, *, domain=False):
    row = json.loads(raw)
    library = domain_limits.DOMAIN if domain else LIBRARY
    check(row["case"] == name and row["distribution"] == expected and row["library"] == library
          and row["peak_kib"] > 0 and row["approval"] is None, "wrong observation")
    if name == "lookup":
        check(all(row[k] > 0 for k in ("import_ns", "validate_ns", "lookup_ns")), "missing timing")
        return
    limit, refusal = (domain_limits.LIMITS if domain else LIMITS)[name]
    if domain:
        oracle = DRIVER.with_name("domain-expected-166.json").read_bytes()
        check(pin(oracle) == "e1ff3888fa8caa59efc6a19949c81e49ee447ee8bc6f2f1694f51adb84fcc4d5",
              "different covariance predictions")
        predictions = json.loads(oracle)
        check(row["system"] == predictions["system"] and row["python"].startswith("3.12.16 "),
              "different domain environment")
        if name in LIMITS:
            path = DRIVER.with_name("limits-observation") / (name + ".json")
            prior = json.loads(path.read_bytes())["trials"]
        else:
            prior = predictions["cases"][name]
        for actual, wanted in zip(row["trials"], prior, strict=True):
            check(all(actual[k] == wanted[k] for k in ("n", "request", "size", "output", "error")),
                  "different domain observation")
    for item, target in zip(row["trials"], (limit-1, limit, limit+1), strict=True):
        check(item["n"] == target and item["elapsed_ns"] > 0 and item["cpu_ns"] > 0, "wrong trial")
        if target <= limit:
            check(item["error"] is None, "unexpected refusal")
        else:
            check(item["error"].split(": ")[-1] == refusal, "wrong refusal")


def run(archive, expected, destination, *, domain=False):
    check(not destination.resolve().is_relative_to(DRIVER.resolve().parents[2]), "external output required")
    data = archive.read_bytes()
    check(pin(data) == expected, "different distribution")
    driver = (Path(domain_limits.__file__) if domain else DRIVER).read_bytes()
    settings = config(driver, expected)
    stream = BytesIO()
    with ZipFile(stream, "w") as inputs:
        inputs.writestr("distribution.zip", data)
        inputs.writestr("test.py", driver)
        if domain:
            helper = DRIVER.read_bytes()
            inputs.writestr(DRIVER.name, helper)
            settings["helper"] = pin(helper)
    destination.mkdir()
    (destination / "config.json").write_bytes(json.dumps(settings, sort_keys=True).encode())
    for name in (domain_limits.LIMITS if domain else ("lookup", *LIMITS)):
        result = subprocess.run(["docker", "run", *OPTIONS, "-i", IMAGE, "python", "-I", "-B", "-S",
                                 "-c", WORKER, expected, name], input=stream.getvalue(), capture_output=True)
        if result.returncode or result.stderr:
            (destination / (name + ".err")).write_bytes(result.stderr)
            raise ValueError("incomplete probe " + name)
        confirm(result.stdout, name, expected, domain=domain)
        (destination / (name + ".json")).write_bytes(result.stdout)
        print(name, pin(result.stdout), flush=True)


if __name__ == "__main__":
    domain = sys.argv[1:2] == ["--domain"]
    archive, expected, destination = sys.argv[2:] if domain else sys.argv[1:]
    run(Path(archive), expected, Path(destination), domain=domain)
