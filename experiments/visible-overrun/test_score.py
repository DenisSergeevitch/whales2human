import unittest

from audit import bounds

from score import compare, flags, summarize, section_returns


class TestReturns(unittest.TestCase):
    def test_one_use(self):
        # Both flagged returns repeat. Choose two of three controls.
        fixed = [(1, False), (2, False)]
        choices = [(3, True), (4, True), (5, False)]
        self.assertEqual(bounds([(choices, fixed)]), (2, -2, -1))
        self.assertEqual(bounds([(fixed, choices)]), (2, 1, 2))

    def test_cutoff(self):
        own = [(0, 2, 3), (10, 4, 12)]
        marks = [(3, 3, 3), (5, 3, 4), (10, 3, 5)]
        ticks = {2: [0, 1, 2, 3]}
        classes = {4: 6}
        visible = section_returns(own, marks, ticks, classes, {3})
        self.assertEqual(list(visible), [(4, (10, False, True, False, False))])

    def test_strict(self):
        self.assertEqual(flags(4, 5, 6), (True, True))
        self.assertEqual(flags(4, 4, 6), (False, True))
        self.assertEqual(flags(4, 5, 4), (True, False))

    def test_timing_and_distance(self):
        key = ("106a", "section", 4)
        sample = [(key, (0, True, True, True, True)),
                  (key, (60, False, False, True, False)),
                  (key, (61, False, True, False, True))]
        self.assertEqual(summarize(sample, "primary"), [3, 3, 1, 1, 0, 2, .5, -1, .5])
        self.assertEqual(summarize(sample, "near"), [3, 2, 1, 1, 0, 1, 1])
        self.assertEqual(summarize(sample, "timing")[3:6], [1, 0, 1])
        self.assertEqual(summarize(sample, "clean")[3:6], [0, 0, 1])
        self.assertEqual(summarize(sample, "rotate")[3:6], [0, 2, 2])

    def test_fixed_margins(self):
        # One hit, one false alarm, one correct rejection.
        self.assertEqual(compare([(1, 1), (1, 0), (0, 0)]), (1, 0, 2, -2, 1))
        self.assertEqual(compare([(0, 1), (0, 0)]), (0, 0, 0, 0, 0))


if __name__ == "__main__":
    unittest.main()
