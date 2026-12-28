#!/usr/bin/env python3
"""Post-review exploratory check for T-2995 (#2995).

Addresses @DenisSergeevitch's Review #1 (2026-12-25T16:34:48Z):
  (a) Fixed-clock null check of frozen P2: substitute each site's (and pooled)
      year-round average 24-hour TST profile into every day and recompute P2,
      confirming that a year-round midnight trough yields positive P2 bias.
  (b) Exploratory same-clock-hour (site, tst_hour) sunlit-vs-dark comparison:
      restrict to (site, tst_hour) cells with >= 20 sunlit AND >= 20 dark hours,
      reporting BOTH:
        - Raw same-clock-hour contrast (y | alpha > 0 vs y | alpha <= 0), and
        - Within-day centered contrast (y_c = y - day_mean_y), which removes
          both the fixed 24-hour clock curve AND summer-vs-winter whale abundance.

Does NOT modify any frozen file (plan.md, score.py, check.py, summary.json).
"""
from __future__ import annotations

import json
import math
import pathlib
from collections import defaultdict
from typing import Dict, List, Tuple

import numpy as np

import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score as sc  # read-only reuse of loader & solar geometry

SEED_EXP = 20261228
N_BOOT = 10000
MIN_CELL_EACH = 20


def run_fixed_clock_p2(rows: List[dict], pooled: bool = False) -> dict:
    """Substitute year-round mean y at each TST hour into every row, then run frozen P2."""
    filt = [r for r in rows if (not r["is_dup"]) and r["effort_bin"] > 0 and r["effort_sec"] >= 1800]
    if pooled:
        bins: Dict[int, List[float]] = defaultdict(list)
        for r in filt:
            hr = int(math.floor(r["tst_hr"])) % 24
            bins[hr].append(r["y"])
        prof = {hr: float(np.mean(v)) for hr, v in bins.items()}
        syn = [{**r, "y": prof[int(math.floor(r["tst_hr"])) % 24]} for r in filt]
    else:
        bins_s: Dict[Tuple[str, int], List[float]] = defaultdict(list)
        for r in filt:
            hr = int(math.floor(r["tst_hr"])) % 24
            bins_s[(r["site"], hr)].append(r["y"])
        prof_s = {k: float(np.mean(v)) for k, v in bins_s.items()}
        syn = [{**r, "y": prof_s[(r["site"], int(math.floor(r["tst_hr"])) % 24)]} for r in filt]

    sm, wn = sc.build_discordant_records(syn, alt_thresh=0.0)
    return {
        "summer_midnight_half": sc.block_contrast_stats(sm, seed=SEED_EXP),
        "winter_noon_half": sc.block_contrast_stats(wn, seed=SEED_EXP + 1),
        "combined_discordant": sc.block_contrast_stats(sm + wn, seed=SEED_EXP + 2),
    }


