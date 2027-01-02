"""Made-up numbers for the near-follower rules. Reads no forecast table."""
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import near


class Rules(unittest.TestCase):
    def test_past_mean_is_strict_and_a_missing_range_is_not_near(self):
        self.assertTrue(near.past_mean_near([1199.9], 1200))
        self.assertFalse(near.past_mean_near([1200], 1200))
        self.assertTrue(near.past_mean_near([500, 1899], 1200))
        self.assertFalse(near.past_mean_near([500, 1900], 1200))
        self.assertFalse(near.past_mean_near([999, 1001], 1000))
        self.assertTrue(near.past_mean_near([999, 1001], 1200))
        self.assertFalse(near.past_mean_near([1000, np.nan], 1200))
        self.assertFalse(near.past_mean_near([], 1200))

    def test_recording_weights_sum_to_one(self):
        w = near.recording_weights([1.0, 1.0, 0.5], ["b", "b", "a"])
        self.assertTrue(np.allclose(w, [0.5, 0.5, 1.0]))
        self.assertAlmostEqual(w[:2].sum(), 1.0)
        self.assertAlmostEqual(w[2], 1.0)

    def test_turn_cosine(self):
        self.assertAlmostEqual(near.turn_cos(0, 0), 1.0)
        self.assertAlmostEqual(near.turn_cos(60, 0), 0.5)
        self.assertAlmostEqual(near.turn_cos(180, 0), -1.0)
        self.assertAlmostEqual(near.turn_cos(20, 80), 0.5)

    def test_minute_error_at_two_kilometres_equals_wrong(self):
        # size 1 and a raw t equal to sqrt(5/3) cancel, so the minute at 2 km is `wrong`.
        for wrong in (0.57, 0.68, 0.81):
            got = near.minute_error(wrong, 2000.0, 1.0, near.T_SCALE)
            self.assertAlmostEqual(float(got), wrong)
        self.assertAlmostEqual(float(near.minute_error(0.68, 1200.0, 1.0, near.T_SCALE)), 0.68 * 0.6)
        self.assertAlmostEqual(float(near.minute_error(0.68, 1000.0, 2.0, 2 * near.T_SCALE)), 0.68 * 2)

    def test_follow_adds_the_share_of_the_true_gap_to_the_future_only(self):
        y = np.array([1.0, 2.0])
        x = np.array([3.0, 5.0])
        o = np.array([1.0, 1.0])
        out = near.follow(y, x, o, 0.2)
        self.assertTrue(np.allclose(out, [1.4, 2.8]))
        self.assertTrue(np.allclose(y, [1.0, 2.0]))
        self.assertTrue(np.allclose(x, [3.0, 5.0]))
        self.assertTrue(np.allclose(o, [1.0, 1.0]))
        self.assertTrue(np.allclose(near.follow(y, x, o, 0.0), y))

    def test_weighted_products_use_the_weights(self):
        got = near.parts_of([1.0, 1.0], [1.0, 1.0], [1.0, 1.0], [1.0, 3.0])
        self.assertTrue(np.allclose(got, [4.0, 4.0, 4.0, 4.0, 4.0, 4.0]))

    def test_product_adjustment(self):
        parts = np.array([10.0, 3.0, 4.0, 5.0, 6.0, 1.0])
        got = near.adjust(parts, 0.2, 0.5, 0.25)
        yx = 4.0 + 0.2 * (6.0 - 0.5 - 1.0)
        yo = 3.0 + 0.2 * (1.0 - 5.0 + 0.25)
        yy = 10.0 + 0.04 * (6.0 - 0.5 + 5.0 - 0.25 - 2.0) + 0.4 * (4.0 - 3.0)
        self.assertTrue(np.allclose(got, [yy, yo, yx, 5.0, 6.0, 1.0]))

    def test_fixed_coefficient_skill_on_a_toy(self):
        self.assertAlmostEqual(float(near.skills_of([1.0, 0.0, 0.0, 0.0, 0.0, 0.0])), 0.0)
        yy, yo, yx, oo, xx, xo = 8.0, 2.0, 1.0, 3.0, 4.0, 0.5
        own = yy - 2 * near.OWN * yo + near.OWN ** 2 * oo
        both = (
            yy - 2 * near.BOTH_OWN * yo - 2 * near.BOTH_OTHER * yx
            + near.BOTH_OWN ** 2 * oo + near.BOTH_OTHER ** 2 * xx
            + 2 * near.BOTH_OWN * near.BOTH_OTHER * xo
        )
        self.assertAlmostEqual(float(near.skills_of([yy, yo, yx, oo, xx, xo])), 100.0 * (own - both) / yy)

    def test_verdict_boundaries(self):
        self.assertEqual(near.verdict(4.0, 5.0, 3.0), "STILL EXCLUDED")
        self.assertEqual(near.verdict(2.0, 1.0, 3.0), "COULD HAVE HIDDEN")
        self.assertEqual(near.verdict(5.0, 4.0, 4.5), "CANNOT TELL")
        self.assertEqual(near.verdict(3.0, 3.0, 3.0), "COULD HAVE HIDDEN")
        self.assertEqual(near.verdict(np.nan, 1.0, 1.0), "CANNOT TELL")
        self.assertEqual(near.verdict(1.0, np.inf, 1.0), "CANNOT TELL")

    def test_gate(self):
        self.assertTrue(near.gate_passes(320, 40))
        self.assertTrue(near.gate_passes(400, 0))
        self.assertFalse(near.gate_passes(319, 40))
        self.assertFalse(near.gate_passes(320, 41))
        self.assertTrue(near.gate_is_open("noise\nGATE open yes\n"))
        self.assertFalse(near.gate_is_open("GATE open no\n"))
        self.assertFalse(near.gate_is_open("GATE open yes please\n"))
        self.assertFalse(near.gate_is_open("GATE open yesterday\n"))
        self.assertFalse(near.gate_is_open(""))
        self.assertFalse(near.gate_is_open("GATE open yes\nGATE open no\n"))
        self.assertFalse(near.gate_is_open("GATE open no\nGATE open yes\n"))

    def test_the_made_up_follower_closes_the_true_gap_not_the_measured_one(self):
        # two whales, one forecast: the target is whale 0, the companion whale 1
        layout = {
            "ti": np.array([0]), "ci": np.array([1]), "cos": np.array([0.5]),
            "own_m": np.array([[3, 4]]), "comp_m": np.array([[3, -1]]), "fut_m": np.array([[6, 7]]),
        }
        speed = np.zeros((1, 2, 30))
        speed[0, 0, [3, 4, 6, 7]] = [1.0, 3.0, 5.0, 7.0]
        speed[0, 1, 3] = 10.0
        err = np.zeros((1, 2, 30))
        err[0, 0, [3, 4, 6, 7]] = [0.5, 0.5, -1.0, -1.0]
        err[0, 1, 3] = 4.0
        y, o, x, y0 = near._measured(layout, speed, err, 0.2)
        self.assertAlmostEqual(float(o[0, 0]), 2.5)           # measured own past: (1.5 + 3.5) / 2
        self.assertAlmostEqual(float(x[0, 0]), 7.0)           # measured companion, turned: 14 * 0.5
        self.assertAlmostEqual(float(y0[0, 0]), 5.0)          # measured future with nobody following
        self.assertAlmostEqual(float(y[0, 0]), 5.0 + 0.2 * (10.0 * 0.5 - 2.0))   # the true gap is 5 - 2
        self.assertNotAlmostEqual(float(y[0, 0]), 5.0 + 0.2 * (7.0 - 2.5))       # and not the measured one

    def test_expected_gain_can_subtract_another_error_than_the_one_drawn(self):
        layout = {
            "w": np.array([1.0]), "cos": np.array([0.5]),
            "r2_own": np.array([2.0]), "r2_comp": np.array([1.5]), "r2_fut": np.array([2.0]),
            "n_own": np.array([2.0]), "n_comp": np.array([1.0]), "n_fut": np.array([2.0]),
        }
        same = near.expected_parts(layout, 0.68, 0.2)
        self.assertEqual(same, near.expected_parts(layout, 0.68, 0.2, nominal=0.68))
        self.assertNotEqual(same, near.expected_parts(layout, 0.68, 0.2, nominal=0.81))

    def test_score_refuses_unless_the_gate_line_is_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = near.HERE
            near.HERE = Path(tmp)
            try:
                buf = io.StringIO()
                with redirect_stdout(buf):
                    code = near.cmd_score()
                self.assertEqual(code, 2)
                self.assertEqual(buf.getvalue(), "score refused: the gate is shut\n")
                self.assertFalse((Path(tmp) / "score.txt").exists())
                (Path(tmp) / "trial.txt").write_text("GATE open no\nGATE open yes please\n")
                buf = io.StringIO()
                with redirect_stdout(buf):
                    code = near.cmd_score()
                self.assertEqual(code, 2)
                self.assertFalse((Path(tmp) / "score.txt").exists())
            finally:
                near.HERE = old

    def test_course_draw_uses_the_plan_scales_and_metres(self):
        block = dict(
            days=["d"],
            whales=[("rec", 1)],
            recs=["rec"],
            minutes=[("rec", 1, 5, 2000.0)],
            windex={("rec", 1): 0},
            rindex={"rec": 0},
            dindex={"d": 0},
            offset=0,
            rows=[dict(orig_rec="rec", whale=1, comp=1, day="d")],
        )
        layout = dict(blocks=[block], n_whales=1)
        speed, err = near._fill_course(layout, 0.68, np.random.default_rng(7), 1)
        rng = np.random.default_rng(7)
        z_day = rng.normal(scale=0.25, size=1)
        z_track = rng.normal(scale=0.35, size=1)
        course = rng.normal(scale=np.sqrt(near.WHALE), size=1)
        shared = rng.normal(scale=np.sqrt(near.SHARED), size=1)
        eps = rng.normal(scale=np.sqrt(near.MINUTE), size=1)
        raw_t = rng.standard_t(5, size=1)
        size = np.exp(z_day + z_track - near.SIZE_SHIFT)
        expect = near.minute_error(0.68, 2000.0, size, raw_t)
        self.assertAlmostEqual(float(speed[0, 0, 5]), float(course[0] + shared[0] + eps[0]))
        self.assertAlmostEqual(float(err[0, 0, 5]), float(np.asarray(expect).reshape(-1)[0]))
        self.assertLess(abs(float(err[0, 0, 5])), 50.0)


if __name__ == "__main__":
    unittest.main()
