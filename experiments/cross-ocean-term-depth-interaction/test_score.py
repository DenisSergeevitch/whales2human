#!/usr/bin/env python3
"""Synthetic unit tests for cross-ocean-term-depth-interaction/score.py."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402


class TestDepthInteraction(unittest.TestCase):
    def _synth_recs(self, beta_term550: float, beta_inter: float, seed: int) -> list[dict]:
        rng = np.random.default_rng(seed)
        recs = []
        for g in range(12):
            cl = f"W{g:02d}"
            fe = float(rng.normal(4.0, 0.2))
            for d in range(3):
                did = f"{cl}_d{d}"
                for _ in range(15):
                    dep = float(rng.uniform(250.0, 950.0))
                    dc = dep / 1000.0 - 0.55
                    lr = float(rng.uniform(0.2, 2.0))
                    lp = float(rng.uniform(0.5, 2.5))
                    lt = float(rng.uniform(0.1, 2.2))
                    mr = float(rng.uniform(3.2, 4.2))
                    xr = float(rng.uniform(3.6, 4.5))
                    y = fe + beta_term550 * lt + beta_inter * lt * dc - 0.5 * dc + 0.1 * lp
                    recs.append({
                        "cluster": cl, "day": cl, "dive_id": did,
                        "depth_m": dep, "depth_c": dc, "term_x_dc": lt * dc,
                        "log1p_ramp": lr, "log1p_plat": lp, "log1p_term": lt,
                        "log_mrate": mr, "log_xrate": xr,
                        "log_search": y, "log_pause": 1.0,
                    })
        return recs

    def test_centering_and_interaction_recovery(self) -> None:
        recs = self._synth_recs(beta_term550=-0.45, beta_inter=+1.20, seed=11)
        res = score.fit_fe_ols(recs, score.H_COLS, "log_search", "dive_id", "cluster_eq")
        self.assertAlmostEqual(res["beta"]["log1p_term"], -0.45, places=6)
        self.assertAlmostEqual(res["beta"]["term_x_dc"], +1.20, places=6)

    def test_d3_cross_ocean_depth_law_verdict(self) -> None:
        pos = {"ci95": {"term_x_dc": [0.4, 1.8]}, "loio_min": {"term_x_dc": 0.6}, "loio_max": {"term_x_dc": 1.5}}
        nul = {"ci95": {"term_x_dc": [-0.3, 0.3]}, "loio_min": {"term_x_dc": -0.1}, "loio_max": {"term_x_dc": 0.1}}
        v = score.compute_verdicts(pos, pos, nul, nul)
        self.assertEqual(v["D1"], "S590Z_DEPTH_INTERACTION_POS")
        self.assertEqual(v["D2"], "NORWAY_DEPTH_INTERACTION_POS")
        self.assertEqual(v["D3"], "CROSS_OCEAN_DEPTH_LAW")
        self.assertEqual(v["D4"], "PAUSE_DEPTH_INVARIANT")

    def test_d3_norway_only_verdict(self) -> None:
        pos = {"ci95": {"term_x_dc": [0.3, 1.2]}, "loio_min": {"term_x_dc": 0.4}, "loio_max": {"term_x_dc": 1.1}}
        nul = {"ci95": {"term_x_dc": [-0.4, 0.2]}, "loio_min": {"term_x_dc": -0.2}, "loio_max": {"term_x_dc": 0.1}}
        v = score.compute_verdicts(nul, pos, nul, pos)
        self.assertEqual(v["D1"], "S590Z_DEPTH_INTERACTION_NULL")
        self.assertEqual(v["D3"], "NORWAY_ONLY_DEPTH_LAW")
        self.assertEqual(v["D4"], "SINGLE_OCEAN_PAUSE_MOD")

    def test_depth_centering_value(self) -> None:
        # At exactly 550 m, depth_c == 0 and term_x_dc == 0
        dep = 550.0
        dc = dep / 1000.0 - 0.55
        self.assertAlmostEqual(dc, 0.0, places=15)
        self.assertAlmostEqual(math.log1p(2.0) * dc, 0.0, places=15)


if __name__ == "__main__":
    unittest.main()
