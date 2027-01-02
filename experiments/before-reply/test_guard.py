"""Small regression suite. No private inputs, third-party packages or network."""

from pathlib import Path
import sys
import unittest
import json
from fractions import Fraction as Q

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from arrival import evaluate_case, unique
from bounds import bound, cosine, sqrt_low, sqrt_high
from check import exhaustive


class Check(unittest.TestCase):
    def setUp(self):
        self.old = json.loads((ROOT / "example.txt").read_text())
        self.same = json.loads((ROOT / "direct-example.txt").read_text())

    def test_two_paths(self):
        a = evaluate_case(self.same)
        b = evaluate_case(self.old)
        self.assertEqual((a["maximum_observed_ms"], a["conditional_minimum_ms"]), (273, 1642))
        self.assertEqual((b["margin_ms"], b["individual_exclusions"]), (758, 8))
        self.assertEqual(evaluate_case(self.old, late=True)["margin_ms"], 747)
        self.assertEqual(b["verdict"], "excluded_under_assumptions")

    def test_an_anchor_cannot_follow_the_cue(self):
        obs = dict(self.old["anchors"][0], gap_ms=1100)
        with self.assertRaises(ValueError):
            evaluate_case(dict(self.old, anchors=[obs], delay_ceiling_ms=1150), late=True)

    def test_threshold_is_strict(self):
        a = evaluate_case(dict(self.same, delay_ceiling_ms=1590))
        self.assertEqual(a["margin_ms"], 0)
        self.assertEqual(a["verdict"], "undetermined")
        b = evaluate_case(dict(self.same, delay_ceiling_ms=1589))
        self.assertEqual(b["margin_ms"], 1)
        self.assertEqual(b["verdict"], "excluded_under_assumptions")

    def test_unsupported_azimuth_and_cone(self):
        for case in (
            dict(self.same, Z100=2000),
            dict(self.old, Z100=1000),
            dict(self.same, A100=8500),
            dict(self.old, B100=9000),
        ):
            self.assertEqual(evaluate_case(case)["verdict"], "undetermined")

    def test_outlier_and_error_count(self):
        x = dict(self.old, min_valid=0)
        self.assertEqual(evaluate_case(x)["verdict"], "undetermined")
        p = self.old["anchors"]
        unreliable = dict(p[0], direct100=8600)
        mixed = dict(self.old, anchors=p + [unreliable])
        self.assertEqual(evaluate_case(mixed)["conditional_minimum_ms"], 0)
        mixed["min_valid"] = 2
        self.assertEqual(evaluate_case(mixed)["conditional_minimum_ms"], 1031)
        self.assertEqual(exhaustive(), 21324)

    def test_bad_values(self):
        for name, wrong in [
            ("Z100", -1),
            ("A100", 1.5),
            ("depth_min_m", False),
            ("delay_ceiling_ms", float("nan")),
            ("speed_m_s", 1450),
            ("min_valid", 9),
            ("anchors", []),
            ("B100", 9300),
        ]:
            with self.assertRaises(ValueError):
                evaluate_case(dict(self.old, **{name: wrong}))
        with self.assertRaises(ValueError):
            evaluate_case(dict(self.old, E100=2050))
        with self.assertRaises(ValueError):
            evaluate_case(self.same, late=True)
        with self.assertRaises(ValueError):
            unique([("A100", 2), ("A100", 5)])
        with self.assertRaises(ValueError):
            evaluate_case(dict(self.old, anchors=[dict(self.old["anchors"][0], gap_ms=800)]))

    def test_integer_rounding(self):
        for v in (0, 1, Q(1, 3), Q(3, 8), Q(5, 7), 16):
            self.assertTrue(sqrt_low(Q(v)) ** 2 <= v <= sqrt_high(Q(v)) ** 2)
        self.assertTrue(cosine(6000)[0] <= Q(1, 2) <= cosine(6000)[1])
        self.assertTrue(cosine(12000)[0] <= Q(-1, 2) <= cosine(12000)[1])
        self.assertEqual([cosine(k)[0] for k in [0, 9000, 18000]], [1, 0, -1])

    def test_faster_motion_can_remove_an_exclusion(self):
        t = (975, 1288, 16980, 1503, 2013, 22541, 850)
        self.assertGreater(bound(*t, V=20)[0], 273)
        self.assertEqual(bound(*t, V=100)[0], 0)
        self.assertEqual(
            evaluate_case(dict(self.old, speed_m_s=100))["verdict"], "undetermined"
        )

    def test_stress_uses_its_own_allowance(self):
        relaxed = evaluate_case(
            dict(self.old, depth_min_m=818, speed_m_s=40), stress=True, late=True
        )
        self.assertEqual(relaxed["maximum_observed_ms"], 321)
        self.assertEqual(relaxed["margin_ms"], -88)
        self.assertEqual(relaxed["verdict"], "undetermined")


if __name__ == "__main__":
    unittest.main()
