"""Synthetic release-screen checks for T-271. No input files required."""
import sys
import unittest
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_shape as p
import partner_shape_release as release


def mark(row, tag, role, start, n=5):
    return p.Mark(row, tag + "_test", role, D(start), (D(".25"),) * (n - 1))


class ReleaseTests(unittest.TestCase):
    def test_inclusive_last_click(self):
        # The fifth click precedes the flag, but the sixth lands on it.
        edge = mark(2, "sw106a", 2, "30653.75", 6)
        self.assertTrue(release.keep(edge, None))
        self.assertFalse(release.keep(edge, 0))
        self.assertTrue(release.keep(mark(3, "sw106a", 2, "30653.749999", 6), 0))
        self.assertFalse(release.keep(mark(4, "sw106a", 2, "30653.750001", 6), 0))

    def test_buffer(self):
        edge = mark(2, "sw106a", 1, "30624")
        self.assertTrue(release.keep(edge, 0))
        self.assertFalse(release.keep(edge, 30))
        self.assertTrue(release.keep(mark(3, "sw106a", 1, "30623.999999"), 30))

    def test_tag_specific(self):
        self.assertFalse(release.keep(mark(2, "sw090b", 1, "33000"), 0))
        self.assertTrue(release.keep(mark(3, "sw090a", 1, "33000"), 30))

    def test_comparison_tag_filtered_before_disputes(self):
        calls = [mark(17, "sw106a", 1, "2"), mark(33, "sw106b", 1, "32174")]
        self.assertEqual(release.prepare(calls, None)[1], {17, 33})
        kept, bad, _, _ = release.prepare(calls, 0)
        self.assertEqual([m.row for m in kept], [17])
        self.assertFalse(bad)

    def test_candidate_rebuilt_before_scoring(self):
        # A long overlapping mark would intervene at A5. Its last click
        # reaches the flag. Dropping it reveals the next eligible B.
        calls = [mark(3, "sw106a", 2, "30646"), mark(5, "sw106a", 1, "30648"),
                 mark(8, "sw106a", 2, "30650"), mark(9, "sw106a", 3, "30651", 17),
                 mark(13, "sw106a", 1, "30652")]
        self.assertEqual(release.prepare(calls, None)[2], [])
        rows = release.prepare(calls, 0)[2]
        self.assertEqual([(r["a"], r["b"]) for r in rows], [(8, 13)])
        self.assertEqual(release.prepare(calls, 30)[2], [])


if __name__ == "__main__":
    unittest.main()
