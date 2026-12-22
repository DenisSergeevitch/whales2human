"""Boundary, reference and masked-history checks for T-1316."""
import os
import unittest
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import combinations_with_replacement, permutations, product
from pathlib import Path

import pause_across_tags as p


def row(line, start, tag="A"):
    return p.Row(line, "day", tag, start, (), "rec", "")


class Timing(unittest.TestCase):
    def test_edges(self):
        self.assertIsNone(p.gap(10, (1, 11)))
        self.assertIsNone(p.gap(10, (1, 5, 10, 12)))
        self.assertEqual(p.gap(10, (1, 5, 11, 20)), 5)
        self.assertEqual(p.gap(10*p.SEC, (0, 1)), 10*p.SEC - 1)
        self.assertIsNone(p.gap(10*p.SEC + 1, (0, 1)))
        v = p.View(row(2, 10), row(1, 1), 2500*p.MS, False)
        self.assertFalse(v.short)
        self.assertTrue(v._replace(pause=v.pause-1).short)

    def test_do_not_bridge(self):
        rows = [row(i, t) for i, t in enumerate((1, 5, 5, 9, 12, 15))]
        marks = {r.line: (r.start, r.start + 1) for r in rows}
        marks[4] = (12,)  # no second click yet
        self.assertEqual(p.freeze({"rec": rows[::-1]}, marks), {4: (rows[3], 2)})

    def test_rotation_mean(self):
        flags = [(1, 0), (1, 1), (0, 0), (0, 0), (1, 0)]
        labels = [(0, 1), (1, 0), (0, 0), (1, 1), (1, 1)]
        def view(i, k):
            tag = "AB"[k]
            return p.View(row(i, i, tag), row(i-1, i-1, tag),
                          p.SEC if flags[i][k] else 4*p.SEC, labels[i][k])
        n = len(flags)
        day = p.score([(view(i, 0), view(i, 1)) for i in range(n)])["day"]
        totals = [sum(flags[i][k] == labels[(i+h) % n][1-k]
                      for i in range(n) for k in (0, 1)) for h in range(n)]
        self.assertEqual(day["null"], Fraction(sum(totals), n))
        self.assertEqual(day["tp"] + day["tn"], totals[0])

    def test_joint_ceiling_against_all_permutations(self):
        states = list(product((0, 1), repeat=2))
        for left, right in product(combinations_with_replacement(states, 3), repeat=2):
            brute = max(sum((a == c) + (b == d)
                            for (a, b), (c, d) in zip(left, perm))
                        for perm in permutations(right))
            self.assertEqual(p.ceiling(left, right), brute)


@unittest.skipUnless(os.environ.get("S19A_CSV"), "set S19A_CSV to replay the pinned table")
class Source(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with redirect_stdout(StringIO()):
            tags, cls.recs, cls.marks, roles = p.read(Path(os.environ["S19A_CSV"]))
            cls.flags = p.freeze(cls.recs, cls.marks)
            cls.pairs = p.links(tags)
            cls.rows = p.evaluate(cls.pairs, cls.flags, roles)

    def test_every_onset_with_future_removed(self):
        seen = 0
        for rows in self.recs.values():
            for t in rows:
                # Keep simultaneous starts. Remove all role, count and interval
                # fields and physically cut each click list at the target time.
                past = [r._replace(gaps=()) for r in rows if r.start <= t.start]
                marks = {r.line: tuple(x for x in self.marks[r.line] if x <= t.start)
                         for r in past}
                actual = p.freeze({"prefix": past}, marks)
                self.assertEqual(t.line in actual, t.line in self.flags)
                if t.line in actual:
                    old, pause = self.flags[t.line]
                    self.assertEqual(actual[t.line], (old._replace(gaps=()), pause))
                seen += 1
        self.assertEqual(seen, 3933)

    def test_denominators_and_disagreements(self):
        self.assertEqual((len(self.flags), len(self.pairs), len(self.rows)), (3177, 304, 250))
        self.assertEqual(sum(a.short != b.short for a, b in self.rows), 0)
        self.assertEqual(sum(a.switch != b.switch for a, b in self.rows), 13)
        counts = p.score(self.rows)
        self.assertEqual(len(counts), 5)
        self.assertEqual([sum(d[key] for d in counts.values())
                          for key in ("tp", "fp", "fn", "tn", "informative")],
                         [114, 26, 77, 283, 166])
