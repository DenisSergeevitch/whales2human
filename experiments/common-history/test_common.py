"""Synthetic checks for the frozen history screen."""
from pathlib import Path
import runpy
from types import SimpleNamespace as Mark
import unittest

audit = runpy.run_path(str(Path(__file__).with_name('run.py')))


def retained(a, b, pairs):
    records = [dict(table=table, line=x, other_line=y) for table, x, y in pairs]
    streams = [[Mark(line=i, start=t) for i, t in side] for side in (a, b)]
    _, kept = audit['match']((Mark(start=5), Mark(start=15)),
                             (Mark(end=2), Mark(end=12)), streams,
                             audit['edges'](records))
    return [[m.line for m in side] for side in kept]


class HistoryTest(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(retained([], [], []), [[], []])
        self.assertEqual(retained([(1, 3)], [], [('S19A', 1, 2)]), [[], []])

    def test_window_before_degree(self):
        a = [(1, 2), (2, 5), (3, 1)]
        b = [(4, 12), (5, 15), (6, 11)]
        links = [('S19A', 4, 1), ('S19A', 1, 4), ('S19A', 2, 4),
                 ('S19A', 3, 4), ('S19A', 1, 5), ('S19A', 1, 6)]
        self.assertEqual(retained(a, b, links), [[1], [4]])

    def test_ambiguous_both_sides(self):
        a = [(1, 3), (2, 3), (3, 3)]
        b = [(4, 13), (5, 13), (6, 13)]
        links = [('S19A', 1, 4), ('S19A', 1, 5), ('S19A', 2, 5),
                 ('S19A', 3, 6), ('other', 3, 4)]
        self.assertEqual(retained(a, b, links), [[3], [6]])

    def test_no_transitive_match(self):
        self.assertEqual(retained([(1, 3)], [(2, 13)],
                                  [('S19A', 1, 7), ('S19A', 7, 2)]), [[], []])


if __name__ == '__main__':
    unittest.main()
