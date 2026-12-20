"""Run from a checkout with python3 -B -m unittest discover -s experiments -p test_pulse_repeat.py."""
import unittest
from dataclasses import replace
from decimal import Decimal as D

import pulse_repeat as p


def prefix(start, ipi):
    return ({"TsTo": start, "ICI1": "0.2"},
            {"ICI1": "0.2", "IPI1": ipi, "IPI2": ipi})


class PulseTest(unittest.TestCase):
    def test_strict_thresholds_and_sign(self):
        self.assertEqual(p.opening([prefix("0", "3"), prefix("2", "3.10")])[0], "unflagged")
        self.assertEqual(p.verdict(D("-1"), D("-0.05")), "close")
        self.assertEqual(p.verdict(D("-1"), D("0.10")), "middle")
        self.assertEqual(p.verdict(D("-1"), D("-0.101")), "hit")
        self.assertEqual(p.verdict(D("-1"), D("0.101")), "opposite")

    def test_no_suffix_needed_or_used(self):
        pair = [prefix("0", "3.2"), prefix("2", "3")]
        expected = ("flag", D("-0.2"), D(0))
        self.assertEqual(p.opening(pair), expected)
        for x, y in pair:
            for r in (x, y):
                r.update(nClicks="3", ICI2=".1", ICI3=".1", IPI3="4", IPI4="4")
        self.assertEqual(p.outcome(pair), ("short", None))
        self.assertEqual(p.opening(pair), expected)
        for both in pair:
            for r in both:
                r["nClicks"] = "4"
        self.assertEqual(p.outcome(pair), ("measured", D(0)))
        pair[1][1].update(IPI3="65535", IPI5="3")
        self.assertEqual(p.outcome(pair), ("later IPI", None))
        pair[1][1]["ICI3"] = ".11"
        self.assertEqual(p.outcome(pair), ("later gaps", None))
        self.assertEqual(p.opening(pair), expected)

    def test_first_opening_must_be_visible(self):
        x, y = prefix("0", "3")
        x["ICI1"] = y["ICI1"] = "0.301"
        self.assertEqual(p.opening([(x, y), prefix(".1", "4")])[0], "not visible")
        self.assertEqual(p.opening([prefix("0", "0"), prefix("1", "3")])[0], "opening IPI")

    def test_no_arbitrary_choice_of_ambiguous_link(self):
        source = {i: dict(REC="sw106a", TsTo=str(i), Whale=str(i % 2 + 1))
                  for i in (1, 2, 3)}
        marks = {("sw106a", D(1)): [{}, {}], ("sw106a", D(3)): [{}]}
        self.assertEqual(p.evaluate(source, marks)[2], {(1, 3): "multiple"})

    def test_donors_include_unflagged_but_never_shared_endpoints(self):
        t = p.Trial("sw106a", 1, (1, 2, 3), D(".2"), D(0), D(".1"), True, False)
        other = replace(t, ids=(4, 5, 6), early=D(0), late=D(".2"))
        pool = [t, replace(t, ids=(3, 4, 5)), replace(other, role=2),
                replace(other, rec="sw106a2"), other, replace(t, ids=(7, 8, 9))]
        self.assertEqual(p.substitutes(t, pool), [True, False])
        self.assertEqual(p.substitutes(t, pool, large_only=True), [True])
        self.assertEqual(list(p.disjoint([other, replace(t, ids=(5, 6, 7)), t])), [other, t])
