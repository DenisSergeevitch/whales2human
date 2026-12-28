"""Check the weighted-median fit against direct breakpoint enumeration."""

import unittest
from fractions import Fraction

from cohort import TICKS, Anchor
from mixture import Pair, fit_alpha, judge, summarize


def exhaustive(groups: list[list[Pair]]) -> Fraction:
    """Evaluate the original objective at every exact corner, not its median."""
    points = [[(Fraction(y), Fraction(f)) for y, f in g] for g in groups]
    m = Fraction(1, 2)
    corners = {Fraction(0), Fraction(1)}
    for group in points:
        for y, f in group:
            if f != m:
                corner = (y - m) / (f - m)
                if 0 < corner < 1:
                    corners.add(corner)
    def loss(a: Fraction) -> Fraction:
        day_losses = [sum((abs((1 - a) * m + a * f - y) for y, f in g), Fraction(0))
                      / len(g) for g in points]
        return sum(day_losses, Fraction(0)) / len(points)

    return min(map(loss, corners))


class MixtureTests(unittest.TestCase):
    def test_exact_oracle_and_endpoints(self) -> None:
        cases = (
            ("zero", [[(.25, 1.)]], 0.),
            ("one", [[(0., .25)]], 1.),
            ("interior, both directions, flat term", [[(.625, .75), (.25, 0.), (0., .5)]], .5),
            ("all flat", [[(0., .5), (1., .5)]], 0.),
            ("plateau", [[(.625, 1.), (.875, 1.)]], .25),
            ("weight by displacement", [[(.5, .625), (1., 1.)]], 1.),
        )
        for label, groups, alpha in cases:
            with self.subTest(label=label):
                self.assertEqual(fit_alpha(groups), alpha)
                result = summarize(groups)
                self.assertAlmostEqual(result["shared_mae"], float(exhaustive(groups)))
                self.assertAlmostEqual(result["per_group_mae"], float(exhaustive(groups)))

    def test_equal_group_weight_and_separate_fits(self) -> None:
        groups = [[(.5, 1.)], [(1., .75)] * 4]
        # Pooling anchors would choose 1; equal groups choose 0.
        result = summarize(groups)
        self.assertEqual(result["shared_alpha"], 0.)
        self.assertAlmostEqual(result["shared_mae"], float(exhaustive(groups)))
        expected = sum(exhaustive([g]) for g in groups) / len(groups)
        self.assertAlmostEqual(result["per_group_mae"], float(expected))
        self.assertEqual(result["shared_gain_over_m"], 0.)
        self.assertEqual(result["per_group_gain_over_m"], .125)

    def test_no_later_is_not_all_clipped_targets(self) -> None:
        anchor = Anchor(b"test", 0, (TICKS,) * 6, 2 * TICKS, 0, 0)
        for last, target, absent in ((5*TICKS, 1., True), (7*TICKS, 1., False),
                                     (5*TICKS + TICKS//2, .5, False)):
            with self.subTest(last=last):
                self.assertEqual(judge(anchor, [0, last]), ((target, 1.), absent))


if __name__ == "__main__":
    unittest.main()
