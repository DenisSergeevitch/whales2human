"""Post-review tests for a fixed audit with one calendar date unavailable."""

from collections import Counter
from itertools import product
from pathlib import Path
import random
import sys
import unittest
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from allocation import by_date
from blind import create, date_losses
from tags import US
from windows import combine


def costs(values):
    ans = [0]
    for v in sorted(values):
        ans.append(ans[-1] + v)
    return ans


def exhaustive(prices, total, required):
    best = None
    for option in product(*(range(len(v)) for v in prices.values())):
        if sum(option) != total:
            continue
        by_day = Counter()
        for tag, k in zip(prices, option):
            by_day[tag[:-1]] += k
        if any(total - x < required for x in by_day.values()):
            continue
        fee = sum(table[j] for table, j in zip(prices.values(), option))
        best = fee if best is None else min(fee, best)
    return best


class DateLoss(unittest.TestCase):
    def test_actual_capacity_and_lower_bound(self):
        prices = {
            f"d{k}a": costs([6] * n + ([7] if k == 5 else []))
            for k, n in enumerate([2, 7, 5, 9, 5, 7, 2])
        }
        before = combine(prices.values())[35]
        self.assertEqual(before, (210, (0, 7, 5, 9, 5, 7, 2)))
        self.assertEqual(35 - max(before[1]), 26)
        self.assertEqual(by_date(prices, 35, 28), (210, (2, 7, 5, 7, 5, 7, 2)))
        # Include the one target that would cost seven checks.
        for k in range(28, 35):
            with self.assertRaises(ValueError):
                by_date(prices, k, 28)

    def test_lost_date_plus_one_more_chain(self):
        # Requiring 29 intact groups after losing a date allows one more to fail.
        prices = {
            f"d{k}a": costs([6] * n + ([7] if k == 5 else []))
            for k, n in enumerate([2, 7, 5, 9, 5, 7, 2])
        }
        for n in range(29, 37):
            with self.assertRaises(ValueError):
                by_date(prices, n, 29)
        fee, allocation = by_date(prices, 37, 29)
        self.assertEqual((fee, allocation), (223, (2, 7, 5, 8, 5, 8, 2)))
        self.assertEqual(min(sum(allocation) - lost - 1 for lost in allocation), 28)
        self.assertEqual(by_date(prices, 38, 29)[0], 229)

    def test_two_directions_share_a_cap(self):
        fees = {"d0b": [0, 1, 2], "d1a": [0, 3, 6], "d0a": [0, 1, 2], "d2b": [0, 4, 8]}
        first = by_date(fees, 6, 4)
        self.assertEqual(first[0], 16)
        self.assertEqual(first[1][0] + first[1][2], 2)
        reverse = dict(reversed(fees.items()))
        second = by_date(reverse, 6, 4)
        self.assertEqual(dict(zip(fees, first[1])), dict(zip(reverse, second[1])))
        # Three recorder streams on just two dates cannot meet this requirement.
        with self.assertRaises(ValueError):
            by_date({"d0a": [0, 1], "d0b": [0, 1], "d1a": [0, 1]}, 3, 2)

    def test_tiny_problems_against_all_assignments(self):
        rng = random.Random(5012)
        for _ in range(120):
            fees = {
                f"d{i // 2}{'ab'[i % 2]}": costs(
                    [rng.randint(1, 12) for _ in range(rng.randrange(4))]
                )
                for i in range(6)
            }
            total = rng.randint(2, 8)
            required = rng.randint(1, total)
            answer = exhaustive(fees, total, required)
            if answer is None:
                with self.assertRaises(ValueError):
                    by_date(fees, total, required)
            else:
                price, counts = by_date(fees, total, required)
                self.assertEqual(price, answer)
                self.assertEqual(price, sum(fees[k][j] for k, j in zip(fees, counts)))
                self.assertEqual(sum(counts), total)
                self.assertGreaterEqual(
                    total - max(sum(counts[i : i + 2]) for i in (0, 2, 4)), required
                )

    def test_stale_list_and_joint_loss(self):
        def fixture(counts):
            groups = {}
            marks = set()
            for d, (n, active) in enumerate(zip([4, 8, 12, 10, 5, 12, 4], counts)):
                tag = f"d{d}a"
                slots = [((1000 * i + 1) * US, (1000 * i + 151) * US) for i in range(n)]
                x = [(1000 * i + 1 + 25 * j) * US for i in range(active) for j in range(6)]
                groups[tag] = (x, slots, 28 * US)
                marks.update((tag, i, v - US) for i, v in enumerate(x))
            return groups, marks

        groups, old = fixture([0, 7, 5, 9, 5, 7, 2])
        self.assertEqual(min(date_losses(groups, old).values()), 26)
        with TemporaryDirectory() as d, patch("blind.study", return_value=(groups, old, 55, {})):
            folder = Path(d) / "forms"
            with self.assertRaisesRegex(ValueError, "date loss"):
                create(Path(d), "terminal", folder)
            self.assertFalse(folder.exists())
        groups, marks = fixture([2, 7, 5, 7, 5, 7, 2])
        self.assertEqual(min(date_losses(groups, marks).values()), 28)
        # Drop a seven-group date AND one additional mark on a different date.
        mark = next(t for t in marks if t[0] == "d0a")
        self.assertEqual(date_losses(groups, marks - {mark})["d3"], 27)


if __name__ == "__main__":
    unittest.main(verbosity=2)
