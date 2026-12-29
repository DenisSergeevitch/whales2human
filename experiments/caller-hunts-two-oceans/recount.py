#!/usr/bin/env python3
"""Independent zero-shared-code recount for T-5029 (experiments/caller-hunts-two-oceans).

ZERO imports from score.py. Implements plain-loop verification of:
  1. --offline (default): verifies summary.json from results.csv + shift_profiles.json.gz.
  2. --clicks-jsonl PATH: additionally recomputes all 232 windows' Q1/eye/Q2/Q4 counts
     directly from scratch window_clicks.jsonl using explicit Python loops.

Usage:
  python3 -I experiments/caller-hunts-two-oceans/recount.py --offline
  python3 -I experiments/caller-hunts-two-oceans/recount.py --clicks-jsonl /path/to/window_clicks.jsonl
"""
import argparse
import csv
import gzip
import json
import math
import pathlib
import sys
from collections import defaultdict
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent

SIL_PRE = 45.0
DELAY = 3.0
HUNT_MAX = 30.0
STEADY_LEN = 15.0
MIN_REG = 6
IV_MIN = 0.4
IV_MAX = 2.0
IV_TOL = 0.25
SLOW_MIN = 0.12
SLOW_MAX = 0.40
COPY_GAP = 0.12
BOUT_GAP = 60.0
ROW_CD = 30.0
EX_PRE = 0.01
EX_POST = 0.12
N_SHIFT = 9999
N_SIGN = 9999
N_BOOT = 2000


def collapse_plain(times, min_gap):
    if not times:
        return []
    out = [times[0]]
    last = times[0]
    for t in times[1:]:
        if t - last > min_gap:
            out.append(t)
            last = t
    return out


def exclude_rows_plain(times, rows):
    if not rows:
        return list(times)
    out = []
    for t in times:
        drop = False
        for a, z in rows:
            if a - EX_PRE <= t <= z + EX_POST:
                drop = True
                break
        if not drop:
            out.append(t)
    return out


def reg_intervals_plain(times):
    tc = collapse_plain(times, COPY_GAP)
    n = len(tc)
    if n < 2:
        return []
    gaps = [tc[i + 1] - tc[i] for i in range(n - 1)]
    m = len(gaps)
    reg = []
    for i in range(m):
        lo = 0 if i < 5 else i - 5
        hi = m if i + 6 > m else i + 6
        med = float(np.median(gaps[lo:hi]))
        if IV_MIN < med < IV_MAX and abs(gaps[i] - med) < IV_TOL * med:
            reg.append((tc[i], tc[i + 1]))
    return reg


def steady_exists(reg_pairs, s_lo, s_hi):
    if s_hi < s_lo or len(reg_pairs) < MIN_REG:
        return None
    for s in range(s_lo, s_hi + 1):
        cnt = 0
        end = s + STEADY_LEN
        for a, b in reg_pairs:
            if a >= s and b <= end:
                cnt += 1
                if cnt >= MIN_REG:
                    return s
    return None


def slow_in_window(times_before_cut, lo, hi):
    for t in times_before_cut:
        if lo <= t < hi:
            has_nb = False
            for u in times_before_cut:
                d = abs(u - t)
                if SLOW_MIN < d <= SLOW_MAX:
                    has_nb = True
                    break
            if not has_nb:
                return True
    return False


def eval_one_call(times_sorted, rows, ca, cz, causal, win_len):
    cut = cz + DELAY
    max_s = max(0, int(win_len) - int(STEADY_LEN))
    if causal:
        rows_k = [(a, z) for a, z in rows if z <= cz]
    else:
        rows_k = rows
    t_cut = [t for t in times_sorted if t < cut]
    t_known = exclude_rows_plain(t_cut, rows_k)
    reg_pre = reg_intervals_plain(t_known)
    pre_lo = max(0, int(math.ceil(ca - SIL_PRE)))
    pre_hi = min(max_s, int(math.floor(cut - STEADY_LEN)))
    if steady_exists(reg_pre, pre_lo, pre_hi) is not None:
        return False, False, None
    if slow_in_window(t_known, cz, cut):
        return False, False, None
    t_out = exclude_rows_plain(times_sorted, rows)
    reg_out = reg_intervals_plain(t_out)
    out_lo = max(0, int(math.ceil(cut)))
    out_hi = min(max_s, int(math.floor(cz + HUNT_MAX)))
    first = steady_exists(reg_out, out_lo, out_hi)
    return True, (first is not None), first


