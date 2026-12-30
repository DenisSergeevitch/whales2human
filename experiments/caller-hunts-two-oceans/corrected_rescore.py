#!/usr/bin/env python3
"""Corrected circular-shift and HARP-coverage rescorer for T-5029.

Preserves frozen Commit 1 files (plan.md, score.py, test_known.py, manifest.csv)
and frozen Commit 2 outputs (results.csv, shift_profiles.json.gz, summary.json,
recount.txt) completely unchanged.

Fixes all three score.py:581-647 circular-shift bugs identically across Q1, eye, Q2:
  1. Freezes the EXACT subset of observed eligible (silent) calls separately in
     forward and reverse directions and shifts ONLY those eligible calls.
  2. Uses n_shifts = int(round(win_len)) (= 360 on all 360.0 s windows, fixing
     the 23 float-truncated windows including G6_187).
  3. Calls the EXACT SAME eval_call_forward() function (truncating the pre-check
     click stream strictly at cutoff = cz + 3.0 s) for shift 0 and all 359
     alternative shifts — zero future-neighbor leakage into steady flags.

Also applies HARP block-boundary coverage from harp_coverage.csv:
  - Primary Pacific analysis excludes the 12 duty-cycled hawaii_k_33 windows
    (P6_001..P6_012, 75.0 s blocks separated by 13-288 s rests; 0 sub-segments
    reach the >= 93 s continuous span required for a silent bout + post window).
  - Unexcluded Pacific (all 51 windows) and Gulf (all 181 continuous windows)
    are also reported for comparison, plus explicit reversed-direction stats.
  - Pacific eye_gate is reported as "NOT_POWERED" whenever n_silent < 10.

Default output goes to a fresh temp directory unless --out-dir is passed.
"""
import argparse
import csv
import gzip
import json
import math
import pathlib
import tempfile
from collections import defaultdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent

SILENT_PRE_S = 45.0
FORECAST_DELAY_S = 3.0
HUNT_MAX_S = 30.0
STEADY_WIN_S = 15.0
MIN_REG_IV = 6
IV_MIN_S = 0.4
IV_MAX_S = 2.0
IV_REL_TOL = 0.25
SLOW_MIN_S = 0.12
SLOW_MAX_S = 0.40
COPY_COLLAPSE_S = 0.12
BOUT_GAP_S = 60.0
ROW_COOLDOWN_S = 30.0
ROW_EX_PRE_S = 0.01
ROW_EX_POST_S = 0.12
WIN_LEN_S = 360.0

N_SHIFT_DRAWS = 9999
N_SIGN_DRAWS = 9999
N_BOOT_DRAWS = 2000


def collapse_copies(t_arr, min_gap=COPY_COLLAPSE_S):
    if len(t_arr) == 0:
        return np.zeros(0, dtype=np.float64)
    keep = [t_arr[0]]
    for x in t_arr[1:]:
        if x - keep[-1] > min_gap:
            keep.append(x)
    return np.asarray(keep, dtype=np.float64)


def exclude_row_clicks(t_clicks, rows, pre=ROW_EX_PRE_S, post=ROW_EX_POST_S):
    if len(t_clicks) == 0 or not rows:
        return t_clicks
    keep = np.ones(len(t_clicks), dtype=np.bool_)
    for ra, rz in rows:
        i0 = int(np.searchsorted(t_clicks, ra - pre, side="left"))
        i1 = int(np.searchsorted(t_clicks, rz + post, side="right"))
        if i1 > i0:
            keep[i0:i1] = False
    return t_clicks[keep]


