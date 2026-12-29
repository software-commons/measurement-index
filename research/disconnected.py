"""Rebuild the inspection artifacts twice from Git objects in separate offline containers."""
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

IMAGE = "python@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76"
PINS = dict(policy="ab26f278422772f2d9e5d4dd016407d14372a710",
            engine="a86b40ced8a6c064b47033a14bcfcbd16f16a35f")
WHEELS = {
    "attrs-26.1.0-py3-none-any.whl": "c647aa4a12dfbad9333ca4e71fe62ddc36f4e63b2d260a37a8b83d2f043ac309",
    "jsonschema-4.10.3-py3-none-any.whl": "443442f9ac2fdfde7bc99079f0ba08e5d167fc67749e9fc706a393bc8857ca48",
    "pyrsistent-0.20.0-cp312-cp312-manylinux_2_17_x86_64.manylinux2014_x86_64.whl":
        "b14decb628fac50db5e02ee5a35a9c0772d20277824cfe845c8a8b717c15daa3",
}
EXPECTED = {
    "foundation.zip": "815480e1575182a2faea5ac686ca72d2594d56774e7a47d860dddf80f2cf898b",
    "rows.json": "e963c4ff53fc4e725c4ef73778d5146348300558d6f57e4bd53383b0dcf143ba",
    "reader.zip": "a5ef96efb6f4ffa499ee966a9423f184d91cb971df079143ffc4b7db5997fbd2",
    "extended.zip": "4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec",
    "examples": "439c362db1f823bbb1282e1edd4e37c86d68eb6d5fb59da9139a15fbf660303f",
    "replay": "ff86732309cde3e26569947db264434b1d2139bf5cdd6d57acdc687f53b50fd2",
}
EXTRA = {"previous.zip", "build.json", "environment.json"}
OPTIONS = ["--rm", "--pull=never", "--platform=linux/amd64", "--network=none",
           "--read-only", "--tmpfs=/tmp:rw,size=256m,mode=1777", "--cap-drop=ALL",
           "--security-opt=no-new-privileges", "--user=65534:65534", "--pids-limit=32",
           "--cpus=0.5", "--memory=512m", "--memory-swap=512m", "--label=project=measurement-index"]
RUNNER = """
import io, json, os, subprocess, sys, tarfile, zipfile
from pathlib import Path
root = Path('/tmp') / sys.argv[1]
root.mkdir()
os.chdir(root)
with zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read())) as inputs:
    for name in inputs.namelist():
        if name.endswith('.tar'):
            with tarfile.open(fileobj=io.BytesIO(inputs.read(name))) as src:
                src.extractall(name[:-4], filter='data')
        else:
            Path(name).write_bytes(inputs.read(name))
subprocess.run([sys.executable, '-I', '-B', '-m', 'pip', 'install', '--no-index',
                '--disable-pip-version-check', '--no-cache-dir', '--no-compile', '--no-deps',
                '--target=deps', *map(str, sorted(root.glob('*.whl')))], stdout=sys.stderr, check=True)
os.environ['PYTHONPATH'] = str(root/'engine') + ':' + str(root/'deps')
def run(*args):
    return subprocess.check_output([sys.executable, '-B', *args], cwd='index')
Path('environment.json').write_text(json.dumps(dict(python=sys.version, platform=sys.platform,
    pip=subprocess.check_output([sys.executable,'-I','-m','pip','--version'],text=True).strip())))
Path('build.json').write_bytes(run('-m','research.scoped_package','../policy','../foundation.zip',
                                  '../previous.zip','../rows.json'))
run('-m','research.consumer_kit','../foundation.zip','../engine','../reader.zip')
run('-m','research.extended_kit','../reader.zip','../foundation.zip','../extended.zip')
for reader, output in [('reader','replay'), ('extended','examples')]:
    Path(output).write_bytes(run('-I','-S','../'+reader+'.zip','../foundation.zip'))
with zipfile.ZipFile(sys.stdout.buffer, 'w') as z:
    for path in sorted(root.iterdir()):
        if path.is_file() and path.suffix in {'.zip','.json',''}:
            z.writestr(path.name,path.read_bytes())
"""


def hashes(files):
    return {key: hashlib.sha256(data).hexdigest() for key, data in files.items()}


def inputs(policy, engine, wheels):
    repo = Path(__file__).resolve().parents[1]
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    commits = dict(index=head, **PINS)
    files = {key: (wheels / key).read_bytes() for key in WHEELS}
    if hashes(files) != WHEELS:
        raise ValueError("wheel drift")
    for name, path in dict(index=repo, policy=policy, engine=engine).items():
        files[name + ".tar"] = subprocess.check_output(
            ["git", "--no-replace-objects", "archive", "--format=tar", commits[name]], cwd=path)
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name, data in files.items():
            z.writestr(name, data)
    return commits, hashes(files), stream.getvalue()


def check(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if sorted(z.namelist()) != sorted(EXPECTED.keys() | EXTRA):
            raise ValueError("output inventory")
        files = {key: z.read(key) for key in z.namelist()}
    if hashes({key: files[key] for key in EXPECTED}) != EXPECTED:
        raise ValueError("inspection drift")
    return files


def rebuild(policy, engine, wheels, target):
    target.mkdir()
    previous = None
    for label in ("first", "second-clean"):
        commits, pins, data = inputs(policy, engine, wheels)
        raw = subprocess.check_output(["docker", "run", *OPTIONS, "-i", IMAGE,
                                       "python", "-I", "-B", "-c", RUNNER, label], input=data)
        files = check(raw)
        current = commits, pins, files
        if previous is not None and previous != current:
            raise ValueError("different rebuild")
        previous = current
        directory = target / label
        directory.mkdir()
        for key, contents in files.items():
            (directory / key).write_bytes(contents)
    report = dict(scope="inspection only", builds=2, image=IMAGE, options=OPTIONS,
                  commits=commits, inputs=pins, outputs=hashes(files),
                  runtime=json.loads(files["environment.json"]),
                  driver=hashes({"research/disconnected.py": Path(__file__).read_bytes()}))
    (target / "manifest.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n",
                                           encoding="utf-8", newline="\n")


if __name__ == "__main__":
    rebuild(*map(Path, sys.argv[1:]))
