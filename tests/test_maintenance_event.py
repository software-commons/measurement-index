"""Functional tests and refusal controls for the documentation-only route."""
from copy import deepcopy
import importlib.util
from pathlib import Path
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "maintenance_event", ROOT / "research/release/maintenance_event.py")
route = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(route)
BASE, TIP, HEAD = route.MAINTAINED, "1"*40, "2"*40
REF = "refs/heads/main"
QUEUE = "refs/heads/gh-readonly-queue/main/pr-178-test"
REPO = {"full_name": "software-commons/measurement-index"}


def examples():
    yield ("pull_request", "refs/pull/178/merge", dict(
        repository=REPO, number=178, action="synchronize", pull_request=dict(
            base=dict(ref="main", sha=BASE, repo=REPO), head=dict(sha=TIP, repo=REPO))))
    yield ("merge_group", QUEUE, dict(repository=REPO, action="checks_requested",
        merge_group=dict(base_ref=REF, base_sha=BASE, head_ref=QUEUE, head_sha=HEAD)))
    yield ("push", REF, dict(repository=REPO, ref=REF, before=BASE, after=HEAD,
                             created=False, deleted=False, forced=False))


class Maintenance(unittest.TestCase):
    def test_event_binding(self):
        for name, ref, event in examples():
            with self.subTest(event=name):
                self.assertEqual(route.event(name, event, ref, HEAD, [BASE, TIP]), TIP)
                for parents in ([route.SELECTED, TIP], [BASE], [TIP, BASE], [BASE, TIP, HEAD], [BASE, "0"*40]):
                    with self.assertRaises(ValueError):
                        route.event(name, event, ref, HEAD, parents)
                for bad in ("", "0"*40, HEAD[:-1], "other"):
                    with self.assertRaises(ValueError):
                        route.event(name, event, ref, bad, [BASE, TIP])
                for wrong, target in ((name, "refs/heads/other"), ("workflow_dispatch", ref)):
                    with self.assertRaises(ValueError):
                        route.event(wrong, event, target, HEAD, [BASE, TIP])
                with self.assertRaises(ValueError):
                    route.event(name, event | {"repository": {"full_name": "other"}},
                                ref, HEAD, [BASE, TIP])

    def test_mismatched_payloads(self):
        fields = {
            "pull_request": ("number", "action", "pull_request.base.sha", "pull_request.base.ref",
                             "pull_request.head.sha", "pull_request.head.repo.full_name"),
            "merge_group": ("action", "merge_group.base_ref", "merge_group.base_sha",
                            "merge_group.head_ref", "merge_group.head_sha"),
            "push": ("ref", "before", "after", "created", "deleted", "forced"),
        }
        for name, ref, event in examples():
            for key in fields[name]:
                value = deepcopy(event)
                row = value
                *parents, field = key.split(".")
                for part in parents:
                    row = row[part]
                row[field] = True if row[field] is False else "3"*40
                with self.subTest(event=name, field=key), self.assertRaises(ValueError):
                    route.event(name, value, ref, HEAD, [BASE, TIP])

    def test_exact_paths_and_modes(self):
        before = {p: "before" for p in ("sces/publication.json", "LICENSE", "AGENTS.md",
                  "sces/releases/measurement-index-v1/claims.json", ".github/workflows/sces-ci.yml",
                  "research/release/event_source.py", "tests/test_candidate_verification.py",
                  "README.md", route.WORKFLOW)}
        docs = before | {p: "docs" for p in route.DOCUMENTS}
        allowed = {route.WORKFLOW, route.ROUTER, route.TESTS}
        current = docs | {p: "reviewed" for p in allowed}
        route.changes(before, docs, set(route.DOCUMENTS))
        route.changes(docs, current, allowed)
        for key in docs.keys() - allowed:
            for wrong in (current | {key: "different"}, {p: v for p, v in current.items() if p != key}):
                with self.subTest(path=key), self.assertRaises(ValueError):
                    route.changes(docs, wrong, allowed)
        with self.assertRaises(ValueError):
            route.changes(docs, current | {"unreviewed.md": "extra"}, allowed)
        with self.assertRaises(ValueError):
            route.changes(docs, current | {route.WORKFLOW: "before"}, allowed)
        for meta in ("100755 blob ", "120000 blob ", "160000 commit "):
            raw = (meta + TIP + "\tREADME.md\0").encode()
            with patch.object(route, "git", return_value=raw), self.assertRaises(ValueError):
                route.inventory(BASE)

    def test_separate_policy_transition(self):
        permitted = {route.WORKFLOW, route.ROUTER, route.TESTS, route.AMENDMENT}
        protected = (*route.DOCUMENTS, "research/boundary.md", "research/release/snapshot.py",
                     "research/release/event_source.py", "sces/publication.json",
                     ".github/workflows/sces-ci.yml", "docs/governance.md")
        before = {k: "retained" for k in (*protected, route.WORKFLOW, route.ROUTER, route.TESTS)}
        after = before | {k: "reviewed" for k in permitted}
        route.changes(before, after, permitted)
        for key in protected:
            with self.subTest(key=key), self.assertRaises(ValueError):
                route.changes(before, after | {key: "changed"}, permitted)
        for key in permitted:
            with self.subTest(key=key), self.assertRaises(ValueError):
                route.changes(before, {k: v for k, v in after.items() if k != key}, permitted)

    def test_pinned_content(self):
        names = (*route.DOCUMENTS, route.AMENDMENT, route.WORKFLOW, route.ROUTER, route.TESTS)
        material = {name: (ROOT / name).read_bytes() for name in names}
        route.review(material)
        for name in names:
            with self.subTest(path=name), self.assertRaises(ValueError):
                route.review(material | {name: material[name] + b" "})


if __name__ == "__main__":
    unittest.main()