def regular_interval_endpoints(t_clean, t_lo, t_hi):
    """Exact match to frozen score.py:370-401 (11-element rolling median)."""
    if len(t_clean) < 2:
        return np.zeros(0, dtype=np.float64), np.zeros(0, dtype=np.float64)
    lo = max(0, int(np.searchsorted(t_clean, t_lo, side="left")) - 40)
    hi = min(len(t_clean), int(np.searchsorted(t_clean, t_hi, side="right")) + 40)
    ts = collapse_copies(t_clean[lo:hi], COPY_COLLAPSE_S)
    if len(ts) < 2:
        return np.zeros(0, dtype=np.float64), np.zeros(0, dtype=np.float64)
    g = np.diff(ts)
    m = len(g)
    if m <= 11:
        meds = np.array([np.median(g[max(0, i - 5) : min(m, i + 6)]) for i in range(m)], dtype=np.float64)
    else:
        meds = np.empty(m, dtype=np.float64)
        for i in range(5):
            meds[i] = np.median(g[: i + 6])
        for i in range(m - 5, m):
            meds[i] = np.median(g[i - 5 :])
        win = np.lib.stride_tricks.sliding_window_view(g, 11)
        meds[5 : m - 5] = np.median(win, axis=1)
    mask = (meds > IV_MIN_S) & (meds < IV_MAX_S) & (np.abs(g - meds) < IV_REL_TOL * meds)
    return ts[:-1][mask], ts[1:][mask]


def steady_in_range(ra, rb, s_lo, s_hi):
    """Exact match to frozen score.py:410-420."""
    if s_hi < s_lo or len(ra) < MIN_REG_IV:
        return False, None
    s_grid = np.arange(s_lo, s_hi + 1, dtype=np.float64)
    lo = np.searchsorted(ra, s_grid, side="left")
    hi = np.searchsorted(rb, s_grid + STEADY_WIN_S, side="right")
    hits = np.flatnonzero((hi - lo) >= MIN_REG_IV)
    if len(hits) == 0:
        return False, None
    return True, int(s_grid[hits[0]])


def has_slow_click_causal(t_clean_up_to_cut, call_z, cutoff):
    i0 = int(np.searchsorted(t_clean_up_to_cut, call_z, side="left"))
    i1 = int(np.searchsorted(t_clean_up_to_cut, cutoff, side="left"))
    if i1 <= i0:
        return False
    n0 = int(np.searchsorted(t_clean_up_to_cut, call_z - SLOW_MAX_S - 1e-9, side="left"))
    local = t_clean_up_to_cut[n0:i1]
    for i in range(i0, i1):
        d = np.abs(local - t_clean_up_to_cut[i])
        if not np.any((d > SLOW_MIN_S) & (d <= SLOW_MAX_S)):
            return True
    return False


def eval_call_forward(t_clicks, all_rows, call_a, call_z, causal_rows_only=False, win_len=WIN_LEN_S):
    """Exact same detection and eligibility function used at shift 0 and shifts 1..359.

    Pre-check click stream is strictly truncated at cutoff = call_z + 3.0 s
    (zero future-neighbor leakage into steady flags across cutoff).
    """
    cutoff = call_z + FORECAST_DELAY_S
    max_s = max(0, int(round(win_len)) - int(STEADY_WIN_S))
    pre_lo = max(0, int(math.ceil(call_a - SILENT_PRE_S)))
    pre_hi = min(max_s, int(math.floor(cutoff - STEADY_WIN_S)))
    if causal_rows_only:
        rows_known = [(ra, rz) for ra, rz in all_rows if rz <= call_z and rz >= call_a - SILENT_PRE_S - 10.0]
    else:
        rows_known = [(ra, rz) for ra, rz in all_rows if rz >= call_a - SILENT_PRE_S - 10.0 and ra <= cutoff + 10.0]
    i_end = int(np.searchsorted(t_clicks, cutoff, side="left"))
    i_beg = max(0, int(np.searchsorted(t_clicks, call_a - SILENT_PRE_S - 10.0, side="left")) - 40)
    t_known = exclude_row_clicks(t_clicks[i_beg:i_end], rows_known)
    ra_pre, rb_pre = regular_interval_endpoints(t_known, pre_lo, pre_hi + STEADY_WIN_S)
    has_pre, _ = steady_in_range(ra_pre, rb_pre, pre_lo, pre_hi)
    if has_pre:
        return False, False, None
    if has_slow_click_causal(t_known, call_z, cutoff):
        return False, False, None
    out_lo = max(0, int(math.ceil(call_z + FORECAST_DELAY_S)))
    out_hi = min(max_s, int(math.floor(call_z + HUNT_MAX_S)))
    if out_hi < out_lo:
        return True, False, None
    j_beg = max(0, int(np.searchsorted(t_clicks, out_lo - 10.0, side="left")) - 40)
    j_end = min(len(t_clicks), int(np.searchsorted(t_clicks, out_hi + STEADY_WIN_S + 10.0, side="right")) + 40)
    rows_out = [(ra, rz) for ra, rz in all_rows if rz >= out_lo - 15.0 and ra <= out_hi + STEADY_WIN_S + 15.0]
    t_out = exclude_row_clicks(t_clicks[j_beg:j_end], rows_out)
    ra_out, rb_out = regular_interval_endpoints(t_out, out_lo, out_hi + STEADY_WIN_S)
    has_hit, first_s = steady_in_range(ra_out, rb_out, out_lo, out_hi)
    return True, has_hit, first_s


