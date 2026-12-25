"""Synthetic checks and full case-level agreement with the independent solver."""
from pathlib import Path
import csv
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edge_types as e


class Tests(unittest.TestCase):
    def setUp(self):
        self.t = {k: np.array([i]*4 if k in e.FIVE else [i]*3, float)
                  for i, k in enumerate(e.LABELS, 10)}
        self.t["1+1+3"] = np.array([1., 2., 3., 4.])
        self.t["2+3"] = np.array([6., 7., 8., 9.])
        self.t["4D"] = np.array([2.1, 3., 4.])

    def test_visible(self):
        x = np.array([[1., 2., 3., 4.]])
        for v, answer in (("clean", [1, 2, 3, 4]), ("first", [2, 3, 4]), ("last", [1, 2, 3])):
            self.assertEqual(e.visible(x, v).tolist(), [answer])

    def test_same_label_competes_once(self):
        self.t["1+1+3"] = np.array([1.]*4)
        p, runner, _, _, keep = e.choices(np.ones((1, 3)), self.t, "mixed")
        self.assertEqual(p[0], "1+1+3")
        self.assertNotEqual(runner[0], p[0])
        self.assertTrue(keep[0])

    def test_lost_side_hidden(self):
        x = np.array([[2., 3., 4.], [1., 2., 3.]])
        self.assertEqual(e.choices(x, self.t, "mixed")[0].tolist(), ["1+1+3"]*2)
        self.assertFalse(np.array_equal(e.choices(x, self.t, "side", "first")[2],
                                        e.choices(x, self.t, "side", "last")[2]))

    def test_true_four_can_compete(self):
        x = np.array([[2.1, 3., 4.]])
        self.assertEqual(e.choices(x, self.t, "mixed")[0][0], "4D")
        self.assertEqual(e.choices(x, self.t, "restricted")[0][0], "1+1+3")

    def test_ties_and_rejection(self):
        self.t["4D"] = np.array([2., 3., 4.])
        p, _, _, _, keep = e.choices(np.array([[2., 3., 4.], [100.]*3]), self.t, "mixed")
        self.assertEqual(p[0], "1+1+3")
        self.assertFalse(any(keep))

    def test_training_only(self):
        rows = [(i, "2008-01-01", k, tuple(np.exp(v))) for i, (k, v) in enumerate(self.t.items())]
        test = [(100, "2010-01-01", "5R1", tuple(np.exp([1., 2., 3., 4.])))]
        more = [(101, "2011-01-02", "5R3", (2., 3., 7., 8.))]
        a, b = e.score(rows, test, ("restricted",)), e.score(rows, test+more, ("restricted",))
        for key, d in a.items():
            self.assertEqual(d["pred"][0], b[key]["pred"][0])
            self.assertAlmostEqual(d["d1"][0], b[key]["d1"][0])


def compare(left, right):
    def rows(p):
        with open(p, encoding="utf-8", newline="") as f:
            return sorted(tuple(r[k] for k in ("line", "view", "mode", "pred", "keep"))
                          for r in csv.DictReader(f))
    a, b = rows(left), rows(right)
    if a != b or len(a) != 23598 or len({r[:3] for r in a}) != len(a):
        raise ValueError("Incomplete or conflicting independent decisions")
    print("Agreed on all", len(a), "row/view/mode decisions and retention flags")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        compare(*sys.argv[1:])
        del sys.argv[1:]
    unittest.main()