def merge_bouts_plain(rows_full):
    sr = sorted(rows_full, key=lambda x: (x[0], x[1]))
    bouts = []
    for a, z, eye in sr:
        if not bouts or a - bouts[-1][1] >= BOUT_GAP:
            bouts.append([a, z, bool(eye)])
        else:
            if z > bouts[-1][1]:
                bouts[-1][1] = z
            bouts[-1][2] = bouts[-1][2] or bool(eye)
    return [(b[0], b[1], b[2]) for b in bouts]


def select_q2_plain(rows_in, reverse=False):
    if not reverse:
        ordered = sorted(rows_in, key=lambda r: (r[1], r[0]))
        out, last_z = [], None
        for a, z in ordered:
            if last_z is None or a - last_z >= ROW_CD:
                out.append((a, z))
                last_z = z
        return out
    ordered = sorted(rows_in, key=lambda r: (-r[0], -r[1]))
    out, last_a = [], None
    for a, z in ordered:
        if last_a is None or last_a - z >= ROW_CD:
            out.append((a, z))
            last_a = a
    return out


def recount_ocean_stats(recs, seed_s, seed_t, seed_b):
    rng_s = np.random.default_rng(seed_s)
    rng_t = np.random.default_rng(seed_t)
    rng_b = np.random.default_rng(seed_b)

    fwd_w = [w for w in recs if w["fwd_silent"] > 0]
    n_sil = sum(w["fwd_silent"] for w in fwd_w)
    n_hits = sum(w["fwd_hits"] for w in fwd_w)
    usual = sum(sum(w["fwd_shifts"]) / len(w["fwd_shifts"]) for w in fwd_w if w["fwd_shifts"])
    ex_tot = n_hits - usual
    ex_rate = ex_tot / n_sil if n_sil else 0.0

    if fwd_w:
        sims = np.zeros(N_SHIFT, dtype=np.float64)
        for w in fwd_w:
            arr = np.asarray(w["fwd_shifts"], dtype=np.float64)
            sims += arr[rng_s.integers(0, len(arr), size=N_SHIFT)]
        p_shift = float((1 + np.sum(sims >= n_hits)) / (1 + N_SHIFT))
    else:
        p_shift = 1.0

    by_e = defaultdict(lambda: [0, 0.0, 0, 0.0])
    sil_e = defaultdict(int)
    for w in recs:
        k = w["encounter_2d"]
        if w["fwd_silent"] > 0 and w["fwd_shifts"]:
            by_e[k][0] += w["fwd_hits"]
            by_e[k][1] += sum(w["fwd_shifts"]) / len(w["fwd_shifts"])
            sil_e[k] += w["fwd_silent"]
        if w["rev_silent"] > 0 and w["rev_shifts"]:
            by_e[k][2] += w["rev_hits"]
            by_e[k][3] += sum(w["rev_shifts"]) / len(w["rev_shifts"])

    keys = sorted(by_e.keys())
    n_e2 = sum(1 for k in keys if sil_e[k] > 0)
    D = np.array([(by_e[k][0] - by_e[k][1]) - (by_e[k][2] - by_e[k][3]) for k in keys], dtype=np.float64)
    obs_D = float(D.sum())
    if len(D) > 0:
        sg = rng_t.choice([-1.0, 1.0], size=(N_SIGN, len(D)))
        p_turn = float((1 + np.sum(sg @ D >= obs_D - 1e-12)) / (1 + N_SIGN))
    else:
        p_turn = 1.0

    fkeys = [k for k in keys if sil_e[k] > 0]
    if len(fkeys) >= 2:
        ev = np.array([by_e[k][0] - by_e[k][1] for k in fkeys], dtype=np.float64)
        es = np.array([sil_e[k] for k in fkeys], dtype=np.float64)
        idx = rng_b.integers(0, len(fkeys), size=(N_BOOT, len(fkeys)))
        br = ev[idx].sum(axis=1) / es[idx].sum(axis=1)
        ci_lo, ci_hi = float(np.percentile(br, 2.5)), float(np.percentile(br, 97.5))
        loo_min = min(float((ex_tot - ev[i]) / ex_tot) for i in range(len(fkeys))) if abs(ex_tot) > 1e-12 else 0.0
        pos_e = int(np.sum(ev > 1e-12))
        neg_e = int(np.sum(ev < -1e-12))
        nnz = pos_e + neg_e
        p_sign = sum(math.comb(nnz, c) for c in range(pos_e, nnz + 1)) / (2.0 ** nnz) if nnz else 1.0
    else:
        ci_lo = ci_hi = None
        loo_min, p_sign, pos_e, neg_e = 0.0, 1.0, 0, 0

    return {
        "n_silent": n_sil,
        "n_hits": n_hits,
        "usual": round(usual, 4),
        "excess_rate": round(ex_rate, 6),
        "ci_lo": round(ci_lo, 6) if ci_lo is not None else None,
        "ci_hi": round(ci_hi, 6) if ci_hi is not None else None,
        "p_shift": round(p_shift, 6),
        "p_turn": round(p_turn, 6),
        "obs_D": round(obs_D, 4),
        "n_enc_2d": n_e2,
        "loo_min_share": round(loo_min, 4),
        "p_enc_sign": round(p_sign, 6),
        "pos_enc": pos_e,
        "neg_enc": neg_e,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", default=True)
    ap.add_argument("--clicks-jsonl", type=pathlib.Path, default=None)
    args = ap.parse_args()

    summary = json.loads((HERE / "summary.json").read_text())
    with gzip.open(HERE / "shift_profiles.json.gz", "rt", encoding="utf-8") as gz:
        profiles = json.load(gz)
    csv_rows = list(csv.DictReader(open(HERE / "results.csv")))

    checks = 0
    assert len(profiles) == 232 and len(csv_rows) == 232, f"Expected 232 rows, got {len(profiles)}/{len(csv_rows)}"
    checks += 1

    # Verify results.csv matches shift_profiles.json.gz row-by-row
    prof_by_id = {p["encounter_6h"]: p for p in profiles}
    for cr in csv_rows:
        p = prof_by_id[cr["encounter_6h"]]
        assert int(cr["q1_fwd_sil"]) == p["q1"]["fwd_silent"]
        assert int(cr["q1_fwd_hits"]) == p["q1"]["fwd_hits"]
        assert int(cr["q1_rev_sil"]) == p["q1"]["rev_silent"]
        assert int(cr["q1_rev_hits"]) == p["q1"]["rev_hits"]
        assert int(cr["eye_fwd_sil"]) == p["eye"]["fwd_silent"]
        assert int(cr["eye_fwd_hits"]) == p["eye"]["fwd_hits"]
        assert int(cr["q2_fwd_sil"]) == p["q2"]["fwd_silent"]
        assert int(cr["q2_fwd_hits"]) == p["q2"]["fwd_hits"]
        assert int(cr["q4_hits"]) == p["q4_hits"]
        assert int(cr["q4_faint_prior"]) == p["q4_faint_prior"]
        checks += 10

    # Verify ocean-level summary.json stats identically
    for oc in ("gulf", "pacific"):
        ps = [p for p in profiles if p["ocean"] == oc]
        exp = summary[oc]
        assert len(ps) == exp["n_windows"]
        checks += 1
        for key, seeds in (
            ("q1", ([5020, 0], [5020, 2], [5020, 3])),
            ("eye", ([5020, 10], [5020, 12], [5020, 13])),
            ("q2", ([5020, 1], [5020, 22], [5020, 23])),
        ):
            got = recount_ocean_stats([p[key] for p in ps], *seeds)
            for field, val in got.items():
                assert val == exp[key][field], f"{oc} {key}.{field}: got {val} != exp {exp[key][field]}"
                checks += 1
        q4h = sum(p["q4_hits"] for p in ps)
        q4f = sum(p["q4_faint_prior"] for p in ps)
        assert q4h == exp["q4_faint"]["q1_hits"] and q4f == exp["q4_faint"]["faint_prior"]
        checks += 2
        eye_ok = True if exp["eye"]["n_silent"] < 10 else (exp["eye"]["excess_rate"] >= 0.5 * exp["q1"]["excess_rate"])
        held = (
            exp["q1"]["n_silent"] >= 40
            and exp["q1"]["n_enc_2d"] >= 10
            and exp["q1"]["p_shift"] <= 0.05
            and exp["q1"]["ci_lo"] is not None
            and exp["q1"]["ci_lo"] > 0.0
            and exp["q1"]["loo_min_share"] >= 0.5
            and exp["q1"]["p_turn"] <= 0.05
            and eye_ok
        )
        assert ("HELD" if held else "NOT_HELD") == exp["q1_verdict"]
        checks += 1
        print(f"OFFLINE {oc.upper()}: q1={exp['q1']['n_hits']}/{exp['q1']['n_silent']} vs {exp['q1']['usual']:.4f} "
              f"excess={exp['q1']['excess_rate']:+.6f} CI=[{exp['q1']['ci_lo']}, {exp['q1']['ci_hi']}] "
              f"p_shift={exp['q1']['p_shift']} p_turn={exp['q1']['p_turn']} verdict={exp['q1_verdict']}")

    # Optional full click-to-window plain-loop recount from window_clicks.jsonl
    click_mismatches = 0
    if args.clicks_jsonl is not None:
        click_rows = [json.loads(l) for l in args.clicks_jsonl.read_text().splitlines() if l.strip()]
        assert len(click_rows) == 232
        for c in click_rows:
            eid = c["encounter_6h"]
            p = prof_by_id[eid]
            win_len = float(c["we"]) - float(c["ws"])
            tp = sorted(c["t_prim"])
            tf = sorted(c["t_faint"])
            rows_full = [(float(a), float(z), bool(e)) for a, z, e in c["all_rows_local"]]
            rows_az = [(a, z) for a, z, _ in rows_full]
            bouts = merge_bouts_plain(rows_full)
            bouts_in = [(a, z, eye) for a, z, eye in bouts if a >= SIL_PRE and z <= win_len - SIL_PRE]
            q1_calls = [(a, z) for a, z, _ in bouts_in]

            # Forward Q1 & Q4
            q1_fs = q1_fh = q4_h = q4_f = 0
            faint_reg = reg_intervals_plain(exclude_rows_plain(tf, rows_az))
            for ca, cz in q1_calls:
                sil, hit, _ = eval_one_call(tp, rows_az, ca, cz, False, win_len)
                if sil:
                    q1_fs += 1
                    if hit:
                        q1_fh += 1
                        q4_h += 1
                        pre_lo = max(0, int(math.ceil(ca - SIL_PRE)))
                        pre_hi = min(max(0, int(win_len) - int(STEADY_LEN)), int(math.floor(cz + DELAY - STEADY_LEN)))
                        if steady_exists(faint_reg, pre_lo, pre_hi) is not None:
                            q4_f += 1

            # Reverse Q1
            rtp = sorted(win_len - t for t in tp)
            rrows = [(win_len - z, win_len - a) for a, z in rows_az]
            q1_rs = q1_rh = 0
            for ca, cz in q1_calls:
                sil, hit, _ = eval_one_call(rtp, rrows, win_len - cz, win_len - ca, False, win_len)
                if sil:
                    q1_rs += 1
                    q1_rh += int(hit)

            # Eye forward
            e_fs = e_fh = 0
            for ca, cz, eye in bouts_in:
                if not eye:
                    continue
                sil, hit, _ = eval_one_call(tp, rows_az, ca, cz, False, win_len)
                if sil:
                    e_fs += 1
                    e_fh += int(hit)

            # Q2 causal forward & reverse
            rows_in = [(a, z) for a, z, _ in rows_full if a >= SIL_PRE and z <= win_len - SIL_PRE]
            q2_fs = q2_fh = q2_rs = q2_rh = 0
            for ca, cz in select_q2_plain(rows_in, False):
                sil, hit, _ = eval_one_call(tp, rows_az, ca, cz, True, win_len)
                if sil:
                    q2_fs += 1
                    q2_fh += int(hit)
            for ca, cz in select_q2_plain(rows_in, True):
                sil, hit, _ = eval_one_call(rtp, rrows, win_len - cz, win_len - ca, True, win_len)
                if sil:
                    q2_rs += 1
                    q2_rh += int(hit)

            got_tuple = (q1_fs, q1_fh, q1_rs, q1_rh, e_fs, e_fh, q2_fs, q2_fh, q2_rs, q2_rh, q4_h, q4_f)
            exp_tuple = (
                p["q1"]["fwd_silent"], p["q1"]["fwd_hits"], p["q1"]["rev_silent"], p["q1"]["rev_hits"],
                p["eye"]["fwd_silent"], p["eye"]["fwd_hits"],
                p["q2"]["fwd_silent"], p["q2"]["fwd_hits"], p["q2"]["rev_silent"], p["q2"]["rev_hits"],
                p["q4_hits"], p["q4_faint_prior"],
            )
            if got_tuple != exp_tuple:
                print(f"MISMATCH {eid}: got={got_tuple} exp={exp_tuple}")
                click_mismatches += 1
            checks += 12
        assert click_mismatches == 0, f"{click_mismatches} click-level mismatches!"
        print(f"CLICK-LEVEL PLAIN-LOOP RECOUNT: 232/232 windows exact match (0 mismatches)")

    print(f"ALL CHECKS PASS ({checks} checks)")


if __name__ == "__main__":
    main()
