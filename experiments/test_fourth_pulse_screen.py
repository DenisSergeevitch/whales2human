"""Boundary, reuse and prefix checks for T-1271."""
import csv
import os
import unittest
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path

import fourth_pulse_screen as screen


def row(i: int, tag: str, t: int, credit: str = "0.0"):
    return screen.Row(i, "2015-03-19", tag, t * screen.SEC,
                      (i // 10 * screen.SEC + 1,) * 3, "excerpt", credit)


class Checks(unittest.TestCase):
    def test_exact_warning_and_bands(self):
        triple = {"IPI1": "1.60", "IPI2": "1.69", "IPI3": "1.69"}
        self.assertEqual(screen.prefix(triple), (False, 0))
        self.assertEqual(screen.prefix(dict(triple, IPI3="1.69001")), (True, 0))
        self.assertEqual(screen.prefix(dict(triple, IPI2="2.72", IPI3="2.73")), (True, 1))
        for bad in ("", "0", "-1", "65535", "NaN", "Inf"):
            self.assertIsNone(screen.prefix(dict(triple, IPI1=bad)))

    def test_support_and_no_multi_tag_reuse(self):
        tags = {"a": [row(10, "a", 0), row(20, "a", 60)],
                "b": [row(11, "b", 1), row(21, "b", 61)]}
        self.assertEqual([p[2] for p in screen.links(tags)], [False, True])
        self.assertEqual(screen.links(dict(tags, c=[row(12, "c", 0)])), [])
        tied = dict(tags, a=tags["a"] + [row(30, "a", 0)])
        self.assertEqual(screen.links(tied), [])

    def test_fourth_is_separate_and_counted_once(self):
        a, b = row(1, "a", 0), row(2, "b", 1)
        f = {1: screen.Flag(True, 2), 2: screen.Flag(False, 2)}
        for val, outcome in [(D("3.1"), False), (D("3.10001"), True), (None, None)]:
            cells = screen.trials([(a, b, False)], f, {1: D("3"), 2: val})
            self.assertEqual(list(cells.values()), [[(True, outcome)]] if val else [])

    def test_equal_budget_and_singleton(self):
        d = screen.summarize({("d", "a"): [(True, True), (False, True), (False, False)],
                              ("d", "b"): [(True, False)]})["d"]
        self.assertEqual((d["hits"], d["false"], d["misses"], d["clear"]), (1, 1, 1, 1))
        self.assertEqual((d["expected"], d["best"], d["mixed"]), (Fraction(2, 3), 1, 1))

    @unittest.skipUnless(os.getenv("S19A_CSV"), "provide S19A_CSV for full prefix replay")
    def test_remove_every_field_except_three(self):
        path = Path(os.environ["S19A_CSV"])
        _, full, _ = screen.load(path)
        with path.open(encoding="utf-8", newline="") as src:
            for i, r in enumerate(csv.DictReader(src), 2):
                if int(r["nClicks"]) >= 3:
                    cut = {k: r[k] for k in ("IPI1", "IPI2", "IPI3")}
                    self.assertEqual(screen.prefix(cut), full[i], i)
                else:
                    self.assertIsNone(full[i])
        self.assertEqual(len(full), 3933)

    @unittest.skipUnless(os.getenv("S19A_CSV"), "provide S19A_CSV for the paired replay")
    def test_published_miss_and_daily_counts(self):
        tags, flags, fourth = screen.load(Path(os.environ["S19A_CSV"]))
        pairs = screen.links(tags)
        self.assertIn((3554, 3648), [(x.line, y.line) for x, y, _ in pairs])
        self.assertFalse(flags[3554].warn or flags[3648].warn)
        self.assertEqual(fourth[3554] - fourth[3648], D("1.4333334"))
        daily = screen.summarize(screen.trials(pairs, flags, fourth))
        self.assertEqual([(v["hits"], v["false"], v["misses"], v["clear"])
                          for _, v in sorted(daily.items())],
                         [(5, 4, 10, 17), (0, 3, 1, 7), (12, 13, 20, 119), (3, 5, 2, 26)])
