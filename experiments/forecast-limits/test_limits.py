"""Run with Python 3.11+ from the repository root. No external inputs required."""
import csv
from fractions import Fraction as F
from itertools import permutations, product
from math import prod
from pathlib import Path
from random import Random
from types import SimpleNamespace
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import choice
import design
import timing_labels
import weights


def case(current, prior, cue, target, base, clear=True):
    call = SimpleNamespace(b=SimpleNamespace(gaps=(current, target)),
                           p=SimpleNamespace(gaps=(0, prior)),
                           a=SimpleNamespace(gaps=(0, cue)), clear=lambda: clear)
    return SimpleNamespace(case=call, base=base, surprise=cue)


class TestBounds(unittest.TestCase):
    def test_periods_and_linked_outcomes(self):
        for n in range(1, 9):
            for bits in product("01", repeat=n):
                word = "".join(bits)
                self.assertEqual(design.period(word), len({word[i:]+word[:i] for i in range(n)}))
        days = ["100"] * 3
        self.assertEqual(design.limits(days)[1:],
                         (F(1, 27), F(6615, 256036), F(6615, 256036)))
        self.assertEqual(design.limits(days, shared=True)[1], 1)
        self.assertEqual(design.limits(["1010", "1010", "10"])[0], 8)
        self.assertIsNone(design.limits(["01"])[3])
        self.assertEqual(design.limits(["1", "000", "0"])[3], 0)
        with self.assertRaises(ValueError):
            design.limits(["", "1"])

    def test_rotation_ranks(self):
        path = HERE.parent / "paired-starts.csv"
        with path.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(design.paired(rows, 250), (4, 252))
        self.assertEqual(design.paired(rows, 300), (24, 252))
        self.assertEqual(design.paired(rows, 250, "2018-05-20"), (4, 42))

    def test_assignment(self):
        rng = Random(346)
        for n in range(1, 7):
            for _ in range(12):
                cost = [[rng.randrange(-8, 9) for _ in range(n)] for _ in range(n)]
                answer = min(sum(row[j] for row, j in zip(cost, p)) for p in permutations(range(n)))
                self.assertEqual(choice.assignment(cost)[0], answer)
        with self.assertRaises(ValueError):
            choice.assignment([[1, 2]])

    def test_reuse_gap_and_equal_distance(self):
        self.assertEqual(choice.choose(30, 10, 20), 30)
        group = [case(10, 30, 10, 30, 20), case(10, 30, 30, 30, 20, False)]
        a, b = choice.alternatives(group)
        self.assertEqual((a[6]+b[6], a[7]+b[7], a[8]+b[8]), (20, 0, 0))
        clear, = choice.alternatives(group, clear=True)
        self.assertEqual(clear[6], 0)  # excluded target can still supply its donor
        single, = choice.alternatives(group[:1])
        self.assertEqual((single[6], single[7], single[8]), (20, 20, 0))

    def test_endpoint_stress(self):
        group = [case(11, 24, 10, 16, 15), case(10, 29, 22, 20, 24)]
        found = choice.target_stress({("day",): group}, radius=3)
        best = max(sum(abs(y-f.base) - abs(y-choice.choose(
            f.case.b.gaps[0], f.case.p.gaps[1], donor.case.a.gaps[1]))
            for f, donor, y in zip(group, donors, targets))
            for donors in permutations(group) for targets in product(range(13, 20), range(17, 24)))
        self.assertEqual(found["day"], F(best, 2000))

    def test_sorted_bound_and_all_phases(self):
        group = [case(5, 3, c, 40+r, 40) for r, c in [(6, -8), (-4, 0), (3, 12), (2, 6)]]
        groups = {("day",): group}
        for w in (F(-1, 2), F(0), F(1, 4), F(1), F(3)):
            mode = "negative" if w < 0 else "any"
            best = min(sum(abs(f.case.b.gaps[1] - f.base - w*g.surprise)
                           for f, g in zip(group, order)) for order in permutations(group))
            self.assertEqual(weights.loss(weights.prepare(groups, mode), w), best / 4000)
        shifts = weights.prepare(groups, "cyclic")
        expected = min(weights.loss(shifts, F(i, 24)) for i in range(25))
        self.assertEqual(weights.optimize(shifts)[0], expected)

    def test_timing_only_labels(self):
        calls = [(0, 1, [0, 8]), (7, 2, [7, 9]), (9, 3, [9, 11])]
        graph = timing_labels.graph(calls)
        self.assertEqual(timing_labels.depths(graph), {1: 1, 2: 2, 3: 3})
        self.assertEqual(timing_labels.depths(graph, cutoff=7, target=2)[2], 1)
        self.assertEqual(timing_labels.depths(timing_labels.graph(calls, True))[3], 1)

    def test_lattice_if_available(self):
        try:
            import controls
        except ModuleNotFoundError as exc:
            if exc.name in {"numpy", "scipy"}:
                self.skipTest("optional sensor environment")
            raise
        rows = [[F(-1, 3), F(1, 2)], [F(1, 3), F(-1, 4)], [F(1, 4), F(0)]]
        with self.assertRaises(OverflowError):
            controls.rank_bounds(rows, F(0))
        rows = [[v/16 for v in r] for r in rows]
        for t in (F(0), F(2, 7*16), F(1, 16)):
            count = sum(sum(v) >= t for v in product(*rows))
            lo, hi = controls.rank_bounds(rows, t)
            self.assertLessEqual(lo, count)
            self.assertLessEqual(count, hi)
            self.assertLessEqual(hi, prod(map(len, rows)))


if __name__ == "__main__":
    unittest.main()