def same_clock_hour_contrast(rows: List[dict], centered: bool) -> dict:
    """Compare alpha > 0 vs alpha <= 0 strictly within the same (site, tst_hour)."""
    filt = [r for r in rows if (not r["is_dup"]) and r["effort_bin"] > 0 and r["effort_sec"] >= 1800]

    # Compute day mean y for within-day centering
    day_vals: Dict[Tuple[str, int], List[float]] = defaultdict(list)
    for r in filt:
        day_vals[(r["site"], r["day_int"])].append(r["y"])
    day_mean = {k: sum(v) / len(v) for k, v in day_vals.items()}
    grand_mean = sum(r["y"] for r in filt) / len(filt)

    # Identify qualifying (site, tst_hour) cells (>= MIN_CELL_EACH sunlit & dark)
    cell_sun_n: Dict[Tuple[str, int], int] = defaultdict(int)
    cell_dark_n: Dict[Tuple[str, int], int] = defaultdict(int)
    for r in filt:
        k = (r["site"], int(math.floor(r["tst_hr"])) % 24)
        if r["alt_deg"] > 0.0:
            cell_sun_n[k] += 1
        else:
            cell_dark_n[k] += 1

    qual_cells = sorted(
        k for k in set(cell_sun_n) | set(cell_dark_n)
        if cell_sun_n[k] >= MIN_CELL_EACH and cell_dark_n[k] >= MIN_CELL_EACH
    )
    qual_set = set(qual_cells)
    cell_idx = {k: i for i, k in enumerate(qual_cells)}
    n_cells = len(qual_cells)

    # Aggregate into 7-day blocks (site, day_int // 7) for fast vectorized block bootstrap
    block_keys = sorted({(r["site"], r["day_int"] // 7) for r in filt if (r["site"], int(math.floor(r["tst_hr"])) % 24) in qual_set})
    b_idx = {k: i for i, k in enumerate(block_keys)}
    n_blocks = len(block_keys)

    sun_sum = np.zeros((n_blocks, n_cells), dtype=np.float64)
    sun_cnt = np.zeros((n_blocks, n_cells), dtype=np.float64)
    drk_sum = np.zeros((n_blocks, n_cells), dtype=np.float64)
    drk_cnt = np.zeros((n_blocks, n_cells), dtype=np.float64)
    raw_sun_sum = np.zeros((n_blocks, n_cells), dtype=np.float64)
    raw_drk_sum = np.zeros((n_blocks, n_cells), dtype=np.float64)

    for r in filt:
        ck = (r["site"], int(math.floor(r["tst_hr"])) % 24)
        if ck not in qual_set:
            continue
        ci = cell_idx[ck]
        bi = b_idx[(r["site"], r["day_int"] // 7)]
        val = (r["y"] - day_mean[(r["site"], r["day_int"])]) if centered else r["y"]
        if r["alt_deg"] > 0.0:
            sun_sum[bi, ci] += val
            raw_sun_sum[bi, ci] += r["y"]
            sun_cnt[bi, ci] += 1.0
        else:
            drk_sum[bi, ci] += val
            raw_drk_sum[bi, ci] += r["y"]
            drk_cnt[bi, ci] += 1.0

    def combine(ss, sc_, ds, dc, rs, rd):
        tot_sc = ss.sum(axis=0) if ss.ndim == 2 else ss
        tot_cnt_s = sc_.sum(axis=0) if sc_.ndim == 2 else sc_
        tot_dc = ds.sum(axis=0) if ds.ndim == 2 else ds
        tot_cnt_d = dc.sum(axis=0) if dc.ndim == 2 else dc
        tot_rs = rs.sum(axis=0) if rs.ndim == 2 else rs
        tot_rd = rd.sum(axis=0) if rd.ndim == 2 else rd

        ms = tot_sc / tot_cnt_s
        md = tot_dc / tot_cnt_d
        diff = ms - md
        w = (tot_cnt_s * tot_cnt_d) / (tot_cnt_s + tot_cnt_d)
        w_diff = float(np.sum(w * diff) / np.sum(w))
        eq_diff = float(np.mean(diff))
        if centered:
            w_rel = 100.0 * w_diff / grand_mean
            eq_rel = 100.0 * eq_diff / grand_mean
        else:
            mid = 0.5 * ((tot_rs / tot_cnt_s) + (tot_rd / tot_cnt_d))
            w_mid = float(np.sum(w * mid) / np.sum(w))
            w_rel = 100.0 * w_diff / w_mid
            eq_rel = 100.0 * eq_diff / float(np.mean(mid))
        return w_diff, eq_diff, w_rel, eq_rel, diff, w

    obs_w_diff, obs_eq_diff, obs_w_rel, obs_eq_rel, obs_cell_diff, obs_w = combine(
        sun_sum, sun_cnt, drk_sum, drk_cnt, raw_sun_sum, raw_drk_sum
    )

    # Also build per-hour breakdown across TST hours (pooling sites with harmonic weights)
    by_hr: Dict[int, List[Tuple[float, float]]] = defaultdict(list)
    for ci, (site, hr) in enumerate(qual_cells):
        by_hr[hr].append((float(obs_cell_diff[ci]), float(obs_w[ci])))
    per_hour = []
    for hr in sorted(by_hr):
        ws = sum(x[1] for x in by_hr[hr])
        hd = sum(x[0] * x[1] for x in by_hr[hr]) / ws
        denom = grand_mean if centered else float(
            np.sum(
                [obs_w[ci] * 0.5 * (
                    raw_sun_sum[:, ci].sum() / sun_cnt[:, ci].sum() +
                    raw_drk_sum[:, ci].sum() / drk_cnt[:, ci].sum()
                ) for ci, (_, h_) in enumerate(qual_cells) if h_ == hr]
            ) / ws
        )
        per_hour.append({
            "tst_hour": hr,
            "n_sites": len(by_hr[hr]),
            "harmonic_weight": ws,
            "abs_diff": hd,
            "rel_pct": (100.0 * hd / denom) if denom > 0 else None,
        })

    # 7-day block bootstrap (10,000 draws)
    rng = np.random.default_rng(SEED_EXP + (20 if centered else 10))
    boot_w_rel = np.empty(N_BOOT, dtype=np.float64)
    boot_w_abs = np.empty(N_BOOT, dtype=np.float64)
    boot_eq_rel = np.empty(N_BOOT, dtype=np.float64)
    valid = 0
    for b in range(N_BOOT):
        idx = rng.integers(0, n_blocks, size=n_blocks)
        sc_b = sun_cnt[idx].sum(axis=0)
        dc_b = drk_cnt[idx].sum(axis=0)
        mask = (sc_b > 0) & (dc_b > 0)
        if not np.any(mask):
            continue
        ss_b = sun_sum[idx].sum(axis=0)[mask]
        ds_b = drk_sum[idx].sum(axis=0)[mask]
        rs_b = raw_sun_sum[idx].sum(axis=0)[mask]
        rd_b = raw_drk_sum[idx].sum(axis=0)[mask]
        sc_m = sc_b[mask]
        dc_m = dc_b[mask]
        ms_b = ss_b / sc_m
        md_b = ds_b / dc_m
        df_b = ms_b - md_b
        w_b = (sc_m * dc_m) / (sc_m + dc_m)
        wa = float(np.sum(w_b * df_b) / np.sum(w_b))
        ea = float(np.mean(df_b))
        if centered:
            wr = 100.0 * wa / grand_mean
            er = 100.0 * ea / grand_mean
        else:
            mid_b = 0.5 * ((rs_b / sc_m) + (rd_b / dc_m))
            wr = 100.0 * wa / float(np.sum(w_b * mid_b) / np.sum(w_b))
            er = 100.0 * ea / float(np.mean(mid_b))
        boot_w_abs[valid] = wa
        boot_w_rel[valid] = wr
        boot_eq_rel[valid] = er
        valid += 1

    boot_w_abs = boot_w_abs[:valid]
    boot_w_rel = boot_w_rel[:valid]
    boot_eq_rel = boot_eq_rel[:valid]

    # Two-sided bootstrap p-value (centered)
    z_stat = abs(obs_w_rel) / float(np.std(boot_w_rel, ddof=1)) if np.std(boot_w_rel, ddof=1) > 0 else float("inf")
    from scipy import stats
    p_wald = float(2.0 * stats.norm.sf(z_stat))
    p_boot_two = float(2.0 * min(np.mean(boot_w_rel <= 0.0), np.mean(boot_w_rel >= 0.0)))

    return {
        "centered": centered,
        "min_cell_each": MIN_CELL_EACH,
        "n_cells": n_cells,
        "n_blocks_7d": n_blocks,
        "n_hours_used": int(sun_cnt.sum() + drk_cnt.sum()),
        "n_sun_hours": int(sun_cnt.sum()),
        "n_dark_hours": int(drk_cnt.sum()),
        "grand_mean_y": grand_mean,
        "weighted_abs_diff": obs_w_diff,
        "weighted_abs_se": float(np.std(boot_w_abs, ddof=1)),
        "weighted_abs_ci95": [float(x) for x in np.percentile(boot_w_abs, [2.5, 97.5])],
        "weighted_rel_pct": obs_w_rel,
        "weighted_rel_se": float(np.std(boot_w_rel, ddof=1)),
        "weighted_rel_ci95": [float(x) for x in np.percentile(boot_w_rel, [2.5, 97.5])],
        "equal_cell_rel_pct": obs_eq_rel,
        "equal_cell_rel_ci95": [float(x) for x in np.percentile(boot_eq_rel, [2.5, 97.5])],
        "p_wald_two_sided": p_wald,
        "p_boot_two_sided": p_boot_two,
        "per_tst_hour": per_hour,
    }


def main() -> None:
    root = pathlib.Path("experiments/alaska-diel-solar")
    sc.verify_sha256(root / "inputs.sha256")
    rows, qc = sc.load_rows(pathlib.Path("experiments/killer-whale-visits/hourly"))

    out = {
        "note": "Post-review exploratory check responding to @DenisSergeevitch PR #2995 Review #1 (2026-12-25T16:34:48Z). Frozen P1/P2/summary.json unchanged.",
        "seed": SEED_EXP,
        "n_boot": N_BOOT,
        "qc_raw_rows": qc["raw_rows"],
        "fixed_clock_null_P2_site_specific": run_fixed_clock_p2(rows, pooled=False),
        "fixed_clock_null_P2_pooled": run_fixed_clock_p2(rows, pooled=True),
        "same_clock_hour_raw": same_clock_hour_contrast(rows, centered=False),
        "same_clock_hour_day_centered": same_clock_hour_contrast(rows, centered=True),
    }

    out_path = root / "exploratory_same_hour.json"
    out_path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    fc_p = out["fixed_clock_null_P2_pooled"]
    fc_s = out["fixed_clock_null_P2_site_specific"]
    raw_h = out["same_clock_hour_raw"]
    ctr_h = out["same_clock_hour_day_centered"]
    print(f"Fixed-clock null P2 (pooled prof): summer_mid={fc_p['summer_midnight_half']['rel_pct']:+.2f}%, winter_noon={fc_p['winter_noon_half']['rel_pct']:+.2f}%, combined={fc_p['combined_discordant']['rel_pct']:+.2f}%")
    print(f"Fixed-clock null P2 (per-site prof): summer_mid={fc_s['summer_midnight_half']['rel_pct']:+.2f}%, winter_noon={fc_s['winter_noon_half']['rel_pct']:+.2f}%, combined={fc_s['combined_discordant']['rel_pct']:+.2f}%")
    print(f"Same-(site,TST_hr) RAW: n_cells={raw_h['n_cells']}, n_hr={raw_h['n_hours_used']}, w_rel={raw_h['weighted_rel_pct']:+.2f}% +/- {raw_h['weighted_rel_se']:.2f}% CI={raw_h['weighted_rel_ci95']} p_wald={raw_h['p_wald_two_sided']:.4g}")
    print(f"Same-(site,TST_hr) DAY-CENTERED: n_cells={ctr_h['n_cells']}, n_hr={ctr_h['n_hours_used']}, w_rel={ctr_h['weighted_rel_pct']:+.2f}% +/- {ctr_h['weighted_rel_se']:.2f}% CI={ctr_h['weighted_rel_ci95']} p_wald={ctr_h['p_wald_two_sided']:.4g}")
    print("Per TST hour (day-centered):")
    for h in ctr_h["per_tst_hour"]:
        print(f"  TST {h['tst_hour']:02d} (sites={h['n_sites']}): {h['rel_pct']:+.2f}%")


if __name__ == "__main__":
    main()
