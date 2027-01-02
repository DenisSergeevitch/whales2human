"""Offline cross-checks of the decision rows, timing screens and retained forecasts."""

import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import uncertainty


class Count(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roster, cls.rows = audit.load(audit.HERE)

    def test_denominators(self):
        for j, counts in [(300, (657, 48, 286, 4, 4)), (600, (470, 40, 199, 1, 0)), (1600, (197, 30, 65, 0, 0))]:
            self.assertEqual(audit.tally(self.rows, j)[:5], counts)
        self.assertEqual(len(self.roster), 56)

    def test_full_support(self):
        post = [x for x in self.rows if x.delay - 300 - 80 >= 600 + 800 + 230]
        self.assertEqual(audit.tally(post, 300)[:5], (323, 35, 128, 3, 4))

    def test_examples(self):
        self.assertEqual(audit.grade("-"), 0)
        self.assertIsNone(audit.grade("x"))
        for level, error, sim in [(-20, 0, 0.7), (9, 2, 0.8), (-12, -6, 0.62), (8, 0.5, 0.55)]:
            with self.assertRaises(ValueError):
                audit.grade(f"0/{level}/{error}/{sim}/0/-")
        self.assertEqual(audit.grade("80/1/5/0.8/0.2/0.3"), 1)
        self.assertEqual(audit.grade("-4/10/0/0.8/0.2/0.3"), 0)

    def test_compatible(self):
        self.assertEqual(audit.subdivision([9605, 9750, 9755], 3197, 8, 160), [True] * 3)
        self.assertEqual(audit.subdivision([6320, 6321, 12000, 27000], 3000, 8, 160), [True, False, True, False])

    def test_screens(self):
        variable = [x for x in self.rows if not all(audit.subdivision(x.gaps, x.delay, 8, 160))]
        extreme = [x for x in self.rows if not any(audit.subdivision(x.gaps, x.delay, 12, 300))]
        self.assertEqual(audit.tally(variable, 300)[:5], (655, 48, 286, 4, 4))
        self.assertEqual(audit.tally(extreme, 300)[:5], (548, 47, 263, 2, 4))

    def test_atlantic_wide(self):
        rows = [x for x in self.rows if x.ocean == "Atlantic"]
        for by_date, g, se in ((False, 5 / 11, 7 / 30), (True, 19 / 48, 11 / 48)):
            result = uncertainty.estimate(rows, 1600, by_date)
            self.assertEqual(result[:3], (11, 4, 2))
            self.assertAlmostEqual(result[5], g)
            self.assertAlmostEqual(result[8], se)
            self.assertEqual(result[-2:], (-1, 1))

    def test_one_deployment_cannot_estimate_jackknife(self):
        rows = [x for x in self.rows if x.station == "swal_uswtr06-e"]
        self.assertEqual(uncertainty.estimate(rows, 1600, True)[6:9], (None, None, None))

    def test_date_unit_and_worse_control(self):
        # The first date favors the early control. The second favors the late one.
        a = audit.Trial("A", "W1", "S1", (), 3000, {-300: 1, 0: 1, 300: 0})
        b = audit.Trial("A", "W2", "S2", (), 3000, {-300: 0, 0: 1, 300: 1})
        r = uncertainty.estimate([a, a, b], 300, True)
        self.assertEqual(r[:6], (3, 2, 2, 0.5, 0.5, 0.5))
        self.assertEqual(r[6:9], (0.5, 0.5, 0))
        self.assertAlmostEqual(uncertainty.estimate([a, a, b], 300, False)[5], 1 / 3)

    def test_bounds_and_weights(self):
        from math import log, sqrt

        lo, hi = uncertainty.interval(0.0, [0.01] * 100)
        self.assertAlmostEqual(hi, sqrt(2 * log(80) / 100))
        self.assertAlmostEqual(lo, -hi)
        with self.assertRaises(ValueError):
            uncertainty.interval(0.0, [0.2, 0.3])

    def test_uncertainty_report(self):
        output = io.StringIO()
        with redirect_stdout(output):
            uncertainty.report(audit.HERE)
        self.assertEqual(output.getvalue(), (audit.HERE / "uncertainty.txt").read_text())

    def test_report(self):
        output = io.StringIO()
        with redirect_stdout(output):
            audit.report(audit.HERE)
        self.assertEqual(output.getvalue(), (audit.HERE / "audit.txt").read_text())


if __name__ == "__main__":
    unittest.main()
