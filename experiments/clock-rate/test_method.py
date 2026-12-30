"""Synthetic checks for file boundaries, sign, timing and coverage."""

import io
import sys
import unittest
from contextlib import redirect_stdout
from math import nan
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rate


def ping(slot, t, a, b, distance=0, files=("a", "b")):
    return rate.Ping(slot, t, files, a, b, distance)


class ClockTests(unittest.TestCase):
    def test_missing_values_keep_schedule_slots(self):
        a = rate.Mark(b"a", 12, 0.25, 555)
        b = rate.Mark(b"b", 17, 0.5, 200)
        rows = [(20, a, b._replace(time=nan)), (40, a._replace(start=nan), b),
                (60, a, b._replace(distance=-1)), (80, a, b)]
        self.assertEqual([p.slot for p in rate.pair(rows)], [2, 4])
        self.assertEqual(rate.pair(rows, True), [ping(4, 80, 12.25, 17.5, 355, (b"a", b"b"))])

    def test_no_bridge_between_files_or_short_gaps(self):
        data = [ping(1, 0, 0, 0), ping(30, 580, 580, 580), ping(31, 600, 600, 600),
                ping(61, 1200, 1200, 100, files=("a", "b2"))]
        self.assertEqual(list(rate.contrasts(data, 1500, 600)), [(1, 31, 600, 0)])
        self.assertEqual(rate.timing(data), (True, 0))

    def test_timing_limit_and_repeated_mark(self):
        first = ping(1, 0, 1, 0)
        self.assertEqual(rate.timing([first, ping(2, 20, 14, 20)]), (True, 7))
        self.assertFalse(rate.timing([first, ping(2, 20, 13.999, 20)])[0])
        self.assertFalse(rate.timing([first, ping(2, 1, 1, 1)])[0])

    def test_negative_rate_and_changing_range(self):
        rows = [ping(1, 0, 50, 70), ping(51, 1000, 1050.094594, 1070, 150)]
        pairs = list(rate.contrasts(rows, 1500, 600))
        for error, expected in zip(rate.score(pairs), (0, 5.406, 10.812)):
            self.assertAlmostEqual(error, expected)
        self.assertEqual(rate.compare(pairs)[:3], (1, 0, 0))
        self.assertAlmostEqual(rate.score(list(rate.contrasts(rows, None, 600)))[0], 100)

    def test_half_span_per_file(self):
        rows = [ping(1, 0, 30, 10), ping(51, 1000, 1030, 1010),
                ping(71, 1400, 50, 1500, files=("a2", "b"))]
        span, limit, errors = rate.resolution(rows, 1500)
        self.assertEqual(span, 1000)
        self.assertAlmostEqual(limit, 1.3515)
        self.assertAlmostEqual(errors[0], 2.703)
        self.assertEqual(errors[1], 0)

    def test_minimum_contrast_and_endpoint_counts(self):
        pairs = [(1, i, 600, 0) for i in range(2, 12)]
        self.assertTrue(rate.supported(pairs))
        self.assertFalse(rate.supported(pairs[:-1]))
        self.assertFalse(rate.supported([(i, j, 600, 0)
                                         for j in range(2, 6) for i in range(1, j)]))

    def test_either_endpoint_in_omitted_block_can_break_coverage(self):
        for pairs in ([(1, i, 600, 0) for i in range(60, 90)],
                      [(i, 121, 600, 0) for i in range(1, 31)]):
            with redirect_stdout(io.StringIO()):
                self.assertIsNone(rate.omissions([pairs], [rate.score(pairs)]))


if __name__ == "__main__":
    unittest.main()