def rows_to_bouts(rows):
    bouts = []
    for a, z, eye in sorted(rows):
        if not bouts or a - bouts[-1][1] >= BOUT_GAP_S:
            bouts.append([a, z, bool(eye)])
        else:
            bouts[-1][1] = max(bouts[-1][1], z)
            bouts[-1][2] = bouts[-1][2] or bool(eye)
    return [(b[0], b[1], b[2]) for b in bouts]


def select_q2_forecasts(rows, reverse=False):
    if not reverse:
        ordered = sorted(rows, key=lambda r: (r[1], r[0]))
        kept = []
        last_z = None
        for a, z in ordered:
            if last_z is None or a - last_z >= ROW_COOLDOWN_S:
                kept.append((a, z))
                last_z = z
        return kept
    ordered = sorted(rows, key=lambda r: (-r[0], -r[1]))
    kept = []
    last_a = None
    for a, z in ordered:
        if last_a is None or last_a - z >= ROW_COOLDOWN_S:
            kept.append((a, z))
            last_a = a
    return kept


def shift_profile_corrected(t_clicks, all_rows, calls_to_score, causal_rows_only=False, reverse=False, win_len=WIN_LEN_S):
    """Corrected circular-shift profile:

    - Uses n_shifts = int(round(win_len)) (= 360 on 360.0 s windows).
    - Evaluates shift 0 strictly unwrapped to freeze the EXACT observed eligible
      (silent) call subset in this direction.
    - Shifts ONLY those frozen eligible calls for s in 1..n_shifts-1 using the
      EXACT SAME eval_call_forward() function (strict cutoff truncation).
    """
    n_shifts = int(round(win_len))
    if reverse:
        t_base = win_len - t_clicks[::-1]
        r_base = sorted([(win_len - rz, win_len - ra) for ra, rz in all_rows])
        c_base = [(win_len - cz, win_len - ca) for ca, cz in calls_to_score]
    else:
        t_base = t_clicks
        r_base = sorted(all_rows)
        c_base = list(calls_to_score)

    elig_calls = []
    obs_hits = 0
    for ca, cz in c_base:
        sil, hit, _ = eval_call_forward(t_base, r_base, ca, cz, causal_rows_only, win_len)
        if sil:
            elig_calls.append((ca, cz))
            obs_hits += int(hit)

    if not elig_calls:
        return 0, 0, []

    valid_hits = [obs_hits]
    ext_len = 2.0 * win_len
    t_ext = np.r_[t_base, t_base + win_len]
    rows_ext = r_base + [(ra + win_len, rz + win_len) for ra, rz in r_base]

    for s in range(1, n_shifts):
        all_sil = True
        sh_hits = 0
        for ca, cz in elig_calls:
            sil, hit, _ = eval_call_forward(t_ext, rows_ext, ca + s, cz + s, causal_rows_only, ext_len)
            if not sil:
                all_sil = False
                break
            sh_hits += int(hit)
        if all_sil:
            valid_hits.append(sh_hits)
            assert sh_hits <= len(elig_calls)

    return len(elig_calls), obs_hits, valid_hits


