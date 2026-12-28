#!/usr/bin/env python3
"""Synthetic unit tests for DSWP 2014-18 3-D path decomposition scorer."""

from __future__ import annotations

import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score  # noqa: E402


class TestS590ZPath(unittest.TestCase):
    def test_segment_metrics_exact_geometry(self) -> None:
        # L-shaped 3-D path: (0,0,0) -> (3,0,0) -> (3,4,0) over dt = 2.0 s
        xyz = np.array([[0.0, 0.0, 0.0], [3.0, 0.0, 0.0], [3.0, 4.0, 0.0]], dtype=np.float64)
        sm = score.segment_metrics(xyz, 0, 2, 2.0)
        self.assertIsNotNone(sm)
        assert sm is not None
        self.assertAlmostEqual(sm["path_m"], 7.0, places=12)
        self.assertAlmostEqual(sm["chord_m"], 5.0, places=12)
        self.assertAlmostEqual(sm["tortuosity"], 1.4, places=12)
        self.assertAlmostEqual(sm["speed_mps"], 3.5, places=12)
        self.assertAlmostEqual(sm["log_path"] - sm["log_speed"], math.log(2.0), places=12)
        self.assertAlmostEqual(sm["log_chord"] + sm["log_tort"], sm["log_path"], places=12)

    def test_fast_xtx_matches_direct_wls(self) -> None:
        rng = np.random.default_rng(42)
        rows = []
        for ui in range(5):
            for di in range(3):
                for _ in range(10):
                    x1, x2 = float(rng.normal()), float(rng.normal(700.0, 50.0))
                    y = 0.5 * ui - 0.3 * di + 1.2 * x1 - 0.002 * x2 + float(rng.normal(0, 0.1))
                    rows.append({"individual_id": f"W{ui}", "dive_id": f"D{ui}_{di}", "x1": x1, "x2": x2, "y": y})
        res = score.summarize_model(rows, ["x1", "x2"], "y", fe_mode="dive", weight_mode="ind_eq", boot_draws=0)
        X = np.array([[r["x1"], r["x2"]] for r in rows])
        y = np.array([r["y"] for r in rows])
        g = np.array([int(r["dive_id"][1]) * 3 + int(r["dive_id"][3]) for r in rows])
        w = np.ones(len(rows)) / 30.0
        bd = score.fit_wls_direct(X, y, w, g)
        assert bd is not None
        self.assertAlmostEqual(res["coefs"]["x1"]["beta"], float(bd[0]), places=12)
        self.assertAlmostEqual(res["coefs"]["x2"]["beta"], float(bd[1]), places=12)

    def test_verdicts_p1_p2_p3(self) -> None:
        primary = {
            "log_next_search": {"coefs": {
                "depth_m": {"beta": -0.0020, "ci_lo": -0.0030, "ci_hi": -0.0010},
                "log1p_plat": {"beta": 0.50, "ci_lo": 0.30, "ci_hi": 0.70},
            }},
            "log_path": {"coefs": {
                "depth_m": {"beta": -0.0018, "ci_lo": -0.0026, "ci_hi": -0.0010},
                "log1p_plat": {"beta": 0.40, "ci_lo": 0.20, "ci_hi": 0.60},
            }},
            "log_chord": {"coefs": {"depth_m": {"beta": -0.0015, "ci_lo": -0.0022, "ci_hi": -0.0008}}},
            "log_tort": {"coefs": {"depth_m": {"beta": -0.0003, "ci_lo": -0.0006, "ci_hi": 0.0000}}},
            "log_speed": {"coefs": {
                "depth_m": {"beta": 0.0002, "ci_lo": -0.0001, "ci_hi": 0.0005},
                "log1p_plat": {"beta": -0.10, "ci_lo": -0.20, "ci_hi": 0.00},
            }},
        }
        v = score.compute_verdicts(primary)
        self.assertEqual(v["P1_depth_mechanism"], "DISTANCE_DOMINATES_REPLICATED")
        self.assertEqual(v["P2_spacing_vs_straightness"], "CLOSER_SPACING")
        self.assertEqual(v["P3_plat_mechanism"], "PLAT_LONGER_DISTANCE")
        self.assertAlmostEqual(v["shares"]["depth_distance_share"], 0.90, places=9)

    def test_full_vs_search_window_bounds(self) -> None:
        xyz = np.column_stack([np.arange(10, dtype=np.float64), np.zeros(10), np.zeros(10)])
        s_search = score.segment_metrics(xyz, 4, 8, 4.0)
        s_full = score.segment_metrics(xyz, 1, 8, 7.0)
        assert s_search is not None and s_full is not None
        self.assertAlmostEqual(s_search["path_m"], 4.0, places=12)
        self.assertAlmostEqual(s_full["path_m"], 7.0, places=12)
        self.assertIsNone(score.segment_metrics(xyz, 8, 10, 2.0))


if __name__ == "__main__":
    unittest.main()
