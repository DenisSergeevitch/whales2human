"""No source files or completed ratings required."""
import tempfile
from pathlib import Path
import unittest

from blind import assess, miss_probability, score, tail
from omissions import coverage, flank, S, ticks
from review import ratings


class BlindControls(unittest.TestCase):
    def setUp(self):
        self.key = [dict(clip_id=str(i), target=int(i < 17), original=int(17 <= i < 34),
                         seconds="0 59") for i in range(56)]
        self.form = [dict(clip_id=r["clip_id"], status="COMPLETE",
                          fifths_s="5 64.99" if r["original"] else "") for r in self.key]

    def test_fixed_sample_and_mask(self):
        self.assertGreater(tail(0, 16), .05)
        self.assertAlmostEqual(tail(0), .04915270290535687)
        self.assertEqual(miss_probability(17, 1.), tail(0))
        self.assertLess(miss_probability(22, .8), .05)
        self.assertGreater(miss_probability(21, .8), .05)
        self.assertEqual(assess(self.key, self.form)["conditional_tail"], tail(0))
        self.form[0]["fifths_s"] = "6 63.999"
        self.assertEqual(assess(self.key, self.form)["new_ascents"], 0)
        self.form[0]["fifths_s"] = "5 64.99"
        result = assess(self.key, self.form)
        self.assertEqual(result["new_ascents"], 1)
        self.assertGreater(result["conditional_tail"], .05)

    def test_incomplete_or_missed_controls(self):
        for status in ("PENDING", "NO_AUDIO", "UNCLEAR"):
            self.form[55]["status"] = status
            self.assertIsNone(assess(self.key, self.form)["conditional_tail"])
        self.form[55]["status"] = "COMPLETE"
        self.form[18]["fifths_s"] = ""
        result = assess(self.key, self.form)
        self.assertIsNone(result["conditional_tail"])
        self.assertEqual(result["status"], "CONTROL_MISSES")

    def test_invalid_ratings_or_key(self):
        for status, points in [("PENDING", "6"), ("COMPLETE", "65"), ("COMPLETE", "NaN"),
                               ("COMPLETE", "4.99"), ("?", "")]:
            self.form[0].update(status=status, fifths_s=points)
            with self.assertRaises(ValueError):
                list(ratings(self.key, self.form))
        self.form[0].update(status="COMPLETE", fifths_s="")
        for bad in [self.form[:-1], self.form + self.form[:1], self.form[1:] + self.form[1:2]]:
            with self.assertRaises(ValueError):
                assess(self.key, bad)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "wrong.csv"
            p.write_text("different sample")
            with self.assertRaises(ValueError):
                score(p, self.form)


class MaskControls(unittest.TestCase):
    def test_union_coverage_and_exclusive_end(self):
        clips = {"t": [(0, 3*S, 1), (S, 4*S, 2), (4*S, 8*S, 3)]}
        self.assertEqual(coverage([(0, 2*S), (3*S, 4*S)], "t", clips), (3, "1 2"))
        self.assertEqual(ticks("7266.73660417"), 72667366042)

    def test_keep_the_central_minutes_out_of_the_flanks(self):
        self.assertEqual(flank([-60*S, 0, 60*S-1, 300*S], 0), 0)
        self.assertEqual(flank([-300*S], 0), 1)
        self.assertEqual(flank([60*S], 0), 1)
