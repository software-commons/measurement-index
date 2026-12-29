from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from commons_engine import DataError, UnsupportedOperation, digest, encode, parse
from measurement import admission, dependency_operations as route
from research.admission_example import Clock, grant, request, stamp
from research.limits_example import pin
from research.product_example import PROGRAM, SYSTEM


def rebind(args, plan):
    raw = encode(plan)
    return dict(args, plan=raw, expected=digest(raw))


def authorize(args):
    scope = route.admit(**args)["scope_sha256"]
    decision = dict(profile=route.PROFILE, scope=scope, decision="approved",
                    review=pin("independent"), until=stamp("11:00:00"))
    decision["from"] = stamp("10:00:00")
    raw = encode(decision)
    return dict(args, decision=raw, trusted=digest(raw))


class RoutedOperations(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        for module in ("commons_engine.package", "measurement.dependency_operations", "measurement.admission"):
            self.enterContext(patch(module + ".datetime", Clock))
        self.enterContext(patch.object(Clock, "instant", stamp("10:30:00")))

    def fixture(self, case="undeclared", replay=None):
        args = request(self.root, case, replay)
        foundation, _, consumer = args["inputs"]
        self.target = foundation.sha256 + "/" + SYSTEM
        self.owner = consumer.sha256 + "/" + PROGRAM
        args["installed"] = {(self.target, "estimate"): pin("estimate-reader"),
                             (self.target, "derive"): pin("derive-reader"),
                             (self.owner, "derive"): pin("owner-reader")}
        return rebind(args, dict(profile=route.PROFILE, root=self.owner,
                                 calls={self.target: ["estimate"], self.owner: ["derive"]}))

    def test_separate_readers(self):
        self.assertEqual(admission.admit(**request(self.root, "undeclared"))["outcome"],
                         "unsupported-interpretation")
        args = authorize(self.fixture())
        start = route.admit(**args)
        self.assertEqual(start["admission"], "active")
        self.assertEqual(route.finish(start, **args)["outcome"], "admitted")
        self.assertEqual(len(start["scope"]["packages"]), 3)
        self.assertEqual(len(start["scope"]["targets"]), 2)
        absent = route.admit(**dict(args, installed={}))
        self.assertEqual(absent["outcome"], "unsupported-interpretation")
        self.assertEqual(len(parse(encode(absent))["absent"]), 2)
        self.assertEqual(route.admit(**dict(args, computations=set()))["outcome"], "unsupported-computation")
        self.assertEqual(route.admit(**dict(args, semantics=set(), computations=set()))["outcome"],
                         "unsupported-interpretation")
        inputs = list(args["inputs"])
        inputs[1] = replace(inputs[1], approval=None)
        self.assertEqual(route.finish(start, **dict(args, inputs=inputs))["outcome"], "unauthorized")
        installed = dict(args["installed"])
        installed[self.target, "estimate"] = pin("replacement")
        changed = dict(args, installed=installed, raw=b"changed")
        self.assertEqual(route.admit(**changed)["issues"][-1]["reason"], "different-scope")
        self.assertEqual(route.finish(start, **authorize(changed))["issues"][0]["reason"], "changed-during-use")

    def test_multiple_operations_and_plan_substitution(self):
        args = authorize(self.fixture("ready"))
        plan = parse(args["plan"])
        plan["calls"][self.target] = ["derive", "estimate"]
        with self.assertRaisesRegex(DataError, "different operation plan"):
            route.admit(**dict(args, plan=encode(plan)))
        changed = rebind(args, plan)
        self.assertEqual(route.admit(**changed)["issues"][-1]["reason"], "different-scope")
        active = route.admit(**authorize(changed))
        self.assertEqual(active["admission"], "active")
        self.assertEqual(set(active["scope"]["targets"][0]["readers"]), {"derive", "estimate"})
        plan["calls"][self.target] = ["unknown"]
        self.assertEqual(route.admit(**rebind(args, plan))["outcome"], "unsupported-interpretation")

    def test_invalid_plans(self):
        args = self.fixture()
        for mode in ("exclude", "extra", "root", "duplicate", "unordered", "empty"):
            plan = parse(args["plan"])
            calls = plan["calls"]
            if mode == "exclude":
                del calls[self.target]
            elif mode == "extra":
                calls[args["inputs"][1].sha256 + "/" + PROGRAM] = ["estimate"]
            elif mode == "root":
                calls[self.owner] = ["estimate"]
            else:
                calls[self.target] = {"duplicate": ["estimate"] * 2,
                                      "unordered": ["estimate", "derive"], "empty": []}[mode]
            with self.subTest(mode=mode), self.assertRaises(DataError):
                route.admit(**rebind(args, plan))
        with self.assertRaises(UnsupportedOperation):
            route.admit(**rebind(args, dict(parse(args["plan"]), profile="future")))

    def test_cross_profile_and_receipt_boundaries(self):
        args = self.fixture("ready")
        other = grant(request(self.root))
        with self.assertRaises(DataError):
            route.admit(**dict(args, decision=other["decision"], trusted=other["trusted"]))
        for case in ("gap", "conflict"):
            self.assertEqual(route.admit(**self.fixture(case))["outcome"], "unauthorized")
        past = authorize(self.fixture(replay=stamp("10:15:00")))
        self.assertEqual(route.admit(**past)["admission"], "historical")
        self.assertEqual(route.admit(**dict(past, replay_at=None))["outcome"], "unauthorized")
        args = authorize(self.fixture())
        start = route.admit(**args)
        Clock.instant = stamp("11:00:00")
        self.assertEqual(route.finish(start, **args)["outcome"], "unauthorized")
