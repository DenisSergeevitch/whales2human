"""Synthetic checks only. None of these tests read the six tables."""
import runpy
import unittest
from itertools import combinations
from pathlib import Path
from random import Random

code = runpy.run_path(str(Path(__file__).with_name("score.py")))
matches, predict, shuffle = (code[k] for k in ("matches", "predict", "perturb"))


class Tests(unittest.TestCase):
    def test_delay_limits(self):
        for tick in (-30400, 30400):
            self.assertEqual(matches([tick], [0]), 1)
        self.assertEqual(matches([30401], [0]), 0)
        self.assertEqual(matches([0, 800], [400]), 1)
        self.assertEqual(matches([0, 10000], [2000, 12800]), 2)
        self.assertEqual(matches([0, 10000], [2000, 12801]), 1)

    def test_direct_enumeration(self):
        # For small lists try every ordered subset pairing at once.
        rng = Random(3288)
        for _ in range(120):
            a, b = (sorted(rng.sample(range(-32000, 35000), rng.randrange(1, 7))) for _ in range(2))
            best = 0
            for n in range(1, min(len(a), len(b)) + 1):
                for aa in combinations(a, n):
                    for bb in combinations(b, n):
                        d = [x-y for x, y in zip(aa, bb)]
                        if max(-30000, max(d)-400) <= min(30000, min(d)+400):
                            best = n
            self.assertEqual(matches(a, b), best)

    def test_vote(self):
        q = [0, 9000, 20000]
        refs = [q + [50000], q]
        self.assertEqual(predict(q, refs), [3, 3, 1])
        self.assertEqual(predict(q, refs[::-1]), [3, 3, 0])
        self.assertIsNone(predict(q, [q, q])[2])
        self.assertIsNone(predict(q, [[], q])[2])

    def test_kept_boundaries(self):
        q = [0, 8, 18, 33, 49, 60, 69, 79]
        # Median 10. A 15-tick gap can move, 16 must stay.
        variants = [shuffle(q, "2942", 53, i, True) for i in range(1, 20)]
        self.assertTrue(all(v[3:5] == [33, 49] for v in variants))
        self.assertTrue(any(v[2] != 18 for v in variants))
        self.assertTrue(any(shuffle(q, "2942", 53, i, False)[3] != 33 for i in range(1, 20)))
        for v in variants:
            self.assertEqual(sorted(code["gaps"](v)), sorted(code["gaps"](q)))

    def test_unmoved_and_distance(self):
        for q in ([], [2], [1, 2], [0, 2, 4, 6, 8]):
            self.assertEqual(shuffle(q, "2956", 4, 3, True), q)
        self.assertEqual(code["displaced"]([0, 2000], [-401, 400, 1599, 1600, 2401]), 3)

    def test_decision(self):
        values = {k: {"within": {"correct": 7128, "n": 80}}
                  for k in ("all", "one direction", "omit 1")}
        self.assertEqual(code["verdict"](values), "held on this roster")
        values["omit 1"]["within"]["correct"] += 1
        self.assertEqual(code["verdict"](values), "inconclusive")
        values["all"]["within"]["correct"] += 1
        self.assertEqual(code["verdict"](values), "failed")


if __name__ == "__main__":
    unittest.main()