def score_collection(win_records, seed_shift, seed_sign, seed_boot, reverse_primary=False):
    rng_s = np.random.default_rng(seed_shift)
    rng_t = np.random.default_rng(seed_sign)
    rng_b = np.random.default_rng(seed_boot)

    p_sil_k = "rev_silent" if reverse_primary else "fwd_silent"
    p_hit_k = "rev_hits" if reverse_primary else "fwd_hits"
    p_sh_k = "rev_shifts" if reverse_primary else "fwd_shifts"
    o_sil_k = "fwd_silent" if reverse_primary else "rev_silent"
    o_hit_k = "fwd_hits" if reverse_primary else "rev_hits"
    o_sh_k = "fwd_shifts" if reverse_primary else "rev_shifts"

    pri_w = [w for w in win_records if w[p_sil_k] > 0]
    n_sil = sum(w[p_sil_k] for w in pri_w)
    n_hits = sum(w[p_hit_k] for w in pri_w)
    usual = sum(float(np.mean(w[p_sh_k])) for w in pri_w if w[p_sh_k])
    excess_total = n_hits - usual
    excess_rate = excess_total / n_sil if n_sil else 0.0

    if pri_w:
        shift_arrays = [np.asarray(w[p_sh_k], dtype=np.float64) for w in pri_w]
        sim_totals = np.zeros(N_SHIFT_DRAWS, dtype=np.float64)
        for arr in shift_arrays:
            sim_totals += arr[rng_s.integers(0, len(arr), size=N_SHIFT_DRAWS)]
        p_shift = float((1 + np.sum(sim_totals >= n_hits)) / (1 + N_SHIFT_DRAWS))
    else:
        p_shift = 1.0

    by_e2 = defaultdict(lambda: [0, 0.0, 0, 0.0])
    sil_by_e2 = defaultdict(int)
    for w in win_records:
        e2 = w["encounter_2d"]
        if w[p_sil_k] > 0 and w[p_sh_k]:
            by_e2[e2][0] += w[p_hit_k]
            by_e2[e2][1] += float(np.mean(w[p_sh_k]))
            sil_by_e2[e2] += w[p_sil_k]
        if w[o_sil_k] > 0 and w[o_sh_k]:
            by_e2[e2][2] += w[o_hit_k]
            by_e2[e2][3] += float(np.mean(w[o_sh_k]))

    e2_keys = sorted(by_e2.keys())
    n_e2 = len([k for k in e2_keys if sil_by_e2[k] > 0])
    D = np.array([(by_e2[k][0] - by_e2[k][1]) - (by_e2[k][2] - by_e2[k][3]) for k in e2_keys], dtype=np.float64)
    obs_D = float(D.sum())
    if len(D) > 0:
        signs = rng_t.choice([-1.0, 1.0], size=(N_SIGN_DRAWS, len(D)))
        sim_D = signs @ D
        p_turn = float((1 + np.sum(sim_D >= obs_D - 1e-12)) / (1 + N_SIGN_DRAWS))
    else:
        p_turn = 1.0

    pri_e2 = [k for k in e2_keys if sil_by_e2[k] > 0]
    if len(pri_e2) >= 2:
        ev = np.array([by_e2[k][0] - by_e2[k][1] for k in pri_e2], dtype=np.float64)
        es = np.array([sil_by_e2[k] for k in pri_e2], dtype=np.float64)
        idx = rng_b.integers(0, len(pri_e2), size=(N_BOOT_DRAWS, len(pri_e2)))
        br = ev[idx].sum(axis=1) / es[idx].sum(axis=1)
        ci_lo, ci_hi = float(np.percentile(br, 2.5)), float(np.percentile(br, 97.5))
        if abs(excess_total) > 1e-12:
            loo_min = min(float((excess_total - ev[i]) / excess_total) for i in range(len(pri_e2)))
        else:
            loo_min = 0.0
        pos_e = int(np.sum(ev > 1e-12))
        neg_e = int(np.sum(ev < -1e-12))
        n_nz = pos_e + neg_e
        if n_nz > 0:
            p_enc_sign = sum(math.comb(n_nz, k) for k in range(pos_e, n_nz + 1)) / (2.0 ** n_nz)
        else:
            p_enc_sign = 1.0
    else:
        ci_lo, ci_hi, loo_min, p_enc_sign, pos_e, neg_e = float("nan"), float("nan"), 0.0, 1.0, 0, 0

    return {
        "n_silent": n_sil,
        "n_hits": n_hits,
        "usual": round(usual, 4),
        "excess_rate": round(excess_rate, 6),
        "ci_lo": round(ci_lo, 6) if math.isfinite(ci_lo) else None,
        "ci_hi": round(ci_hi, 6) if math.isfinite(ci_hi) else None,
        "p_shift": round(p_shift, 6),
        "p_turn": round(p_turn, 6),
        "obs_D": round(obs_D, 4),
        "n_enc_2d": n_e2,
        "loo_min_share": round(loo_min, 4),
        "p_enc_sign": round(p_enc_sign, 6),
        "pos_enc": pos_e,
        "neg_enc": neg_e,
    }


