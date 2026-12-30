"""Isolated synthetic host. No real receipts or live evidence. Run with -I -B -S."""

from dataclasses import replace
from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

LIBRARY = "2fe805193ff8fdf082d8a22921d354e34c990d3b72caf9f602db98c489ed7772"
EXAMPLES = "4b70fdd97f0c961a5db3bf30324ecc3cef0cd60bbdf22bfb64250b9f4bb708ec"
BASELINE = "439c362db1f823bbb1282e1edd4e37c86d68eb6d5fb59da9139a15fbf660303f"


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def pin(path, expected):
    check(sha256(path.read_bytes()).hexdigest() == expected, "changed " + path.name)


def exercise(folder, examples, results, tmp, *, report=None, candidate=None):
    library = folder / "library.zip"
    pin(library, LIBRARY)
    pin(examples, EXAMPLES)
    pin(results, BASELINE)
    check(sys.flags.isolated and sys.flags.no_site, "use isolated interpreter")
    sys.path.insert(0, str(library))
    from commons_engine import Approval, digest, encode, package_bytes, parse
    from measurement import admission, reference_reader as reader
    from measurement.product import FILE, Input

    routing = folder / "routing.json"
    combined = report is not None
    raw_route = routing.read_bytes()
    route = parse(raw_route)
    if candidate is not None:
        manifest = folder / "candidate.json"
        pin(manifest, candidate)
        spec = parse(manifest.read_bytes())
        check(combined and spec["approval"] is None and encode(route) == raw_route
              and digest(raw_route) == spec["files"]["routing.json"]
              and route["archive"] == spec["files"]["foundation.zip"]
              and route["knowledge"] == spec["document"]
              and route["common"]["report_sha256"] == report ==
              spec["selection"]["sces/releases/measurement-index-v1/qualification.json"],
              "different candidate")
    elif combined:
        check(encode(route) == raw_route and len(report) == 64
              and all(c in "0123456789abcdef" for c in report)
              and route["common"].pop("report_sha256") == report, "wrong SCES report")
        check(digest(encode(route)) ==
              "81e9868e804c892cc8d83c734aab775bf8491782bd90eaf0f033d4a13c4d4e94", "routing drift")
    else:
        pin(folder / "structure.json", route["structure"])
    path = folder / "foundation.zip"
    pin(path, route["archive"])
    with ZipFile(path) as archive:
        doc = parse(archive.read("knowledge.json"))
        files = {k: archive.read(k) for k in doc["attachments"]}
    with ZipFile(library) as archive:
        manifest = archive.read("library.json")
        check(digest(manifest) == route["implementation"]["sha256"] and route["library"] == LIBRARY,
              "implementation binding")
        for name, expected in parse(manifest)["files"].items():
            check(digest(archive.read(name)) == expected, "library member")
    with ZipFile(examples) as archive:
        samples = parse(archive.read("example/references.json"))
    baseline = parse(results.read_bytes())["examples"]
    profile = parse(files[FILE])
    source = Input(path, route["knowledge"], reader.OWNER, tuple(profile["namespaces"]))
    origin = (("4ad97537b5922c5293682274a81641e8ec163481", "1.0.0-rehearsal.4")
              if combined else (route["source"], route["edition"]))
    if candidate is not None:
        origin = spec["source"], "1.0.0"
    check(digest(encode(doc)) == source.sha256 and (doc["source"], doc["edition"]) == origin,
          "document binding")
    check(len(profile["records"]) == 116 and len(set(route["participants"])) == 40,
          "unexpected scope")
    check(set(route["targets"]) == reader.METHODS.keys(), "missing method")
    for key, entry in profile["records"].items():
        ops = {"inspect"}
        if key in route["participants"]:
            ops.update((reader.CALCULATE, reader.COMPARE))
        check(entry["operations"].keys() == ops, "scope leak")
    if combined:
        return verify_combined(source, route, files, samples, baseline)
    # Change document identity before stipulating any support. Never persist a decision.
    doc["coverage"]["limitations"].append("Synthetic exercise only. No actual authority.")
    for key, item in doc["evidence"].items():
        if key != "mi-local-structure":
            check(item["status"] == "provisional", "expected unselected predecessor")
            item["status"] = "supported"
    at = "2026-12-29T10:15:00Z"
    window = {"from": "2026-12-29T10:00:00Z", "until": "2026-12-29T11:00:00Z"}

    def fixture(name):
        synthetic = tmp / name
        synthetic.write_bytes(package_bytes(doc, files))
        identity = digest(encode(doc))
        check(identity != source.sha256, "unchanged test identity")
        receipt = encode(dict(status="approved", engine="1.1.1", dataset=doc["dataset"],
                              edition=doc["edition"], document=identity, policy="1"*64, report="2"*64,
                              review="3"*64, evidence=digest(encode(doc["evidence"])), **window))
        approval = Approval(receipt, expected_sha256=digest(receipt), replay_at=at)
        return replace(source, path=synthetic, sha256=identity, approval=approval)

    policy = fixture("policy.zip")
    doc["evidence"]["mi-local-structure"].update(status="supported", locator="synthetic:stipulated")
    lab = fixture("stipulated.zip")
    for method, key in route["targets"].items():
        slot = "ref/" + method
        sample = samples[slot]
        body = parse(files["measurement/records/" + key + ".json"])
        check(body["selector"] == slot, "substituted target")
        axes = {v["meaning"] for v in body["design"]["rule"]["conditions"].values()}
        for op, field in ((reader.CALCULATE, "calculation"), (reader.COMPARE, "comparison")):
            packet = sample["packet" if op == reader.CALCULATE else "assessment"]
            raw = encode(packet)
            clock = op == reader.CALCULATE and method == "duration"
            options = dict(use="synthetic", installed={op: route["implementation"]},
                           semantics=[digest(encode(p)) for p in route["semantics"]],
                           computations=[digest(encode(route["implementation"]))], replay_at=at)

            def support(label, revision):
                if revision != 1:
                    return None
                if op == reader.COMPARE:
                    return encode(label)
                if clock:
                    return encode(sample["records"][label])
                return encode(sample["record"] if label == packet["assessment"]["id"]
                              else dict(key=label))

            def run(first, last=None):
                states = iter([first, last or first])
                return reader.read(key, op, raw, refresh=lambda: next(states), resolve_support=support,
                                   understood=axes, system=encode(sample["system"]) if clock else None)

            pending = run((lab, options))
            check(pending["result"] is None and pending["start"]["outcome"] == "unauthorized",
                  "missing scientific decision")
            decision = encode(dict(profile=admission.PROFILE, scope=pending["start"]["scope_sha256"],
                                   decision="approved", review=dict(id="synthetic/review", revision=1,
                                                                    sha256="4"*64), **window))
            approved = dict(options, decision=decision, trusted=digest(decision))
            result = run((lab, approved))
            check("end" in result, str(result["start"].get("issues", [])[:2]))
            check(result["end"]["admission"] == "historical"
                  and encode(result["result"]) == encode(baseline[slot][field]), "reader drift " + slot)
            if clock:
                stopped = run((policy, options))
                issues = stopped["start"]["issues"]
                check(stopped["result"] is None and sum(i["reason"] == "unqualified"
                      for i in issues) == 18, "policy must prevent qualification")
                for changes, outcome in ((dict(computations=[]), "unsupported-computation"),
                                         (dict(semantics=[]), "unsupported-interpretation")):
                    refused = run((lab, approved | changes))
                    check(refused["start"]["outcome"] == outcome and refused["result"] is None, outcome)
                check(run((source, approved))["result"] is None, "grant crossed product")
                withdrawn = run((lab, approved), (lab, options))
                check(withdrawn["end"]["outcome"] == "unauthorized" and withdrawn["result"] is None,
                      "withdrawal leak")
    print("14 synthetic replays, 14 absent decisions and five adverse controls passed")


