"""Made-up numbers for the follower-share estimate. Reads no forecast table."""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import share
import near


class Estimate(unittest.TestCase):
    def test_zero_noise_returns_the_planted_share(self):
        o = np.array([1.0, 2.0, 0.5, 1.5])
        x = np.array([1.5, 2.5, 1.0, 0.5])
        w = np.array([0.5, 0.5, 1.0, 1.0])
        for planted in (0.0, 0.1, 0.2, 0.4):
            y = o + planted * (x - o)
            got, denom = share.share_of(*_products(y, o, x, w), 0.0)
            self.assertGreater(denom, 0.0)
            self.assertAlmostEqual(got, planted, places=12)

        # One row, one day, products that are the float 0.2 exactly.
        # y = o + 0.2 * (x - o) is not that float, so it is not the border.
        layout = _one_day_layout()
        y = np.array([[0.2]])
        o = np.array([[0.0]])
        x = np.array([[1.0]])
        points, limits = share.intervals_of(y, o, x, layout, (0.68, 0.57, 0.81))
        self.assertEqual(float(points[0.68][0]), 0.2)
        undefined, found, verdicts = share.summarize(limits)
        self.assertEqual(undefined, 0)
        self.assertEqual(found, 1)
        self.assertEqual(verdicts[0.2], (0, 0, 1))
        y = np.array([[0.0]])
        points, limits = share.intervals_of(y, o, x, layout, (0.68,))
        self.assertEqual(float(points[0.68][0]), 0.0)
        undefined, found, verdicts = share.summarize(limits)
        self.assertEqual(undefined, 0)
        self.assertEqual(found, 0)
        self.assertEqual(verdicts[0.2][0], 1)

    def test_nonpositive_denominator_is_cannot_tell(self):
        layout = _two_day_layout()
        # Every day has xx - xo < 0, so every draw is negative.
        y = np.array([[0.0, 0.0]])
        o = np.array([[3.0, 3.0]])
        x = np.array([[1.0, 1.0]])
        _points, limits = share.intervals_of(y, o, x, layout, (0.68,))
        undefined, found, verdicts = share.summarize(limits)
        self.assertEqual(undefined, 1)
        self.assertEqual(found, 0)
        for asked in (0.1, 0.2, 0.4):
            self.assertEqual(verdicts[asked], (0, 1, 0))
            self.assertEqual(share.verdict_of(np.nan, np.nan, np.nan, np.nan, asked), "CANNOT TELL")

        # A denominator of zero is the same word.
        layout1 = _one_day_layout()
        y = np.array([[0.0]])
        o = np.array([[1.0]])
        x = np.array([[1.0]])
        got, denom = share.share_of(*_products(y[0], o[0], x[0], layout1["w"]), 0.0)
        self.assertEqual(denom, 0.0)
        self.assertTrue(np.isnan(got))
        _points, limits = share.intervals_of(y, o, x, layout1, (0.68,))
        undefined, found, verdicts = share.summarize(limits)
        self.assertEqual(undefined, 1)
        self.assertEqual(found, 0)
        self.assertEqual(verdicts[0.2][1], 1)

    def test_verdict_words_at_the_borders(self):
        self.assertEqual(share.verdict_of(0.0, 0.19, 0.0, 0.19, 0.2), "STILL EXCLUDED")
        self.assertEqual(share.verdict_of(0.0, 0.2, 0.0, 0.2, 0.2), "COULD HAVE HIDDEN")
        self.assertEqual(share.verdict_of(0.0, 0.19, 0.0, 0.2, 0.2), "CANNOT TELL")
        self.assertEqual(share.verdict_of(-0.2, 0.5, -0.1, 0.3, 0.2), "COULD HAVE HIDDEN")
        self.assertEqual(share.verdict_of(0.01, 0.15, np.nan, np.nan, 0.2), "CANNOT TELL")
        self.assertTrue(share.is_found(0.01, 0.15, 0.02, 0.15))
        self.assertEqual(share.verdict_of(0.01, 0.15, 0.02, 0.15, 0.2), "STILL EXCLUDED")
        self.assertFalse(share.is_found(0.0, 0.15, 0.02, 0.15))
        self.assertFalse(share.is_found(-0.01, 0.3, 0.02, 0.3))
        self.assertFalse(share.is_found(0.01, 0.3, np.nan, np.nan))

    def test_the_trial_counts_the_same_words(self):
        # summarize is what the trial prints. It must count as verdict_of and is_found say, study by study.
        low57 = np.array([0.00, 0.00, 0.00, 0.01, 0.00, -0.01, 0.01, np.nan])
        high57 = np.array([0.19, 0.20, 0.19, 0.15, 0.15, 0.30, 0.30, np.nan])
        low81 = np.array([0.00, 0.00, 0.00, 0.02, 0.02, 0.02, np.nan, 0.02])
        high81 = np.array([0.19, 0.20, 0.20, 0.15, 0.15, 0.30, np.nan, 0.15])
        undefined, found, verdicts = share.summarize({0.57: (low57, high57), 0.81: (low81, high81)})
        self.assertEqual(undefined, 2)
        self.assertEqual(found, 1)
        # A fifth: studies 0, 3 and 4 are below at both; 1 and 5 are at or above at both; 2 is split; 6 and 7 have no interval.
        self.assertEqual(verdicts[0.2], (3, 3, 2))
        for asked in share.ASKED:
            words = [share.verdict_of(a, b, c, d, asked) for a, b, c, d in zip(low57, high57, low81, high81)]
            self.assertEqual(
                verdicts[asked],
                (words.count("STILL EXCLUDED"), words.count("CANNOT TELL"), words.count("COULD HAVE HIDDEN")),
            )
        self.assertEqual(found, sum(share.is_found(a, b, c, d) for a, b, c, d in zip(low57, high57, low81, high81)))

    def test_one_bad_redraw_leaves_no_interval(self):
        # Day 0 has a gap of +4, day 1 of -2. The whole is +2, so there is a point.
        # A redraw that picks day 1 twice has a gap of -4, and that one redraw is enough.
        layout = _two_day_layout()
        y = np.array([[0.5, 0.0]])
        o = np.array([[0.0, 3.0]])
        x = np.array([[2.0, 1.0]])
        points, limits = share.intervals_of(y, o, x, layout, (0.68,))
        self.assertTrue(np.isfinite(points[0.68][0]))
        undefined, found, verdicts = share.summarize(limits)
        self.assertEqual(undefined, 1)
        self.assertEqual(verdicts[0.2], (0, 1, 0))

    def test_interval_against_a_plain_loop_with_the_error_variance(self):
        rng = np.random.default_rng(5)
        layout = {
            "w": np.array([0.5, 0.5, 1.0, 0.25, 0.75, 1.0]),
            "g": np.array([0, 0, 1, 2, 2, 2]),
            "n_days": 3,
            "cos": np.array([1.0, 0.8, -0.6, 0.9, 1.0, 0.7]),
            "r2_comp": np.array([10.0, 20.0, 5.0, 15.0, 10.0, 25.0]),
            "n_comp": np.array([1, 2, 2, 1, 2, 2]),
            "copies": 1,
        }
        o = rng.normal(size=(2, 6)) * 0.2
        x = 3.0 + rng.normal(size=(2, 6))
        y = o + 0.3 * (x - o) + rng.normal(size=(2, 6)) * 0.1
        _points, limits = share.intervals_of(y, o, x, layout, (0.68,))
        picks = np.random.default_rng(0).integers(3, size=(near.REPS, 3))
        for e in (0.57, 0.81):
            with_v = np.empty((2, near.REPS))
            without_v = np.empty((2, near.REPS))
            for r in range(near.REPS):
                top = np.zeros(2)
                gap = np.zeros(2)
                v = 0.0
                for d in picks[r]:
                    for i in np.flatnonzero(layout["g"] == d):
                        w = layout["w"][i]
                        top += w * (y[:, i] * x[:, i] - o[:, i] * x[:, i])
                        gap += w * (x[:, i] * x[:, i] - o[:, i] * x[:, i])
                        v += w * layout["cos"][i] ** 2 * layout["r2_comp"][i] / layout["n_comp"][i] ** 2
                with_v[:, r] = top / (gap - (e / 2.0) ** 2 * v)
                without_v[:, r] = top / gap
            want = np.percentile(with_v, [2.5, 97.5], axis=1)
            plain = np.percentile(without_v, [2.5, 97.5], axis=1)
            self.assertTrue(np.allclose(limits[e][0], want[0], rtol=0, atol=1e-12))
            self.assertTrue(np.allclose(limits[e][1], want[1], rtol=0, atol=1e-12))
            # The error variance has to matter here, or this test would not see it dropped.
            self.assertGreater(float(np.min(np.abs(want - plain))), 1e-4)

    def test_fading_series_has_the_asked_variance_and_correlation(self):
        phi = 0.9
        z = np.zeros((1, 30))
        z[0, 0] = 1.0
        z[0, 2] = -1.0
        got = share.stationary_series(z, phi, near.SHARED)
        step = np.sqrt(1.0 - phi * phi)
        u = np.zeros(30)
        u[0] = 1.0
        for m in range(1, 30):
            u[m] = phi * u[m - 1] + step * z[0, m]
        self.assertTrue(np.allclose(got[0], np.sqrt(near.SHARED) * u))

        rng = np.random.default_rng(0)
        draws = rng.standard_normal((8000, 30))
        for phi in (0.99, 0.95, 0.90):
            series = share.stationary_series(draws, phi, near.SHARED)
            var = float(np.var(series))
            self.assertLess(abs(var - near.SHARED) / near.SHARED, 0.05)
            corr = float(np.corrcoef(series[:, :-1].ravel(), series[:, 1:].ravel())[0, 1])
            self.assertLess(abs(corr - phi), 0.02)

    def test_trial_is_refused_when_a_check_fails(self):
        def failing():
            return ["check 1 error 0.68 share 0.0 s_hat 0.000000000000 FAIL"], None

        original = share.collect_checks
        share.collect_checks = failing
        try:
            with tempfile.TemporaryDirectory() as tmp:
                buf = io.StringIO()
                with redirect_stdout(buf):
                    code = share.cmd_trial(out_dir=tmp)
                text = buf.getvalue()
                self.assertEqual(code, 1)
                self.assertIn("trial refused: a check fails", text)
                self.assertIn("FAIL", text)
                self.assertFalse((Path(tmp) / "trial.txt").exists())
                self.assertTrue((Path(tmp) / "check.txt").is_file())
        finally:
            share.collect_checks = original


def _products(y, o, x, w):
    parts = near.parts_of(y, o, x, w)
    return parts[2], parts[5], parts[4]


def _one_day_layout():
    return {
        "w": np.array([1.0]),
        "g": np.array([0]),
        "n_days": 1,
        "cos": np.array([1.0]),
        "r2_comp": np.array([0.0]),
        "n_comp": np.array([1]),
        "copies": 1,
    }


def _two_day_layout():
    return {
        "w": np.array([1.0, 1.0]),
        "g": np.array([0, 1]),
        "n_days": 2,
        "cos": np.array([1.0, 1.0]),
        "r2_comp": np.array([0.0, 0.0]),
        "n_comp": np.array([1, 1]),
        "copies": 1,
    }


if __name__ == "__main__":
    unittest.main()