def evaluate_subset(results, label, harp_clean_only=False):
    rs = [r for r in results if not (harp_clean_only and r["harp_has_rest"] == 1)]
    q1 = score_collection([r["q1"] for r in rs], [5029, 0], [5029, 2], [5029, 3], reverse_primary=False)
    q1_rev = score_collection([r["q1"] for r in rs], [5029, 30], [5029, 32], [5029, 33], reverse_primary=True)
    eye = score_collection([r["eye"] for r in rs], [5029, 10], [5029, 12], [5029, 13], reverse_primary=False)
    q2 = score_collection([r["q2"] for r in rs], [5029, 1], [5029, 22], [5029, 23], reverse_primary=False)
    q2_rev = score_collection([r["q2"] for r in rs], [5029, 41], [5029, 42], [5029, 43], reverse_primary=True)

    if eye["n_silent"] < 10:
        eye_gate = "NOT_POWERED"
        eye_ok = True
    else:
        eye_ok = eye["excess_rate"] >= 0.5 * q1["excess_rate"]
        eye_gate = "PASS" if eye_ok else "FAIL"

    q1_held = (
        q1["n_silent"] >= 40
        and q1["n_enc_2d"] >= 10
        and q1["p_shift"] <= 0.05
        and q1["ci_lo"] is not None
        and q1["ci_lo"] > 0.0
        and q1["loo_min_share"] >= 0.5
        and q1["p_turn"] <= 0.05
        and eye_ok
    )
    return {
        "subset": label,
        "n_windows": len(rs),
        "q1": q1,
        "q1_reverse": {
            "n_silent": q1_rev["n_silent"],
            "n_hits": q1_rev["n_hits"],
            "usual": q1_rev["usual"],
            "excess_rate": q1_rev["excess_rate"],
            "p_shift": q1_rev["p_shift"],
            "p_turn": q1_rev["p_turn"],
        },
        "eye": eye,
        "eye_gate": eye_gate,
        "q1_verdict": "HELD" if q1_held else "NOT_HELD",
        "q2": q2,
        "q2_reverse": {
            "n_silent": q2_rev["n_silent"],
            "n_hits": q2_rev["n_hits"],
            "usual": q2_rev["usual"],
            "excess_rate": q2_rev["excess_rate"],
            "p_shift": q2_rev["p_shift"],
            "p_turn": q2_rev["p_turn"],
        },
        "q2_verdict": ("HELD" if (q1_held and q2["p_shift"] <= 0.05 and (q2["ci_lo"] or -1) > 0 and q2["p_turn"] <= 0.05) else "NOT_HELD") if q1_held else "NO_READING",
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clicks", required=True, help="Path to window_clicks.jsonl")
    ap.add_argument("--out-dir", default=None, help="Output directory (defaults to fresh mkdtemp)")
    ap.add_argument("--publish", action="store_true", help="Write corrected_*.{csv,json.gz,json} to experiment folder")
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir) if args.out_dir else pathlib.Path(tempfile.mkdtemp(prefix="caller_hunts_corrected_"))
    out_dir.mkdir(parents=True, exist_ok=True)
    pub_dir = HERE if args.publish else out_dir

    with open(HERE / "harp_coverage.csv", encoding="utf-8") as f:
        harp_map = {r["encounter_6h"]: int(r["has_rest"]) for r in csv.DictReader(f)}

    rows_clicks = []
    with open(args.clicks, encoding="utf-8") as f:
        for line in f:
            rows_clicks.append(json.loads(line))
    rows_clicks.sort(key=lambda d: d["encounter_6h"])

    results = []
    profiles = {}
    g6_025_check = None
    g6_187_check = None
    max_shift_violation = 0

    for d in rows_clicks:
        oc = d["ocean"]
        eid = d["encounter_6h"]
        e2 = d["encounter_2d"]
        wl = float(d["we"]) - float(d["ws"])
        t_prim = np.asarray(d["t_prim"], dtype=np.float64)
        all_rows = [(float(a), float(z), bool(e)) for a, z, e in d["all_rows_local"]]
        all_rows_az = [(a, z) for a, z, _ in all_rows]
        bouts = rows_to_bouts(all_rows)
        bouts_in = [(a, z, eye) for a, z, eye in bouts if a >= SILENT_PRE_S and z <= wl - SILENT_PRE_S]
        q1_calls = [(a, z) for a, z, _ in bouts_in]
        eye_calls = [(a, z) for a, z, eye in bouts_in if eye]
        rows_in = [(a, z) for a, z, _ in all_rows if a >= SILENT_PRE_S and z <= wl - SILENT_PRE_S]
        q2_fwd_rows = select_q2_forecasts(rows_in, reverse=False)
        q2_rev_rows = select_q2_forecasts(rows_in, reverse=True)

        q1_fs, q1_fh, q1_fsh = shift_profile_corrected(t_prim, all_rows_az, q1_calls, False, False, wl)
        q1_rs, q1_rh, q1_rsh = shift_profile_corrected(t_prim, all_rows_az, q1_calls, False, True, wl)
        e_fs, e_fh, e_fsh = shift_profile_corrected(t_prim, all_rows_az, eye_calls, False, False, wl) if eye_calls else (0, 0, [])
        e_rs, e_rh, e_rsh = shift_profile_corrected(t_prim, all_rows_az, eye_calls, False, True, wl) if eye_calls else (0, 0, [])
        q2_fs, q2_fh, q2_fsh = shift_profile_corrected(t_prim, all_rows_az, q2_fwd_rows, True, False, wl)
        q2_rs, q2_rh, q2_rsh = shift_profile_corrected(t_prim, all_rows_az, q2_rev_rows, True, True, wl)

        for sil, sh in ((q1_fs, q1_fsh), (q1_rs, q1_rsh), (q2_fs, q2_fsh), (q2_rs, q2_rsh)):
            if sh and max(sh) > sil:
                max_shift_violation += 1

        if eid == "G6_025":
            g6_025_check = {
                "q1_fwd_sil": q1_fs, "q1_fwd_max_shift_hit": max(q1_fsh) if q1_fsh else 0, "q1_fwd_n_shifts": len(q1_fsh),
                "q2_fwd_sil": q2_fs, "q2_fwd_max_shift_hit": max(q2_fsh) if q2_fsh else 0,
            }
        if eid == "G6_187":
            g6_187_check = {
                "win_len_raw": wl, "n_shifts_used": int(round(wl)),
                "q1_fwd_sil": q1_fs, "q1_fwd_hits": q1_fh, "q1_fwd_n_valid": len(q1_fsh),
            }

        harp_rest = harp_map.get(eid, 0) if oc == "pacific" else 0
        results.append({
            "ocean": oc,
            "encounter_6h": eid,
            "encounter_2d": e2,
            "harp_has_rest": harp_rest,
            "win_len_s": round(wl, 6),
            "n_shifts_grid": int(round(wl)),
            "n_bouts_in": len(bouts_in),
            "n_rows_in": len(rows_in),
            "q1": {"encounter_2d": e2, "fwd_silent": q1_fs, "fwd_hits": q1_fh, "fwd_shifts": q1_fsh, "rev_silent": q1_rs, "rev_hits": q1_rh, "rev_shifts": q1_rsh},
            "eye": {"encounter_2d": e2, "fwd_silent": e_fs, "fwd_hits": e_fh, "fwd_shifts": e_fsh, "rev_silent": e_rs, "rev_hits": e_rh, "rev_shifts": e_rsh},
            "q2": {"encounter_2d": e2, "fwd_silent": q2_fs, "fwd_hits": q2_fh, "fwd_shifts": q2_fsh, "rev_silent": q2_rs, "rev_hits": q2_rh, "rev_shifts": q2_rsh},
        })
        profiles[eid] = {
            "q1_fwd": q1_fsh, "q1_rev": q1_rsh,
            "eye_fwd": e_fsh, "eye_rev": e_rsh,
            "q2_fwd": q2_fsh, "q2_rev": q2_rsh,
        }

    assert max_shift_violation == 0, f"Found {max_shift_violation} shift hits exceeding observed silent count!"

    gulf_res = [r for r in results if r["ocean"] == "gulf"]
    pac_res = [r for r in results if r["ocean"] == "pacific"]

    summary = {
        "gulf_continuous": evaluate_subset(gulf_res, "gulf_181_continuous", harp_clean_only=False),
        "pacific_harp_clean": evaluate_subset(pac_res, "pacific_39_harp_continuous", harp_clean_only=True),
        "pacific_all_unexcluded": evaluate_subset(pac_res, "pacific_51_unexcluded_comparison", harp_clean_only=False),
        "harp_audit": {
            "pacific_total_windows": len(pac_res),
            "pacific_excluded_rest_windows": sum(r["harp_has_rest"] for r in pac_res),
            "pacific_clean_windows": sum(1 - r["harp_has_rest"] for r in pac_res),
            "split_at_rest_surviving_bouts": 0,
            "split_at_rest_note": "All 12 excluded hawaii_k_33 windows have 75.0 s continuous blocks separated by 13-288 s rests; 0 sub-segments meet the >=93 s span needed for 45 s pre + 3-30 s post + 15 s steady.",
        },
        "bug_checks": {
            "max_shift_exceeds_obs_silent": max_shift_violation,
            "G6_025": g6_025_check,
            "G6_187": g6_187_check,
        },
    }

    csv_fields = [
        "ocean", "encounter_6h", "encounter_2d", "harp_has_rest", "win_len_s", "n_shifts_grid",
        "n_bouts_in", "n_rows_in",
        "q1_fwd_sil", "q1_fwd_hits", "q1_fwd_usual", "q1_rev_sil", "q1_rev_hits", "q1_rev_usual",
        "eye_fwd_sil", "eye_fwd_hits", "eye_fwd_usual", "eye_rev_sil", "eye_rev_hits", "eye_rev_usual",
        "q2_fwd_sil", "q2_fwd_hits", "q2_fwd_usual", "q2_rev_sil", "q2_rev_hits", "q2_rev_usual",
        "n_valid_shifts_q1",
    ]
    with open(pub_dir / "corrected_results.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_fields)
        w.writeheader()
        for r in results:
            def mu(xs):
                return round(float(np.mean(xs)), 6) if xs else 0.0
            w.writerow({
                "ocean": r["ocean"], "encounter_6h": r["encounter_6h"], "encounter_2d": r["encounter_2d"],
                "harp_has_rest": r["harp_has_rest"], "win_len_s": r["win_len_s"], "n_shifts_grid": r["n_shifts_grid"],
                "n_bouts_in": r["n_bouts_in"], "n_rows_in": r["n_rows_in"],
                "q1_fwd_sil": r["q1"]["fwd_silent"], "q1_fwd_hits": r["q1"]["fwd_hits"], "q1_fwd_usual": mu(r["q1"]["fwd_shifts"]),
                "q1_rev_sil": r["q1"]["rev_silent"], "q1_rev_hits": r["q1"]["rev_hits"], "q1_rev_usual": mu(r["q1"]["rev_shifts"]),
                "eye_fwd_sil": r["eye"]["fwd_silent"], "eye_fwd_hits": r["eye"]["fwd_hits"], "eye_fwd_usual": mu(r["eye"]["fwd_shifts"]),
                "eye_rev_sil": r["eye"]["rev_silent"], "eye_rev_hits": r["eye"]["rev_hits"], "eye_rev_usual": mu(r["eye"]["rev_shifts"]),
                "q2_fwd_sil": r["q2"]["fwd_silent"], "q2_fwd_hits": r["q2"]["fwd_hits"], "q2_fwd_usual": mu(r["q2"]["fwd_shifts"]),
                "q2_rev_sil": r["q2"]["rev_silent"], "q2_rev_hits": r["q2"]["rev_hits"], "q2_rev_usual": mu(r["q2"]["rev_shifts"]),
                "n_valid_shifts_q1": len(r["q1"]["fwd_shifts"]),
            })

    with gzip.open(pub_dir / "corrected_shift_profiles.json.gz", "wt", encoding="utf-8") as f:
        json.dump(profiles, f, separators=(",", ":"))

    with open(pub_dir / "corrected_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print(json.dumps(summary, indent=2))
    print(f"\nWrote corrected outputs to {pub_dir}")


if __name__ == "__main__":
    main()
