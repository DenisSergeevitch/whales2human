"""Small boundary checks. No external files required."""
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import overlap as o


def row(t, label="RC", n=5, duration="1"):
    return dict(ind="a", sfromtot=t, duration=duration, label=label, ClickN=n)


class Overlap(unittest.TestCase):
    def test_require_both_edges_and_reject_reuse(self):
        left = list(o.intervals([row("1"), row("2"), row("3"), row("3.004")]))
        right = list(o.intervals([row("1.005"), row("2", duration="1.006"), row("3.002")]))
        o.match(left, right, 0)
        self.assertEqual([a["match"] for a in left], [True, False, False, False])
        self.assertTrue(left[1]["start_only"])
        self.assertTrue(left[2]["ambiguous"])

    def test_first_row_barrier_and_unknown(self):
        left = list(o.intervals([row("0", "BUZZ"), row("1"), row("1", n=8, duration="2"),
                                 row("2", "BUZZ?"), row("3", n=10, duration="2")]))
        right = list(o.intervals([row("0", "BUZZ"), row("1"), row("3", duration="2"), row("9")]))
        o.match(left, right, 0)
        self.assertFalse(left[-1]["after"])
        self.assertEqual([(k, same) for _, k, same in o.transferred(left, right)],
                         [("fragment", True), ("other", False), ("unknown", False)])

    def test_distinct_hits_and_decimal_edge(self):
        group = [dict(start=D("20"), end=D("20.1"))]
        def both(*points):
            return o.edge_counts(group, list(map(D, ("0", *points, "50"))))[5]
        self.assertEqual(both("20.05"), 0)
        self.assertEqual(both("19.95", "20"), 1)
        self.assertEqual(both("19.95", "19.99999999999964"), 0)


if __name__ == "__main__":
    unittest.main()
