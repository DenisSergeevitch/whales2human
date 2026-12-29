"""Cross-check published counts, deletion bounds and exact scenario arithmetic."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import runpy
import unittest

c = runpy.run_path(str(Path(__file__).with_name("capacity.py")))
root = None


def direct(rows):
    """Enumerate deletions and sum each retained panel."""
    remaining = []
    for i in range(len(rows)):
        retained = rows[:i] + rows[i+1:]
        remaining.append([sum(r[j] for r in retained) for j in range(3)])
    return [min(x) for x in zip(*remaining)]


def dp(n, h, m, q, p):
    """Independent count by adding groups, then summing exact integer tails."""
    # State = number of groups and number of retained large-gap cues.
    ways = {(0, 0): 1}
    for i in range(n):
        new = Counter()
        for (d, large), count in ways.items():
            new[d, large] += count * (q.denominator - q.numerator)
            new[d+1, large + (m if i < h else 0)] += count * q.numerator
        ways = new
    support = hit = signs = F(0)
    for (d, large), count in ways.items():
        mass = F(count, q.denominator**n)
        tail = sum(comb(d, k) * p.numerator**k * (p.denominator - p.numerator)**(d-k)
                   for k in range(d // 2 + 1, d+1)
                   if 40 * sum(comb(d, t) for t in range(k, d+1)) <= 2**d)
        success = mass * F(tail, p.denominator**d)
        signs += success
        passed = d >= 4 and 4*d >= 24 and large >= 10 + m
        if passed:
            support += mass
            hit += success
    return support, hit, signs


class TestCapacity(unittest.TestCase):
    def test_published_counts(self):
        r = c["context"](c["snapshot"](root))
        self.assertEqual(sum(r["unmatched_4057"].values()), 12)
        self.assertEqual(r["w01_recent_gap_dates"], dict(tie=15, positive=2, negative=1, variable=1))
        delta = r["w02_sound_minus_descent_hits"]
        self.assertEqual({k: v for k, v in delta.items() if v}, {"2015-03-02": -1})
        self.assertEqual(r["w02_disagreements"]["2015-03-31"], 2)

    def test_joint_support_minima(self):
        for g, goal in [(4, [4, 27, 14]), (5, [5, 25, 13]), (6, [6, 24, 12]), (24, [24, 24, 11])]:
            rows = c["balanced"](g)
            data = c["audit"](rows)
            self.assertEqual(data["total"], goal)
            self.assertEqual(data["worst_remaining"], direct(rows))
            self.assertEqual(data["needed_after_any_deletion"], [0, 0, 0])
            for i in (1, 2):
                # One fewer case either leaves an empty date or brings the
                # mean retained count below the required floor.
                n = goal[i] - 1
                self.assertTrue(n < g and i == 1 or (g-1)*n < g*c["FLOOR"][i])
        with self.assertRaises(ValueError):
            c["balanced"](3)

    def test_all_small_group_deletions(self):
        for rows in product([(0, 0, 0), (1, 3, 2), (2, 6, 1), (1, 5, 5)], repeat=4):
            self.assertEqual(c["audit"](rows)["worst_remaining"], direct(rows))

    def test_same_totals_different_coverage(self):
        # All totals survive, but loss of the high-gap group alone is fatal.
        rows = [(1, 7, 7), (1, 7, 3), (1, 7, 2), (1, 6, 2)]
        result = c["audit"](rows)
        self.assertEqual(result["total"], [4, 27, 14])
        self.assertEqual(result["needed"], [0, 0, 0])
        self.assertEqual(result["needed_after_any_deletion"], [0, 0, 3])
        self.assertEqual(result["anchors_if_eight_shared_per_date"], 32)
        self.assertEqual(result["anchors_needed_if_single_use"], 216)

    def test_group_input(self):
        header = "group,dates,scored,large\n"
        self.assertEqual(c["read_groups"](header + "x,1,7,4\n"), [(1, 7, 4)])
        for invalid in ("", "x,2,1,1", "x,0,1,1", "x,1,2,3", "x,1,1,-1",
                        "x,1,7,4\nx,1,7,4", ",1,7,4"):
            with self.assertRaises(ValueError):
                c["audit"](c["read_groups"](header + invalid))

    def test_fair_coin_and_discreteness(self):
        for n in range(61):
            self.assertLessEqual(2*c["positive_tail"](n, F(1, 2)), F(1, 20))
        self.assertEqual(c["critical"](5), 6)
        self.assertEqual(c["critical"](6), 6)
        self.assertEqual(c["critical"](7), 7)
        self.assertGreater(c["positive_tail"](6, F(7, 10)), c["positive_tail"](7, F(7, 10)))

    def test_independent_dp(self):
        # Direct enumeration of seven missing/negative/positive outcomes.
        exact = [F(0), F(0), F(0)]
        for state in product((0, -1, 1), repeat=7):
            prob = F(1, 4)**state.count(0) * F(3, 8)**(7-state.count(0))
            rows = [(1, 4, 4 if i < 4 else 0) for i, sign in enumerate(state) if sign]
            ok = bool(rows) and all(v >= w for v, w in zip(direct(rows), (3, 20, 10)))
            # Only unanimous positive panels of six or seven can reject upward.
            yes = len(rows) >= 6 and -1 not in state
            for i, event in enumerate((ok, ok and yes, yes)):
                if event:
                    exact[i] += prob
        self.assertEqual(c["joint"](7, 4, 4, F(3, 4), F(1, 2)), tuple(exact))
        for h in (4, 8, 16):
            for q in (F(1, 2), F(3, 4)):
                args = (60, h, 16 // h, q, F(7, 10))
                self.assertEqual(c["joint"](*args), dp(*args))

    def test_discrete_order_reversal(self):
        for q, best in [(F(1, 2), 8), (F(3, 4), 16)]:
            scores = {h: c["joint"](60, h, 16 // h, q, F(7, 10))[1] for h in (4, 8, 16)}
            self.assertEqual(max(scores, key=scores.get), best)

    def test_full_and_empty_coverage(self):
        for h in (4, 8, 16):
            self.assertEqual(c["joint"](60, h, 16 // h, F(0), F(1, 2)), (0, 0, 0))
            support, both, alone = c["joint"](60, h, 16 // h, F(1), F(3, 5))
            self.assertEqual(support, 1)
            self.assertEqual(both, alone)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    opts, extra = parser.parse_known_args()
    root = opts.snapshot
    unittest.main(argv=[__file__, *extra])
