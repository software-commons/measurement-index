import unittest

from commons_engine import DataError
from measurement.units import product
from tests.test_units import edge, graph, item, q


class UnitBoundaries(unittest.TestCase):
    def test_cancellation_keeps_counted_entity_separate(self):
        root = {"Q": q(1, 2)}
        square = product(root, root)
        self.assertEqual(square, {"Q": q(1)})
        axes = product(square, square, divide=True)
        self.assertEqual(axes, {})
        table = {k: item("count", k, axes=axes) for k in ("records", "participants")}
        system = graph(table)
        for n in (0, 2):
            result = system.convert(q(n), "records", "participants", "level")
            self.assertEqual(result["status"], "incompatible")
            self.assertNotIn("value", result)
        with self.assertRaisesRegex(DataError, "incompatible"):
            graph(table, edge("records", "participants"))

    def test_absolute_endpoints_via_shifted_origin(self):
        units = {"x": item(), "y": item(origin="shifted"), "z": item(), "other": item()}
        chain = [edge("x", "y", q(3), q(2)), edge("y", "z", q(1, 6), q(-1, 3))]
        system = graph(units, *chain)
        for role in ("level", "difference"):
            result = system.convert(q(6), "x", "z", role)
            self.assertEqual(result["value"], q(3))
            self.assertEqual(result["target_path"], [0, 1])
        self.assertEqual(system.convert(q(3), "z", "x", "level")["value"], q(6))
        for extra in (edge("x", "z", q(1, 2), q(1)), edge("x", "z", q(1, 3)),
                      edge("other", "other", q(2))):
            with self.assertRaises(DataError):
                graph(units, *chain, extra)
