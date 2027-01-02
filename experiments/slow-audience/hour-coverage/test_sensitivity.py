"""Offline checks for sensitivity.py. Use python3 -I from the repository root."""
import contextlib
import io
import sys
import unittest
from collections import Counter
from itertools import islice
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sensitivity as s


class SensitivityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            cls.weeks, cls.missing, cls.present = s.read()
        stream = s.indices(56)
        cls.draws = [tuple(islice(stream, 56)) for _ in range(10000)]

    def bootstrap(self, weeks):
        with contextlib.redirect_stdout(io.StringIO()):
            rows = s.show("test", weeks, self.draws, next(iter(weeks)))
        return rows, s.interval([s.pct(b, a) for _, b, a, _, _ in rows[1:]])

    def test_same_hour_different_calls(self):
        # The same 160 degree direction is 74.7 degrees away, then exactly 60.
        uses = [s.Use(("2024", 1), 1, (-125.3,)), s.Use(("2024", 2), 0, (-140.,))]
        base = {u.week: [1, 0, 0, 0, 0] for u in uses}
        rows = s.add(base, {0: uses}, {0: 160}, 2)
        self.assertEqual(list(rows.values()), [[1, 0, 2, 0, 0], [1, 0, 0, 0, 0]])
        self.assertFalse(s.allowed(-179, s.Use((), 0, (0, 179))))
        both = [u._replace(callers=(0,)) for u in uses]
        self.assertEqual(s.angles(both, 1)[1:], (0, None))
        with self.assertRaises(ValueError):
            s.add(base, {0: uses}, {0: 160}, 4)

    def test_denominators(self):
        self.assertEqual(len(self.weeks), 56)
        self.assertEqual(list(map(sum, zip(*self.weeks.values()))), [428, 3193, 3105, 687, 689])
        self.assertEqual(Counter(map(s.role, self.missing.values())),
                         {"before": 411, "after": 425, "both": 169})

    def test_week_draws_and_thresholds(self):
        self.assertEqual(self.draws[0][:6], (47, 35, 28, 15, 17, 2))
        rows, ci = self.bootstrap(self.weeks)
        self.assertEqual(tuple(round(x, 5) for x in ci), (-13.20439, 8.51066))
        for t, expected in enumerate([(.178856, .387745), (.252150, .483931)]):
            self.assertEqual(tuple(round(x, 6) for x in s.tipping(rows, t)), expected)
        self.assertLess(s.pct(3193, 3105 + 3*689*.48), 25)
        self.assertGreater(s.pct(3193, 3105 + 3*689*.49), 25)

    def test_point_limits_from_sets(self):
        # Count eligible centers for each use without the modulo test or the optimizer.
        gains = [Counter(), Counter()]
        blocked = [0, 0]
        for uses in self.missing.values():
            hits = [Counter(), Counter()]
            for u in uses:
                hits[u.side].update(d for d in range(-180, 180)
                                    if all(60 < abs(d-c) < 300 for c in u.callers))
            for t in (0, 1):
                yes, no = hits[t], hits[1-t]
                blocked[t] += len({u.side for u in uses}) == 2 and not (yes.keys() - no.keys())
                best = max([0] + [7*yes[d] - 9*no[d] for d in yes])
                _, gain, d = s.angles(uses, t)
                self.assertEqual(gain, best)
                feasible = yes.keys() - no.keys()
                self.assertEqual(d is None, not feasible)
                if feasible:
                    self.assertIn(d, feasible)
                    self.assertEqual(yes[d], max(yes[x] for x in feasible))
                gains[t][best] += 1
        self.assertEqual(blocked, [17, 21])
        for hist, gap, limits in zip(gains, (5594, 7002), [(None, 307, 174), (None, 414, 247)]):
            for k, expected in enumerate(limits, 1):
                self.assertEqual(s.minimum(hist.elements(), gap, k), expected)
                # Independent check at both sides of the claimed minimum.
                values = sorted(hist.elements(), reverse=True)
                if expected is None:
                    self.assertLess(k*sum(values), gap)
                else:
                    self.assertLess(k*sum(values[:expected-1]), gap)
                    self.assertGreaterEqual(k*sum(values[:expected]), gap)

    def test_one_sided_assignments(self):
        for t, expected in enumerate([(563, 655, 0), (573, 0, 660)]):
            bearings = {key: s.angles(us, t)[2] for key, us in self.missing.items()}
            rows = s.add(self.weeks, self.missing, bearings, 1)
            n, b, a, _, _ = map(sum, zip(*rows.values()))
            self.assertEqual((sum(d is not None for d in bearings.values()), b-3193, a-3105), expected)
            self.assertEqual(n, 428)
            self.assertLess(abs(s.pct(b, a)), 25)
            _, ci = self.bootstrap(rows)
            self.assertEqual(round(ci[t], 4), (-34.0066, 29.0778)[t])

    def test_calendar(self):
        with contextlib.redirect_stdout(io.StringIO()):
            c = s.calendar(self.missing, self.present)
        self.assertEqual((c["missing"], c["missing", "train"], c["missing", "graded"]), (46, 32, 6))
        self.assertEqual((c["represented"], c["match", True, False], c["match", False, True]),
                         (37, 12, 2))


if __name__ == "__main__":
    unittest.main()
