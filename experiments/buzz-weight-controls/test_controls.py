"""Small synthetic examples for the two solvers. No study data required."""

import runpy
import unittest
from fractions import Fraction as Q
from pathlib import Path

score = runpy.run_path(str(Path(__file__).with_name("score.py")))
check = runpy.run_path(str(Path(__file__).with_name("check.py")))


def synthetic(group, response, phase=0):
    """Invent two series. A moves 10 m per minute. B only moves after A's mark."""
    a, b = score["PAIRS"][group]
    data = {a: {}, b: {}}
    for i in range(60 * score["EXPECTED"][group][0]):
        j = i % 60
        exposure = int(10 <= j < 50)
        data[a][600 * i] = (10 * i, int(j == 17), exposure)
        data[b][600 * i + phase] = (response if j == 20 else 0, 0, exposure)
    return data


class Controls(unittest.TestCase):
    def test_planted_and_absent(self):
        for response, expected in ((5, [(0, 1, False)]), (0, [])):
            samples, tests = [], []
            for group, tags in score["PAIRS"].items():
                data = synthetic(group, response)
                rows, before, excluded = score["panel"](data, group)
                self.assertEqual(len(before), len(rows))
                self.assertEqual(excluded, {"early": 2 * score["EXPECTED"][group][0]})
                samples.append(check["recount"](data, tags))
                tests.extend(score["comparisons"](rows))
            check["verify"](samples, tests, score)
            self.assertEqual(score["wins"](tests), expected)

    def test_missing_and_staggered(self):
        data = synthetic("241", 5, phase=230)
        a, b = score["PAIRS"]["241"]
        for shift in (-20, 0, 20):
            rows, _, _ = score["panel"](data, "241", shift)
            self.assertEqual(sum(r.mark for r in rows), 3)
            self.assertTrue(all(r.y == 5 and r.tag == b for r in rows if r.mark))
        data[b][600 * 20 + 230] = (float("nan"), 0, 1)
        data[a][600 * 77] = (770, float("nan"), 1)
        rows, _, excluded = score["panel"](data, "241")
        self.assertEqual(sum(r.mark for r in rows), 1)
        self.assertGreater(excluded["target"], 0)
        self.assertGreater(excluded["history"], 0)
        terms = check["recount"](data, (a, b))
        check["verify"]([terms], score["comparisons"](rows), score)

    def test_tie_inside_winning_range(self):
        constant = (Q(0), Q(0), {})
        valley = (Q(1), Q(-2), {Q(1, 2): Q(4)})
        self.assertEqual(
            score["wins"]([(constant, valley)]), [(0, Q(1, 2), False), (Q(1, 2), 1, True)]
        )


if __name__ == "__main__":
    unittest.main()
