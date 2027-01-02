"""Small artificial examples for the confidence comparison."""
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.signal import sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repeat
import score


def reading(value, conf="low", snr=15):
    return dict(ipi=value, conf=conf, n_clipped=0, snr_db=snr)


class TestRepeat(unittest.TestCase):
    def setUp(self):
        self.high = reading(3., "confident")
        self.low = reading(4., snr=16)
        self.none = reading(None, "abstain")

    def test_noise_gain_in_time_domain(self):
        impulse = np.zeros(2048)
        impulse[0] = 1
        h = sosfilt(repeat.ipi.bandpass(repeat.FS), impulse)
        gain = np.linalg.norm(np.correlate(h, h, "full"))
        self.assertAlmostEqual(repeat.calibration(), 10**.75 * np.sqrt(2*np.log(2)) * gain, places=12)

    def test_threshold_and_abstentions(self):
        self.assertFalse(score.matches(reading(0.), reading(.08)))
        self.assertTrue(score.matches(reading(0.), reading(.07999)))
        result = score.coverage([([self.none, self.high], [self.none, self.low, self.high])])
        self.assertEqual(result, dict(attempts=6, no_initial=3, no_repeat=1, within=1,
                                      discrepant=1, measured=2, success=1/6))

    def test_common_reference_and_equal_budget(self):
        a = [self.high, self.none, self.low]
        self.assertEqual(score.rates(a, [self.high, self.none]),
                         dict(high=.5, low=0., snr=0., uniform=.25))
        self.assertEqual(score.rates(a, [self.low])["snr"], 1.)
        self.assertEqual(score.rates(a, [self.low, self.high])["high"], .5)
        self.assertEqual(score.groups([self.high, reading(4.)])["snr"], [self.high])

    def test_no_pseudoreplication(self):
        row = dict(rec="a", original=self.high, copies=[self.high, self.low]*12)
        self.assertEqual(score.summarize([row]*50)["verdict"], "insufficient coverage")

    def test_equal_coda_weight_and_reversals(self):
        rows = [dict(rec=i%4, original=self.low,
                     copies=[self.high]*n + [self.low]*(16-n) + [ref]*8)
                for i in range(20) for n, ref in [(1, self.high), (15, self.low)]]
        result = score.summarize(rows)
        self.assertEqual(result["primary"]["high_minus_low"], 0.)
        self.assertEqual(result["primary"]["versus_low"], {"win": 20, "loss": 20})
        self.assertEqual(result["verdict"], "failed")
        for r in rows:
            r["copies"][-8:] = [self.high]*8
        self.assertEqual(score.summarize(rows)["verdict"], "descriptive support")


if __name__ == "__main__":
    unittest.main()
