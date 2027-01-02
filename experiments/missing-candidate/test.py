"""Small boundary and masking checks without recordings."""
from itertools import product
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parent
run = runpy.run_path(str(HERE / "run.py"))
check = runpy.run_path(str(HERE / "check.py"))


def sample(n, bearing, p, t=0):
    return dict(line=n, way=bearing*1000, time=t, site="A", A=p, C=p,
                **{"": p})


class Matched(unittest.TestCase):
    def setUp(self):
        self.i, self.j, self.k = sample(2, 359, 6000), sample(3, 4, 6100), sample(4, 9, 6000)
        self.q = sample(5, 1, 6020, 60)
        self.g = {("A", 0): [self.i, self.j, self.k], ("A", 60): [self.q]}

    def test_angles_and_missing_origin(self):
        self.assertEqual(run["angle"](self.i, self.j), 5000)
        self.assertEqual(run["angle"](self.i, self.q), 2000)
        # The withheld source and its substitute may sound exactly the same.
        self.assertEqual(run["candidates"](self.g, self.q, ""),
                         (5, [(self.i, self.j, self.k)]))
        self.j[""] -= 1
        self.assertEqual(run["candidates"](self.g, self.q, "")[0], 4)

    def test_no_choice_by_query_value(self):
        before = run["candidates"](self.g, self.q, "")[1]
        self.q[""] = 9500
        self.g["A", 120] = [sample(6, 10, 7100, 120)]
        self.assertEqual(run["candidates"](self.g, self.q, "")[1], before)
        self.i["C"] = 7999
        self.assertEqual(run["candidates"](self.g, self.i, "C")[1], before)

    def test_unreadable_nearby_tracks_count(self):
        self.g["A", 0].append(sample(8, 2, None))
        self.assertEqual(run["candidates"](self.g, self.q, "")[0], 0)
        self.g["A", 0].pop()
        self.g["A", 60].append(sample(9, 0, None, 60))
        self.assertEqual(run["candidates"](self.g, self.q, "")[0], 0)

    def test_common_channels(self):
        a = {"delays": [0]*5}
        for seq, result in [([0, 100, 150, 310, None], False),
                            ([0, 100, 151, 310, None], True),
                            ([0, 200, 400, None, None], False)]:
            self.assertEqual(run["separate"](a, {"delays": seq}), result)

    def test_admission_boundary_and_ties(self):
        score = run["scores"]
        self.assertEqual(score([dict(pulse=(100, 101, 105))]), (1, 1, 0, 1, 1))
        self.assertEqual(score([dict(pulse=(80, 80, 80))]), (0, 0, 1, 0, 0))
        self.assertEqual(score([dict(pulse=(99, 200, 100))]), (1, 1, 1, 0, 1))

    def test_exhaustive_ceiling(self):
        triples = list(product((0, 97, 100, 136), repeat=3))
        for step in (1, 3, 7, 17):
            seq = triples[1::step]
            self.assertEqual(run["limit"]([dict(pulse=r) for r in seq], "pulse"),
                             check["sweep"](seq, 0))

    def test_joint_click_window(self):
        overlap = runpy.run_path(str(HERE / "overlap.py"))["overlap"]
        trains = [list(range(1, 12)), list(range(2, 9)), list(range(-1, 10))]
        self.assertEqual(overlap(trains), 5)
        self.assertEqual(overlap([*trains[:2], [1, 2, 3, 4, 5, 6, 8]]), 4)
        self.assertEqual(overlap([*trains[:2], [12, 13]]), 0)
        self.assertIsNone(overlap([*trains[:2], None]))


if __name__ == "__main__":
    unittest.main()