def verify_combined(source, route, files, samples, baseline):
    """Separate public refusal from private method checks. Never mint a receipt."""
    from commons_engine import digest, encode, parse
    from measurement import reference_reader as reader
    from measurement.product import FILE

    records = parse(files[FILE])["records"]
    bodies = {key: parse(files["measurement/records/" + key + ".json"]) for key in records}
    spec, = (b for b in bodies.values() if b["kind"] == "specification")
    check(route["approval"] is None and len(set(route["targets"].values())) == 7, "scope")

    def claims(k, r):
        return spec["evidence"][f"sces/records/claim/{k}--{r}.json"].encode()

    def forbidden(*args):
        raise ValueError("accessed support before admission")

    omissions = 0
    for method, key in route["targets"].items():
        slot = "ref/" + method
        sample, body = samples[slot], bodies[key]
        check(body["selector"] == slot, "target mismatch")
        axes = {v["meaning"] for v in body["design"]["rule"]["conditions"].values()}
        for op, field in ((reader.CALCULATE, "calculation"), (reader.COMPARE, "comparison")):
            compare = op == reader.COMPARE
            packet = sample["assessment" if compare else "packet"]
            raw = encode(packet)
            system = encode(sample["system"]) if not compare and method == "duration" else None
            options = dict(use="check", installed={op: route["implementation"]},
                           semantics=[digest(encode(p)) for p in route["semantics"]],
                           computations=[digest(encode(route["implementation"]))])
            result = reader.read(key, op, raw, refresh=lambda: (source, options),
                                 resolve_support=forbidden, understood=axes, system=system)
            start = result["start"]
            check(result["result"] is None and "end" not in result
                  and start["outcome"] == "unauthorized"
                  and start["inspection"]["capability"] == "features-present"
                  and {i["reason"] for i in start["issues"]} ==
                  {"no-receipt", "no-trusted-decision", "unqualified"}, slot + " authority")
            closure = start["inspection"]["dependencies"]
            check([r["record"]["body"] for r in closure
                   if r["record"]["entry"]["kind"] == "specification"] == [spec],
                  "wrong specification")

            def support(label, revision):
                if revision != 1:
                    return None
                if compare:
                    return encode(label)
                if system:
                    return encode(sample["records"][label])
                return encode(sample["record"] if label == packet["assessment"]["id"]
                              else dict(key=label))

            def trial(resolve=claims, local=support, meanings=axes):
                return reader._evaluate(body, op, raw, digest(raw), resolve_claim=resolve,
                                        resolve_support=local, understood=meanings, system=system)

            check(encode(trial()) == encode(baseline[slot][field]), slot + " result")
            for missing in (trial(resolve=lambda *_: None), trial(local=lambda *_: None)):
                check(missing["outcome"] == "insufficient-evidence" if compare
                      else missing["status"] == "insufficient", slot + " evidence")
            if compare:
                for axis in axes:
                    omissions += 1
                    check(trial(meanings=axes - {axis})["outcome"] == "unsupported-interpretation",
                          axis)
    check(omissions == 37, "design scope")
    print("14 public refusals, 14 private replays, 28 evidence gaps and all axis omissions passed")


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        if sys.argv[1:2] == ["--candidate"]:
            exercise(*map(Path, sys.argv[4:]), Path(temp), report=sys.argv[2], candidate=sys.argv[3])
        else:
            combined = sys.argv[1:2] == ["--combined"]
            exercise(*map(Path, sys.argv[3:] if combined else sys.argv[1:]), Path(temp),
                     report=sys.argv[2] if combined else None)
