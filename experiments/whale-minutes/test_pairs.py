"""python3 test_pairs.py"""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # for python3 -I
import pairs


def minute(whale, bearing, height=0, depth="", away="", clicks=30, recording="20190101T000000Z", n=3):
    return {
        "recording": recording,
        "whale": str(whale),
        "minute": str(n),
        "clicks": str(clicks),
        "bearing": str(bearing),
        "height": str(height),
        "depth": str(depth),
        "range": str(away),
    }


class Pairs(unittest.TestCase):
    def test_across_the_back(self):  # bearings run from -180 to 180
        self.assertEqual(pairs.pair(minute(0, 179), minute(1, -179)), ("2.0", "2.0", "", ""))
        self.assertEqual(pairs.pair(minute(0, -179), minute(1, 179)), ("-2.0", "2.0", "", ""))

    def test_one_above_the_other(self):
        self.assertEqual(pairs.pair(minute(0, 40, 10), minute(1, 40, 55)), ("0.0", "45.0", "", ""))

    def test_distance(self):  # 300 and 400 m away at a right angle, then 1,200 m deeper
        self.assertEqual(pairs.pair(minute(0, 0, 0, 100, 300), minute(1, 90, 0, 100, 400))[2:], ("500", "0"))
        self.assertEqual(pairs.pair(minute(0, 0, 0, 100, 300), minute(1, 90, 0, 1300, 400))[2:], ("1300", "1200"))

    def test_silent_or_elsewhere_is_no_pair(self):
        some = [minute(0, 0), minute(1, 20, clicks=0), minute(2, 40), minute(10, 60), minute(3, 0, n=4), minute(4, 0, recording="20190101T002000Z")]
        self.assertEqual([r[1:4] for r in pairs.pairs(some)], [(3, "0", "2"), (3, "0", "10"), (3, "2", "10")])


if __name__ == "__main__":
    unittest.main()
