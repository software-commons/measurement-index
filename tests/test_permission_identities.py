import unittest
from fractions import Fraction
from itertools import product


class PermissionIdentities(unittest.TestCase):
    def test_transported_conclusions(self):
        values = list(map(Fraction, range(-3, 4)))
        for x, y, a, b in product(values, values, (Fraction(1, 3), Fraction(2)), values):
            u, v = a*x+b, a*y+b
            self.assertEqual(u < v, x < y)
            self.assertEqual(v-u, a*(y-x))
            self.assertEqual((u+2*v)/3, a*((x+2*y)/3)+b)
            self.assertEqual((u+v) - (a*(x+y)+b), b)
            if y and v:
                self.assertEqual(u/v == x/y, b*(y-x) == 0)
            self.assertEqual((u-b)**2, a*a*x*x)

    def test_increasing_nonlinear_transform(self):
        x = [0, 2, 3, 4]
        y = [k*k for k in x]
        self.assertEqual(min(y), min(x)**2)
        self.assertEqual(max(y), max(x)**2)
        self.assertNotEqual(Fraction(y[1]+y[2], 2), Fraction(x[1]+x[2], 2)**2)
        self.assertLess(x[0]+x[3], x[1]+x[2])
        self.assertGreater(y[0]+y[3], y[1]+y[2])
