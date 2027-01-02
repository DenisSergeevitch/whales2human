"""Small counterexamples for the alarm, score, price and review checks."""

from pathlib import Path
from tempfile import TemporaryDirectory
from itertools import combinations_with_replacement, product
from types import SimpleNamespace
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bands import cover, hits
from departure import terminal, summarize_alerts, U
from blind import enter, create, write_form
from replay import execute
from tags import US
from upper import relax
from verify import prices
from windows import cheapest


class Decisions(unittest.TestCase):
    def test_cover(self):
        self.assertEqual(cover([]), 0)
        self.assertEqual(cover([(0, 1), (1, 1)]), 1)
        self.assertEqual(cover([(0, 0), (0, 1), (1, 0), (2, 0)]), 2)

    def test_real_wait_boundaries(self):
        a = 400 * US
        self.assertTrue(hits(a, 30 * US + 1, [400], [450], 30, 30))
        self.assertFalse(hits(a, 30 * US, [400], [450], 30, 30))
        self.assertTrue(hits(a, 31 * US, [400], [560], 30, 30))
        self.assertFalse(hits(a, 31 * US, [400], [562], 30, 30))

    def test_alarm_ends_and_conflicts(self):
        tag = SimpleNamespace(
            offset=0, up=np.zeros(1300, bool), turn=np.array([450]), risk=np.ones(1300, bool)
        )
        for gap, expected in [(30 * U, 0), (30 * U + 1, 1)]:
            r = summarize_alerts(tag, tag, [(400 * U, gap)], [450 * U, 560 * U])
            self.assertEqual(r["wait30_alerts"], expected)
            self.assertEqual(r["wait30_hits_0"], expected)
        r = summarize_alerts(tag, tag, [(400 * U, 31 * U), (432 * U, 31 * U)], [500 * U])
        self.assertEqual((r["wait30_alerts"], r["wait30_hits_0"]), (2, 1))

    def test_terminal_requires_both_boundaries(self):
        z = np.r_[75.0, np.full(80, 159.0), np.arange(158.0, 98.0, -1.0)]
        self.assertEqual((z[74] - z[84], z[75] - z[85]), (4, 5))
        self.assertEqual(terminal(z, 10), {1: (75, 140)})
        for i in (0, 107, 140):
            v = z.copy()
            v[i] = np.nan
            self.assertFalse(terminal(v, 10))

    def test_shared_point_and_zero_state(self):
        x = [0, 1, 2]
        windows = [(-1, -1), (1, 1), (2, 2), (4, 4)]
        matrix = [
            [cheapest(x, a, b, 2)[0] for _, b in windows[: j + 1]]
            for j, (a, _) in enumerate(windows)
        ]
        self.assertEqual(prices(matrix), [0, 0, 0, 2, 3])

    def test_monotone_bound(self):
        # A cell may choose the left endpoint for a miss and right for a hit.
        for states in product([(0, 0), (400000, 0), (250000, 1), (1000000, 1)], repeat=3):
            rows = [(1, p, y) for p, y in states]
            exact_grid = max(
                sum(
                    (US * y - p) ** 2 - (US * y - min(US, p + c)) ** 2
                    for (p, y), c in zip(states, chosen)
                )
                for chosen in combinations_with_replacement(range(0, US + 1, 50000), 3)
            )
            self.assertGreaterEqual(relax(rows, 10000), exact_grid)

    def test_blind_review(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "first.csv"
            types = {"a": "yes", "b": "no", "c": "unsure", "d": ""}
            write_form(p, list(types), types)
            self.assertEqual(enter(p, set(types)), {"a"})
            for suffix in ("a,yes", "new,yes", "z,maybe"):
                with self.subTest(suffix=suffix):
                    raw = p.read_text()
                    p.write_text(raw + suffix + "\n")
                    with self.assertRaises(ValueError):
                        enter(p, set(types))
                    p.write_text(raw)
            with self.assertRaises(ValueError):
                enter(p, set(types) | {"more"})

    def test_private_output_guard(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".git").mkdir()
            dst = root / "private"
            with self.assertRaisesRegex(ValueError, "outside"):
                create(root, "local", dst)
            with self.assertRaisesRegex(ValueError, "outside"):
                execute(root / "repo", root / "data", dst)
            self.assertFalse(dst.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
