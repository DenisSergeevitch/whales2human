"""Small exhaustive checks. Run python3 -IB experiments/test_repeat_bounds.py."""
import sys
import unittest
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeat_bounds import Edge, candidate_edges, min_flip_tail, optimize, sign_capacity


def all_packings(edges):
    """Enumerate sets of four-row edges without using the solver."""
    for k in range(len(edges) + 1):
        for chosen in combinations(edges, k):
            rows = {r for e in chosen for r in e.rows}
            if len(rows) == 4*k:
                yield frozenset(e.rows for e in chosen), sum(e.delta for e in chosen), (
                    sum(e.cross for e in chosen), sum(e.cost for e in chosen))


class BoundsTests(unittest.TestCase):
    def test_candidate_threshold_rounding_and_internal_conflicts(self):
        def mark(i, j, seconds, exposed=False):
            a = SimpleNamespace(row=i, duration=Decimal(seconds), rec="x")
            return SimpleNamespace(a=a, c=SimpleNamespace(row=j), stratum="s",
                                   repeat=int(exposed), speakers=exposed)

        calls = [mark(1, 2, "1.0", True), mark(3, 4, "1.25"), mark(5, 6, "1.2500001"),
                 mark(7, 8, "0.9999995"), mark(2, 9, "1.0")]
        valid = [Edge((1, 2, 3, 4), 1, 0, 250000), Edge((1, 2, 7, 8), 1, 0, 1)]
        self.assertCountEqual(candidate_edges(calls), valid)
        self.assertCountEqual(candidate_edges(calls, disjoint=False),
                              valid + [Edge((1, 2, 2, 9), 1, 0, 0)])

    def check_packings(self, edges, quality=True):
        stats, audit = optimize(edges, quality=quality)
        size = max(len(ids) for ids, _, _ in all_packings(edges))
        self.assertEqual((stats["pairs"], stats["edges"]), (size, len(edges)))
        free = [p for p in all_packings(edges) if len(p[0]) == size]
        allowed = {"free": free}
        if quality:
            cross, cost = min(key for _, _, key in free)
            self.assertEqual((stats["cross"], stats["cost_us"]), (cross, cost))
            allowed["best"] = [p for p in free if p[2] == (cross, cost)]
            allowed["near"] = [p for p in free if p[2][0] == cross and 10*p[2][1] <= 11*cost]
        self.assertEqual(set(audit), set(allowed))
        for mode, feasible in allowed.items():
            scores = {ids: delta for ids, delta, _ in feasible}
            self.assertEqual(stats[mode], [min(scores.values()), max(scores.values())])
            for endpoint, target in zip(("min", "max"), stats[mode]):
                witness = audit[mode][endpoint]
                self.assertEqual(len(witness), size)
                self.assertEqual(scores[frozenset(witness)], target)
        return stats

    def test_conflict_between_followup_and_focal_rows(self):
        edges = [Edge((1, 2, 3, 4), 1, 0, 0),
                 Edge((2, 5, 6, 7), -1, 0, 0),
                 Edge((4, 8, 9, 10), 0, 1, 0)]
        self.assertEqual(self.check_packings(edges)["pairs"], 2)
        same = self.check_packings([e for e in edges if not e.cross], quality=False)
        self.assertEqual((same["pairs"], same["free"]), (1, [-1, 1]))

    def test_total_cost_budget_and_rec_priority(self):
        # Best total 19, so 20 is feasible but 21 is not. A cross-REC edge is cheaper.
        edges = [Edge((1, 2, 3, 4), 0, 0, 10),
                 Edge((5, 6, 7, 8), 0, 0, 9),
                 Edge((5, 6, 9, 10), 1, 0, 10),
                 Edge((5, 6, 11, 12), -1, 0, 11),
                 Edge((5, 6, 13, 14), -1, 1, 0)]
        s = self.check_packings(edges)
        self.assertEqual((s["free"], s["best"], s["near"]), ([-1, 1], [0, 0], [0, 1]))

    def test_tied_optima_and_exact_ten_percent(self):
        edges = [Edge((1, 2, 3, 4), 0, 1, 10),
                 Edge((1, 2, 5, 6), 1, 1, 10),
                 Edge((1, 2, 7, 8), -1, 1, 11)]
        stats = self.check_packings(edges)
        self.assertEqual((stats["best"], stats["near"]), ([0, 1], [-1, 1]))

    def test_empty_design(self):
        self.assertEqual(optimize([]), ({"edges": 0, "pairs": 0}, {}))
        self.assertIsNone(sign_capacity({"empty": []})["floor"])

    def test_sign_capacity_counts_dates_including_zero(self):
        days = {"a": [-1, 1, 1], "b": [0], "c": [-1], "d": [], "e": [1]}
        self.assertEqual(sign_capacity(days), dict(contributing_days=4,
                                                  positive_possible=["a", "e"], floor=0.25))
        self.assertEqual(sign_capacity({"a": [0, -1]})["floor"], 1)

    def test_minimum_flip_tail_counts_exact_ties(self):
        choices = [(-1, Fraction(1, 10)), (0, Fraction(1, 5)), (Fraction(-3, 10),), (0,)]
        signs = list(product((-1, 1), repeat=len(choices)))
        def tail(values):
            return sum(sum(x*s for x,s in zip(values, flip)) >= sum(values) for flip in signs)
        expected = min(tail(v) for v in product(*choices))
        self.assertEqual(min_flip_tail(list(map(max, choices))), [expected, len(signs)])


if __name__ == "__main__":
    unittest.main()
