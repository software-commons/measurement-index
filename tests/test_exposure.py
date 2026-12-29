from fractions import Fraction
from random import Random
import unittest

from commons_engine import DataError, UnsupportedOperation, digest, encode
from measurement.exposure import rate
from research.exposure_example import devices, event, q, service, span, subject


def evaluate(doc):
    raw = encode(doc)
    return rate(raw, digest(raw))


class Exposure(unittest.TestCase):
    def test_reference_examples(self):
        for doc, count, exposure in [(service(), 6, q(3)), (devices(), 3, q(3, 2))]:
            result = evaluate(doc)
            self.assertEqual(result["status"], "conditional")
            self.assertEqual(result["supported_count"], count)
            self.assertEqual(result["known_exposure"], exposure)
            self.assertEqual(result["value"], q(2))
            # Window and interval checks, union, subject totals, declared exposure,
            # four comparisons per event for one merged interval, final division.
            union = 1 + 2 + 2 if count == 6 else 4
            self.assertEqual(result["steps"], 1 + 6 + union + len(doc["subjects"]) + 1 + 4*count + 1)
            self.assertEqual(evaluate(doc), result)
        doc = devices()
        doc["events"][-1]["time"] = q(1, 2)
        with self.assertRaisesRegex(DataError, "outside subject"):
            evaluate(doc)

    def test_repetition_and_identity(self):
        doc = service()
        doc["events"].append(doc["events"][0].copy())
        doc["subjects"]["service"]["intervals"].append(span(1, 2))
        self.assertEqual(evaluate(doc)["value"], q(2))
        doc["events"][-1]["time"] = q(1)
        with self.assertRaisesRegex(DataError, "conflicting event"):
            evaluate(doc)
        doc["events"][-1]["id"] = "another"
        self.assertEqual(evaluate(doc)["value"], q(7, 3))

    def test_known_zero_undefined_incomplete(self):
        doc = service()
        doc.update(events=[], exposure=None)
        self.assertEqual(evaluate(doc)["value"], q(0))
        doc["subjects"] = {}
        self.assertEqual(evaluate(doc)["status"], "undefined")
        doc["capture_gap"] = "collector interrupted"
        self.assertEqual(evaluate(doc)["status"], "insufficient")
        doc.update(capture_gap=None, frame_gap="open", events=[event("e", "X", 1)])
        result = evaluate(doc)
        self.assertEqual(result["pending"], ["e"])
        self.assertNotIn("value", result)

    def test_local_gaps_do_not_hide_errors(self):
        doc = devices()
        doc["subjects"]["B"]["gap"] = "partial history"
        with self.assertRaisesRegex(DataError, "incomplete support"):
            evaluate(doc)
        doc["exposure"] = None
        doc["events"][-1]["time"] = q(1, 2)
        result = evaluate(doc)
        self.assertEqual(result["pending"], ["b1"])
        self.assertEqual(result["supported_count"], 2)
        self.assertEqual(result["status"], "insufficient")
        self.assertNotIn("value", result)
        doc["subjects"]["A"] = subject()
        with self.assertRaisesRegex(DataError, "outside subject"):
            evaluate(doc)

    def test_invalid_window_and_denominator(self):
        doc = service()
        for edit, message in [
            (dict(exposure=q(4)), "inconsistent exposure"),
            (dict(window=span(0, 2)), "interval outside"),
            (dict(events=[event("e", "service", 3)]), "event outside window"),
            (dict(events=[event("e", "new", 0)]), "unenrolled"),
            (dict(subjects={"service": subject((2, 2))}), "positive duration"),
        ]:
            with self.subTest(edit=edit), self.assertRaisesRegex(DataError, message):
                evaluate(dict(doc, **edit))
        doc["basis"]["unit"]["id"] = doc["basis"]["method"]["id"]
        with self.assertRaisesRegex(DataError, "conflicting identity"):
            evaluate(doc)

    def test_independent_grid(self):
        # Enumerate unit cells directly for integral endpoints.
        rng = Random(8702)
        for _ in range(50):
            doc = devices()
            doc.update(window=span(-4, 9), exposure=None, events=[], subjects={})
            cells = set()
            for who in ("a", "b", "c"):
                pairs = [sorted(rng.sample(range(-4, 10), 2)) for _ in range(rng.randrange(7))]
                doc["subjects"][who] = subject(*pairs)
                cells.update((who, i) for x, y in pairs for i in range(x, y))
            for who, i in sorted(cells):
                if rng.choice([True, False]):
                    doc["events"].append(event(who + str(i), who, Fraction(3*i+1, 3)))
            report = evaluate(doc)
            self.assertEqual(report["known_exposure"], q(len(cells)))
            if cells:
                self.assertEqual(report["value"], q(len(doc["events"]), len(cells)))
            else:
                self.assertEqual(report["status"], "undefined")
            for item in doc["subjects"].values():
                item["intervals"].reverse()
            doc["events"].reverse()
            reversed_report = evaluate(doc)
            for field in ("known_exposure", "subjects", "supported_events", "status"):
                self.assertEqual(reversed_report[field], report[field])

    def test_bound_and_pins(self):
        doc = service()
        with self.assertRaisesRegex(DataError, "digest"):
            rate(encode(doc), "0"*64)
        with self.assertRaises(UnsupportedOperation):
            evaluate(dict(doc, profile="new"))
        doc["events"] = [doc["events"][0]] * 4096
        self.assertEqual(evaluate(doc)["supported_count"], 1)
        doc["events"].append(doc["events"][0])
        with self.assertRaises(UnsupportedOperation):
            evaluate(doc)
        doc = devices()
        doc["subjects"]["A"]["intervals"] *= 4096
        with self.assertRaises(UnsupportedOperation):
            evaluate(doc)
