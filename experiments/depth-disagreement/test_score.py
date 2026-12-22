"""Small synthetic checks, no downloads or whale data."""
import runpy
import unittest
from pathlib import Path

S = runpy.run_path(str(Path(__file__).with_name("score.py")))
EXAMPLE = dict(last_rate="0", rate_before="0", depth_m="500", neighbours_depth_m="600",
               old="450", next_rate="1", recording="test", station_day="abc20000101")


class Contrast(unittest.TestCase):
    def test_outcome_does_not_set_forecast(self):
        f = S["forecasts"](EXAMPLE, "old")
        self.assertEqual(f, S["forecasts"](dict(EXAMPLE, next_rate="-1"), "old"))
        self.assertAlmostEqual(f[0], .012)
        self.assertAlmostEqual(f[4], .0128)
        self.assertEqual(f[3], 1)

    def test_opposition_and_missingness(self):
        rows = [EXAMPLE, dict(EXAMPLE, next_rate="-1"), dict(EXAMPLE, old=""),
                dict(EXAMPLE, old="500"), dict(EXAMPLE, old="580"),
                dict(EXAMPLE, next_rate=""), dict(EXAMPLE, neighbours_depth_m="500")]
        chosen, full = S["cases"](rows, "old")
        self.assertEqual((len(chosen), len(full), S["wins"](chosen)), (2, 5, 1))
        self.assertLess(chosen[0]["current"], chosen[0]["own"])
        self.assertGreater(chosen[1]["current"], chosen[1]["own"])

    def test_recording_weight(self):
        r = dict(own=1, current=2, older=4, rec="a")
        rows = [r, r, dict(r, current=8, rec="b")]
        self.assertEqual(S["losses"](rows), [1, 4, 4])
        self.assertEqual(S["losses"](rows, "rec"), [1, 5, 4])


if __name__ == "__main__":
    unittest.main()
