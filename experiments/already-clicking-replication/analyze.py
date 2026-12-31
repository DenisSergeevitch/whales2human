"""Score all pre-registered hypotheses (P1-P5b) from saved per-event tables.

Usage (from repository root):
    python3 experiments/already-clicking-replication/analyze.py experiments/already-clicking-replication/results
"""
import collections
import csv
import datetime
import gzip
import json
import pathlib
import sys

import numpy as np

LIMIT, SPOT = 3.6, 5.0
LONG_NOISE = 10
BOOT_DRAWS = 4000
SEED = 20261228
LOUD_BINS = [(0, 14), (14, 16), (16, 18), (18, 22), (22, 99)]
ANGLE_BINS = [(0, 25), (25, 45), (45, 90), (90, 181)]
CLICK_BINS = [(0, 50), (50, 150), (150, 400), (400, 100000)]
MASK_DELTAS = (15, 20, 30, 60, 90)
ROOT = pathlib.Path(__file__).resolve().parents[2]
BEGIN_CSV = ROOT / "experiments" / "turn-to-starter" / "begin.csv.gz"


def week(rec):
    return (datetime.date(int(rec[:4]), int(rec[4:6]), int(rec[6:8])) - datetime.date(1970, 1, 1)).days // 7


def rows(path):
    with gzip.open(path, "rt") as f:
        return list(csv.DictReader(f))


def is_hit(r, s_key="score", o_key="off", spot=SPOT):
    return float(r[s_key]) >= LIMIT and float(r[o_key]) <= spot


def make_week_draws(W, rng, n_draws=BOOT_DRAWS):
    weeks = np.unique(W)
    by = [np.flatnonzero(W == w) for w in weeks]
    week_picks = [rng.integers(len(by), size=len(by)) for _ in range(n_draws)]
    draws = [np.concatenate([by[i] for i in wp]) for wp in week_picks]
    return weeks, by, draws, week_picks


def boot_ci(fn, draws):
    vals = np.array([fn(d) for d in draws], float)
    vals = vals[np.isfinite(vals)]
    if not len(vals):
        return float("nan"), float("nan")
    lo, hi = np.percentile(vals, (2.5, 97.5))
    return float(lo), float(hi)


def analyze_recorder(rec_dir, recorder, ble384_dates):
    rec_dir = pathlib.Path(rec_dir)
    key = lambda r: (r["recording"], round(float(r["begin"]), 2))

    R_all = rows(rec_dir / "beginnings.csv.gz")
    R = [r for r in R_all if r["turned"] == "0"]
    S_far = [r for r in R_all if r["turned"] != "0"]
    N_rows = rows(rec_dir / "near.csv.gz")
    E = rows(rec_dir / "beside.csv.gz")
    H = rows(rec_dir / "rhythm.csv.gz")
    P = rows(rec_dir / "planted.csv.gz")
    M = rows(rec_dir / "angular_masking.csv.gz")

    assert [key(r) for r in R] == [key(r) for r in E] == [key(r) for r in H], "Row key mismatch"
    at = {key(r): i for i, r in enumerate(R)}
    n = len(R)

    got = np.array([is_hit(r) for r in R], float)
    got3 = np.array([is_hit(r, spot=3.0) for r in R], float)
    got8 = np.array([is_hit(r, spot=8.0) for r in R], float)
    loud = np.array([float(r["loud"]) for r in R], float)
    before60 = np.array([int(r["before60"]) for r in R], int)
    li = np.array([int(r["listeners"]) > 0 for r in R], bool)
    nearest = np.array([float(r["nearest"]) for r in R], float)
    noisy = np.array([int(e["noisy_s"]) >= LONG_NOISE for e in E], bool)
    clicks_all = np.array([int(e["clicks_all_sides"]) for e in E], int)
    pgot = np.array([is_hit(e, "planted_score", "planted_off") for e in E], float)
    rule = (loud >= 18.0) & (before60 == 0)
    W = np.array([week(r["recording"]) for r in R], int)
    dates = np.array([r["recording"][:8] for r in R])
    non_ov = np.array([d not in ble384_dates for d in dates], bool)
    mins_of_hour = np.array([int(r["recording"][11:13]) for r in R], int)

    # Rhythm arrays
    rx = np.array([float(r["rhythm"]) if r["rhythm"] != "" else np.nan for r in H], float)
    rs = np.array([float(r["swapped"]) if r["swapped"] != "" else np.nan for r in H], float)
    rl = np.array([float(r["later"]) if r["later"] != "" else np.nan for r in H], float)
    bad_r = np.isnan(rx) | np.isnan(rs)
    rx[bad_r] = np.nan
    rs[bad_r] = np.nan

    # Near-arc background per beginning
    nc1216 = np.zeros(n, float)
    nn1216 = np.zeros(n, float)
    near_by_deg = {}
    for deg in (12, 16, 20, 30):
        c_d = np.zeros(n, float)
        n_d = np.zeros(n, float)
        for r in N_rows:
            if abs(int(r["degrees"])) == deg:
                i = at[key(r)]
                c_d[i] += is_hit(r)
                n_d[i] += 1.0
                if deg in (12, 16):
                    nc1216[i] += is_hit(r)
                    nn1216[i] += 1.0
        near_by_deg[deg] = (c_d, n_d)

    # Far turned background per beginning
    fc = np.zeros(n, float)
    fn_arr = np.zeros(n, float)
    for r in S_far:
        i = at[key(r)]
        fc[i] += is_hit(r)
        fn_arr[i] += 1.0

    rng = np.random.default_rng(SEED)
    weeks, by, draws, week_picks = make_week_draws(W, rng)
    every = np.arange(n)

    def subset_stats(mask):
        def raw_f(d):
            sub = d[mask[d]]
            return float(got[sub].mean()) if len(sub) else float("nan")

        def bg_f(d):
            sub = d[mask[d]]
            tot = nn1216[sub].sum()
            return float(nc1216[sub].sum() / tot) if tot > 0 else float("nan")

        def adj_f(d):
            f = raw_f(d)
            b = bg_f(d)
            return float((f - b) / (1.0 - b)) if np.isfinite(f) and np.isfinite(b) and b < 1.0 else float("nan")

        def far_bg_f(d):
            sub = d[mask[d]]
            tot = fn_arr[sub].sum()
            return float(fc[sub].sum() / tot) if tot > 0 else float("nan")

        def far_adj_f(d):
            f = raw_f(d)
            b = far_bg_f(d)
            return float((f - b) / (1.0 - b)) if np.isfinite(f) and np.isfinite(b) and b < 1.0 else float("nan")

        def rhy_only_f(d):
            sub = d[mask[d]]
            h = sub[got[sub] > 0]
            if not len(h) or np.all(np.isnan(rx[h])) or np.all(np.isnan(rl[sub])):
                return float("nan")
            mx, ms, ml = np.nanmean(rx[h]), np.nanmean(rs[h]), np.nanmean(rl[sub])
            return float((mx - ms) / (ml - ms)) if (ml - ms) > 1e-9 else float("nan")

        def rhy_all_f(d):
            f = raw_f(d)
            ro = rhy_only_f(d)
            return float(f * ro) if np.isfinite(f) and np.isfinite(ro) else float("nan")

        sub_idx = every[mask]
        h_idx = sub_idx[got[sub_idx] > 0]
        r_read = int(np.sum(~np.isnan(rx[h_idx])))
        return dict(
            n=int(mask.sum()),
            n_weeks=int(len(np.unique(W[mask]))),
            raw=raw_f(every),
            raw_ci=boot_ci(raw_f, draws),
            bg1216=bg_f(every),
            bg1216_ci=boot_ci(bg_f, draws),
            bg1216_n=int(nn1216[mask].sum()),
            adj1216=adj_f(every),
            adj1216_ci=boot_ci(adj_f, draws),
            far_bg=far_bg_f(every),
            far_adj=far_adj_f(every),
            far_adj_ci=boot_ci(far_adj_f, draws),
            rhy_only=rhy_only_f(every),
            rhy_only_ci=boot_ci(rhy_only_f, draws),
            rhy_all=rhy_all_f(every),
            rhy_all_ci=boot_ci(rhy_all_f, draws),
            rhy_read=r_read,
            rhy_found=int(len(h_idx)),
            rhy_mean_x=float(np.nanmean(rx[h_idx])) if r_read else float("nan"),
            rhy_mean_s=float(np.nanmean(rs[h_idx])) if r_read else float("nan"),
            rhy_mean_l=float(np.nanmean(rl[sub_idx])) if np.any(~np.isnan(rl[sub_idx])) else float("nan"),
            planted_beside=float(pgot[mask].mean()) if mask.sum() else float("nan"),
            planted_beside_clean=float(pgot[mask & (got == 0)].mean()) if (mask & (got == 0)).sum() else float("nan"),
        )

    # Leave-one-week-out sensitivity for primary P1 / P3 adj1216
    lowo_adj = []
    for w in weeks:
        mk = W != w
        b = nc1216[mk].sum() / max(nn1216[mk].sum(), 1)
        lowo_adj.append((int(w), int((W == w).sum()), float((got[mk].mean() - b) / (1.0 - b))))
    lowo_min = min(lowo_adj, key=lambda x: x[2])
    lowo_max = max(lowo_adj, key=lambda x: x[2])
    heaviest_w = max(lowo_adj, key=lambda x: x[1])

    # Clean-host planted calibration (gate.py)
    cal = {}
    for lvl in ("", "8.8", "5.8", "2.8"):
        sub = [r for r in P if r["level"] == lvl]
        hits = np.array([is_hit(r) for r in sub], float)
        w_p = np.array([week(r["recording"]) for r in sub], int)
        sub_l0 = [r for r in sub if float(r["loudest"]) == 0.0]
        sub_l1 = [r for r in sub if float(r["loudest"]) > 0.0]
        cal[lvl or "none"] = dict(
            n=len(sub),
            rate=float(hits.mean()) if len(sub) else float("nan"),
            no_other_n=len(sub_l0),
            no_other_rate=float(np.mean([is_hit(r) for r in sub_l0])) if sub_l0 else float("nan"),
            other_active_n=len(sub_l1),
            other_active_rate=float(np.mean([is_hit(r) for r in sub_l1])) if sub_l1 else float("nan"),
        )

    # P2: Table-only rule comparison
    def diff_fn(m_a, m_b, use_adj=False):
        def f(d):
            sa, sb = d[m_a[d]], d[m_b[d]]
            if not len(sa) or not len(sb):
                return float("nan")
            if not use_adj:
                return float(got[sa].mean() - got[sb].mean())
            ba = nc1216[sa].sum() / max(nn1216[sa].sum(), 1)
            bb = nc1216[sb].sum() / max(nn1216[sb].sum(), 1)
            return float((got[sa].mean() - ba) / (1 - ba) - (got[sb].mean() - bb) / (1 - bb))
        return f(every), boot_ci(f, draws)

    p2_all_gap, p2_all_gap_ci = diff_fn(~rule, rule, False)
    p2_nn_gap, p2_nn_gap_ci = diff_fn((~rule) & (~noisy), rule & (~noisy), False)

    # P4: Noise-drop / hourly hum check
    min_counts = collections.Counter(int(m) for m in mins_of_hour[noisy])
    min_totals = collections.Counter(int(m) for m in mins_of_hour)
    p4 = dict(
        after_noise_n=int(noisy.sum()),
        total_n=n,
        after_noise_rate=float(noisy.mean()),
        after_noise_ci=boot_ci(lambda d: float(noisy[d].mean()), draws),
        by_minute={str(m): [int(min_counts[m]), int(min_totals[m])] for m in sorted(min_totals)},
    )

    # P5b: Companion vs solo decomposition (no-noise)
    m_nn = ~noisy
    m_comp = m_nn & li
    m_solo = m_nn & (~li)
    raw_comp_diff, raw_comp_diff_ci = diff_fn(m_comp, m_solo, False)
    adj_comp_diff, adj_comp_diff_ci = diff_fn(m_comp, m_solo, True)

    # Loudness-standardized companion-minus-solo gap (weighted by comp bin distribution)
    def loud_std_fn(d):
        diffs, wts = [], []
        for lo, hi in LOUD_BINS:
            k1 = d[m_comp[d] & (loud[d] >= lo) & (loud[d] < hi)]
            k0 = d[m_solo[d] & (loud[d] >= lo) & (loud[d] < hi)]
            if len(k1) and len(k0):
                diffs.append(got[k1].mean() - got[k0].mean())
                wts.append(len(k1))
        return float(np.average(diffs, weights=wts)) if wts else float("nan")

    loud_std_diff = loud_std_fn(every)
    loud_std_ci = boot_ci(loud_std_fn, draws)

    loud_bins_table = []
    for lo, hi in LOUD_BINS:
        k1 = m_comp & (loud >= lo) & (loud < hi)
        k0 = m_solo & (loud >= lo) & (loud < hi)
        loud_bins_table.append(
            dict(
                bin=f"[{lo},{hi})",
                comp_n=int(k1.sum()),
                comp_faint=float(got[k1].mean()) if k1.sum() else float("nan"),
                solo_n=int(k0.sum()),
                solo_faint=float(got[k0].mean()) if k0.sum() else float("nan"),
                diff=float(got[k1].mean() - got[k0].mean()) if (k1.sum() and k0.sum()) else float("nan"),
            )
        )

    # Companion breakdown by nearest tracked whale angle (no-noise)
    angle_table = []
    for lo, hi in ANGLE_BINS:
        k = m_comp & (nearest >= lo) & (nearest < hi)
        kc = k & (got == 0)
        b_bg = nc1216[k].sum() / max(nn1216[k].sum(), 1) if k.sum() else float("nan")
        f_k = float(got[k].mean()) if k.sum() else float("nan")
        adj_k = float((f_k - b_bg) / (1.0 - b_bg)) if k.sum() and b_bg < 1.0 else float("nan")
        angle_table.append(
            dict(
                bin=f"[{lo},{hi})",
                n=int(k.sum()),
                n_weeks=int(len(np.unique(W[k]))) if k.sum() else 0,
                real_faint=f_k,
                bg1216=float(b_bg),
                adj1216=adj_k,
                planted_all=float(pgot[k].mean()) if k.sum() else float("nan"),
                planted_clean_n=int(kc.sum()),
                planted_clean=float(pgot[kc].mean()) if kc.sum() else float("nan"),
                median_loud=float(np.median(loud[k])) if k.sum() else float("nan"),
            )
        )

    # Far companion (nearest >= 45) vs loudness-matched solo
    m_comp_far = m_comp & (nearest >= 45.0)
    def far_comp_loud_std(d):
        diffs, wts = [], []
        for lo, hi in LOUD_BINS:
            k1 = d[m_comp_far[d] & (loud[d] >= lo) & (loud[d] < hi)]
            k0 = d[m_solo[d] & (loud[d] >= lo) & (loud[d] < hi)]
            if len(k1) and len(k0):
                diffs.append(got[k1].mean() - got[k0].mean())
                wts.append(len(k1))
        return float(np.average(diffs, weights=wts)) if wts else float("nan")

    far_comp_raw_diff, far_comp_raw_ci = diff_fn(m_comp_far, m_solo, False)
    far_comp_lstd = far_comp_loud_std(every)
    far_comp_lstd_ci = boot_ci(far_comp_loud_std, draws)

    # Click-density matched table (no-noise)
    click_table = []
    for lo, hi in CLICK_BINS:
        k1 = m_comp & (clicks_all >= lo) & (clicks_all < hi)
        k0 = m_solo & (clicks_all >= lo) & (clicks_all < hi)
        click_table.append(
            dict(
                bin=f"[{lo},{hi})",
                comp_n=int(k1.sum()),
                comp_faint=float(got[k1].mean()) if k1.sum() else float("nan"),
                solo_n=int(k0.sum()),
                solo_faint=float(got[k0].mean()) if k0.sum() else float("nan"),
                diff=float(got[k1].mean() - got[k0].mean()) if (k1.sum() and k0.sum()) else float("nan"),
            )
        )

    # P5a: Unconfounded paired angular masking analysis
    mask_summary = {}
    if M:
        by_host = collections.defaultdict(dict)
        host_meta = {}
        for r in M:
            h_id = int(r["host"])
            by_host[h_id][(int(r["delta"]), r["level"])] = r
            host_meta[h_id] = (r["recording"], week(r["recording"]), int(r["noisy_s"]) >= LONG_NOISE, int(r["clicks_all_sides"]), float(r["comp_loud"]))

        host_ids = sorted(by_host.keys())
        W_m = np.array([host_meta[h][1] for h in host_ids], int)
        noisy_m = np.array([host_meta[h][2] for h in host_ids], bool)
        rng_m = np.random.default_rng(SEED)
        _, _, m_draws, _ = make_week_draws(W_m, rng_m)
        m_every = np.arange(len(host_ids))

        # Curve by delta and level
        curve = {}
        for lvl in ("", "5.8", "2.8"):
            lbl = lvl or "none"
            curve[lbl] = {}
            for delta in MASK_DELTAS:
                sub = [by_host[h][(delta, lvl)] for h in host_ids if (delta, lvl) in by_host[h]]
                sub_nn = [by_host[h][(delta, lvl)] for h in host_ids if (delta, lvl) in by_host[h] and not host_meta[h][2]]
                if not sub:
                    continue
                found_arr = np.array([int(r["found"]) for r in sub], float)
                dc = sum(int(r["n_donor_clicks"]) for r in sub)
                fp = sum(int(r["n_F_pass"]) for r in sub)
                rv = sum(int(r["n_rest_veto"]) for r in sub)
                kp = sum(int(r["n_kept_peaks"]) for r in sub)
                n_off = sum(r["fail_reason"] == "off_pulled" for r in sub)
                n_low = sum(r["fail_reason"] == "score_low" for r in sub)
                curve[lbl][str(delta)] = dict(
                    n=len(sub),
                    found_rate=float(found_arr.mean()),
                    n_nn=len(sub_nn),
                    found_rate_nn=float(np.mean([int(r["found"]) for r in sub_nn])) if sub_nn else float("nan"),
                    n_off_pulled=int(n_off),
                    n_score_low=int(n_low),
                    n_donor_clicks=int(dc),
                    f_pass_frac=float(fp / dc) if dc else 0.0,
                    rest_veto_of_fpass=float(rv / fp) if fp else 0.0,
                    kept_frac=float(kp / dc) if dc else 0.0,
                )

        # Paired differences A(delta) - A(90) with weekly bootstrap
        paired = {}
        for lvl in ("5.8", "2.8", ""):
            lbl = lvl or "none"
            paired[lbl] = {}
            for delta in (15, 20, 30, 60):
                has = np.array([(delta, lvl) in by_host[h] and (90, lvl) in by_host[h] for h in host_ids], bool)
                vals_d = np.array([int(by_host[h][(delta, lvl)]["found"]) if has[i] else np.nan for i, h in enumerate(host_ids)], float)
                vals_90 = np.array([int(by_host[h][(90, lvl)]["found"]) if has[i] else np.nan for i, h in enumerate(host_ids)], float)

                def p_diff(idx_arr, nn_only=False):
                    mk = has[idx_arr] & (~noisy_m[idx_arr] if nn_only else True)
                    ii = idx_arr[mk]
                    return float(np.mean(vals_d[ii] - vals_90[ii])) if len(ii) else float("nan")

                # Leave-one-week-out for paired diff
                m_wks = np.unique(W_m[has])
                lowo_p = [float(np.mean(vals_d[has & (W_m != w)] - vals_90[has & (W_m != w)])) for w in m_wks if np.any(has & (W_m != w))]

                paired[lbl][f"{delta}_vs_90"] = dict(
                    n_pairs=int(has.sum()),
                    n_weeks=int(len(m_wks)),
                    rate_delta=float(np.nanmean(vals_d[has])) if has.sum() else float("nan"),
                    rate_90=float(np.nanmean(vals_90[has])) if has.sum() else float("nan"),
                    diff=p_diff(m_every, False),
                    ci=boot_ci(lambda d: p_diff(d, False), m_draws),
                    diff_nn=p_diff(m_every, True),
                    ci_nn=boot_ci(lambda d: p_diff(d, True), m_draws),
                    lowo_range=(min(lowo_p), max(lowo_p)) if lowo_p else (float("nan"), float("nan")),
                )

        # Masking-adjusted pre-clicking rate p_comp vs p_solo using interpolated A(nearest) at 5.8 dB.
        # Refit both A(delta) (angular_masking.csv.gz) and A_solo (planted.csv.gz no_other) jointly
        # inside every weekly bootstrap draw using the exact same sampled weeks.
        deltas_arr = np.array([15.0, 20.0, 30.0, 60.0, 90.0])
        a58_curve = np.array([curve["5.8"][str(int(d))]["found_rate"] for d in deltas_arr])
        b0_curve = np.array([curve["none"][str(int(d))]["found_rate"] for d in deltas_arr])
        a58_solo = cal["5.8"]["no_other_rate"] if np.isfinite(cal["5.8"]["no_other_rate"]) else cal["5.8"]["rate"]
        b0_solo = cal["none"]["no_other_rate"] if np.isfinite(cal["none"]["no_other_rate"]) else cal["none"]["rate"]

        # Precompute per-week hit/trial counts for joint weekly resampling of calibration
        wk_to_idx = {int(w): idx for idx, w in enumerate(weeks)}
        n_wks = len(weeks)
        m58_hits_wk = np.zeros((n_wks, len(deltas_arr)), float)
        m58_cnt_wk = np.zeros((n_wks, len(deltas_arr)), float)
        for h_id in host_ids:
            wi = wk_to_idx.get(int(host_meta[h_id][1]))
            if wi is None:
                continue
            for di, delta in enumerate(MASK_DELTAS):
                rec_m = by_host[h_id].get((delta, "5.8"))
                if rec_m is not None:
                    m58_hits_wk[wi, di] += int(rec_m["found"])
                    m58_cnt_wk[wi, di] += 1.0

        p58_hits_wk = np.zeros(n_wks, float)
        p58_cnt_wk = np.zeros(n_wks, float)
        p58_solo_rows = [r for r in P if r["level"] == "5.8" and float(r["loudest"]) == 0.0]
        if not p58_solo_rows:
            p58_solo_rows = [r for r in P if r["level"] == "5.8"]
        for r in p58_solo_rows:
            wi = wk_to_idx.get(int(week(r["recording"])))
            if wi is not None:
                p58_hits_wk[wi] += is_hit(r)
                p58_cnt_wk[wi] += 1.0

        def refit_cal(wp):
            h_m = m58_hits_wk[wp].sum(axis=0)
            c_m = m58_cnt_wk[wp].sum(axis=0)
            a_c = np.where(c_m > 0, h_m / np.maximum(c_m, 1.0), a58_curve)
            h_p = p58_hits_wk[wp].sum()
            c_p = p58_cnt_wk[wp].sum()
            a_s = float(h_p / c_p) if c_p > 0 else float(a58_solo)
            return a_c, a_s

        # Expected effective sensitivity weighted across real comp beginnings' nearest-whale angles
        eff_A_comp = np.interp(np.clip(nearest, 15.0, 90.0), deltas_arr, a58_curve)
        eff_B_comp = np.interp(np.clip(nearest, 15.0, 90.0), deltas_arr, b0_curve)

        def p_comp_adj_fn(d, a_c=a58_curve):
            sub = d[m_comp[d]]
            if not len(sub):
                return float("nan")
            f = got[sub].mean()
            b = nc1216[sub].sum() / max(nn1216[sub].sum(), 1)
            a_eff = np.interp(np.clip(nearest[sub], 15.0, 90.0), deltas_arr, a_c).mean()
            return float((f - b) / max(a_eff - b, 1e-6))

        def p_solo_adj_fn(d, a_s=a58_solo):
            sub = d[m_solo[d]]
            if not len(sub):
                return float("nan")
            f = got[sub].mean()
            b = nc1216[sub].sum() / max(nn1216[sub].sum(), 1)
            return float((f - b) / max(a_s - b, 1e-6))

        # Loudness-standardized masking-adjusted residual p_comp - p_solo
        def p_lstd_diff_fn(d, a_c=a58_curve, a_s=a58_solo):
            diffs, wts = [], []
            for lo, hi in LOUD_BINS:
                k1 = d[m_comp[d] & (loud[d] >= lo) & (loud[d] < hi)]
                k0 = d[m_solo[d] & (loud[d] >= lo) & (loud[d] < hi)]
                if len(k1) and len(k0):
                    b1 = nc1216[k1].sum() / max(nn1216[k1].sum(), 1)
                    b0 = nc1216[k0].sum() / max(nn1216[k0].sum(), 1)
                    a1 = np.interp(np.clip(nearest[k1], 15.0, 90.0), deltas_arr, a_c).mean()
                    p1 = (got[k1].mean() - b1) / max(a1 - b1, 0.05)
                    p0 = (got[k0].mean() - b0) / max(a_s - b0, 0.05)
                    diffs.append(p1 - p0)
                    wts.append(len(k1))
            return float(np.average(diffs, weights=wts)) if wts else float("nan")

        def joint_boot_ci(fn):
            vals = []
            for d, wp in zip(draws, week_picks):
                a_c, a_s = refit_cal(wp)
                vals.append(fn(d, a_c, a_s))
            vals = np.array(vals, float)
            vals = vals[np.isfinite(vals)]
            if not len(vals):
                return float("nan"), float("nan")
            lo, hi = np.percentile(vals, (2.5, 97.5))
            return float(lo), float(hi)

        # Also check 5.8 dB angular recovery by clicks_all_sides (<150 vs >=150) at delta=90 and delta=15
        c_arr = np.array([host_meta[h][3] for h in host_ids])
        by_density = {}
        for delta in (15, 20, 90):
            lo_h = [int(by_host[h][(delta, "5.8")]["found"]) for i, h in enumerate(host_ids) if (delta, "5.8") in by_host[h] and c_arr[i] < 150]
            hi_h = [int(by_host[h][(delta, "5.8")]["found"]) for i, h in enumerate(host_ids) if (delta, "5.8") in by_host[h] and c_arr[i] >= 150]
            by_density[str(delta)] = dict(
                lt150_n=len(lo_h), lt150_rate=float(np.mean(lo_h)) if lo_h else float("nan"),
                ge150_n=len(hi_h), ge150_rate=float(np.mean(hi_h)) if hi_h else float("nan"),
            )

        mask_summary = dict(
            n_hosts=len(host_ids),
            n_weeks=int(len(np.unique(W_m))),
            curve=curve,
            paired=paired,
            by_density=by_density,
            eff_A_comp_mean=float(eff_A_comp[m_comp].mean()) if m_comp.sum() else float("nan"),
            a58_solo=float(a58_solo),
            p_comp=p_comp_adj_fn(every),
            p_comp_ci=joint_boot_ci(lambda d, ac, as_: p_comp_adj_fn(d, ac)),
            p_comp_ci_fixed_cal=boot_ci(p_comp_adj_fn, draws),
            p_solo=p_solo_adj_fn(every),
            p_solo_ci=joint_boot_ci(lambda d, ac, as_: p_solo_adj_fn(d, as_)),
            p_solo_ci_fixed_cal=boot_ci(p_solo_adj_fn, draws),
            p_diff=p_comp_adj_fn(every) - p_solo_adj_fn(every),
            p_diff_ci=joint_boot_ci(lambda d, ac, as_: p_comp_adj_fn(d, ac) - p_solo_adj_fn(d, as_)),
            p_diff_ci_fixed_cal=boot_ci(lambda d: p_comp_adj_fn(d) - p_solo_adj_fn(d), draws),
            p_lstd_diff=p_lstd_diff_fn(every),
            p_lstd_diff_ci=joint_boot_ci(lambda d, ac, as_: p_lstd_diff_fn(d, ac, as_)),
            p_lstd_diff_ci_fixed_cal=boot_ci(p_lstd_diff_fn, draws),
        )

    res = dict(
        recorder=recorder,
        n_beginnings=n,
        n_weeks=int(len(weeks)),
        heaviest_week=dict(week=heaviest_w[0], n=heaviest_w[1], adj_without=heaviest_w[2]),
        lowo_adj_range=(lowo_min[2], lowo_max[2]),
        calibration=cal,
        subsets=dict(
            all=subset_stats(np.ones(n, bool)),
            no_noise=subset_stats(m_nn),
            after_noise=subset_stats(noisy),
            rule_all=subset_stats(rule),
            not_rule_all=subset_stats(~rule),
            rule_no_noise=subset_stats(rule & m_nn),
            not_rule_no_noise=subset_stats((~rule) & m_nn),
            comp_no_noise=subset_stats(m_comp),
            solo_no_noise=subset_stats(m_solo),
            comp_all=subset_stats(li),
            solo_all=subset_stats(~li),
            non_overlapping_ble384=subset_stats(non_ov),
        ),
        near_deg_rates={str(deg): float(near_by_deg[deg][0].sum() / max(near_by_deg[deg][1].sum(), 1)) for deg in (12, 16, 20, 30)},
        spot3_raw=float(got3.mean()),
        spot8_raw=float(got8.mean()),
        p2=dict(
            all_gap=p2_all_gap, all_gap_ci=p2_all_gap_ci,
            nn_gap=p2_nn_gap, nn_gap_ci=p2_nn_gap_ci,
        ),
        p4=p4,
        p5b=dict(
            comp_median_loud=float(np.median(loud[m_comp])) if m_comp.sum() else float("nan"),
            solo_median_loud=float(np.median(loud[m_solo])) if m_solo.sum() else float("nan"),
            comp_median_nearest=float(np.median(nearest[m_comp])) if m_comp.sum() else float("nan"),
            solo_median_nearest=float(np.median(nearest[m_solo])) if m_solo.sum() else float("nan"),
            comp_median_clicks=float(np.median(clicks_all[m_comp])) if m_comp.sum() else float("nan"),
            solo_median_clicks=float(np.median(clicks_all[m_solo])) if m_solo.sum() else float("nan"),
            raw_diff=raw_comp_diff, raw_diff_ci=raw_comp_diff_ci,
            adj_diff=adj_comp_diff, adj_diff_ci=adj_comp_diff_ci,
            loud_std_diff=loud_std_diff, loud_std_ci=loud_std_ci,
            loud_bins=loud_bins_table,
            angle_bins=angle_table,
            click_bins=click_table,
            far_comp_n=int(m_comp_far.sum()),
            far_comp_weeks=int(len(np.unique(W[m_comp_far]))) if m_comp_far.sum() else 0,
            far_comp_raw_diff=far_comp_raw_diff, far_comp_raw_ci=far_comp_raw_ci,
            far_comp_loud_std_diff=far_comp_lstd, far_comp_loud_std_ci=far_comp_lstd_ci,
        ),
        p5a=mask_summary,
    )
    return res


def fmt_pct(x, ci=None):
    if not np.isfinite(x):
        return "n/a"
    s = f"{100*x:.1f}%"
    if ci is not None and np.isfinite(ci[0]) and np.isfinite(ci[1]):
        s += f" ({100*ci[0]:.1f} to {100*ci[1]:.1f}%)"
    return s


def fmt_pp(x, ci=None):
    if not np.isfinite(x):
        return "n/a"
    s = f"{100*x:+.1f} pp"
    if ci is not None and np.isfinite(ci[0]) and np.isfinite(ci[1]):
        s += f" ({100*ci[0]:+.1f} to {100*ci[1]:+.1f} pp)"
    return s


def format_report(summary):
    lines = []
    for name, d in summary.items():
        lines.append(f"==================== {name} ====================")
        s_all = d["subsets"]["all"]
        s_nn = d["subsets"]["no_noise"]
        lines.append(f"Beginnings: {d['n_beginnings']} across {d['n_weeks']} weeks (LOWO adj1216 range: {100*d['lowo_adj_range'][0]:.1f}% to {100*d['lowo_adj_range'][1]:.1f}%; heaviest week n={d['heaviest_week']['n']}, adj without={100*d['heaviest_week']['adj_without']:.1f}%)")
        c = d["calibration"]
        lines.append(f"Clean-host calibration ({c['none']['n']} hosts): empty={100*c['none']['rate']:.1f}%, 2.8dB={100*c['2.8']['rate']:.1f}%, 5.8dB={100*c['5.8']['rate']:.1f}%, 8.8dB={100*c['8.8']['rate']:.1f}%")
        lines.append(f"  Clean-host 5.8dB split: no_other={100*c['5.8']['no_other_rate']:.1f}% (n={c['5.8']['no_other_n']}), other_active={100*c['5.8']['other_active_rate']:.1f}% (n={c['5.8']['other_active_n']})")
        lines.append(f"All beginnings: raw={fmt_pct(s_all['raw'], s_all['raw_ci'])}, near12-16={fmt_pct(s_all['bg1216'], s_all['bg1216_ci'])}, adj1216={fmt_pct(s_all['adj1216'], s_all['adj1216_ci'])}, far_adj={fmt_pct(s_all['far_adj'], s_all['far_adj_ci'])}")
        lines.append(f"  Spot sensitivity: <=3deg={100*d['spot3_raw']:.1f}%, <=5deg={100*s_all['raw']:.1f}%, <=8deg={100*d['spot8_raw']:.1f}%")
        lines.append(f"  Unbounded rhythm-continuity ratio (readable {s_all['rhy_read']}/{s_all['rhy_found']}): of_found={fmt_pct(s_all['rhy_only'], s_all['rhy_only_ci'])}, of_all={fmt_pct(s_all['rhy_all'], s_all['rhy_all_ci'])} (x={s_all['rhy_mean_x']:+.2f}, swap={s_all['rhy_mean_s']:+.2f}, cut={s_all['rhy_mean_l']:+.2f})")
        lines.append(f"No-noise ({s_nn['n']}): raw={fmt_pct(s_nn['raw'], s_nn['raw_ci'])}, adj1216={fmt_pct(s_nn['adj1216'], s_nn['adj1216_ci'])}, rhythm_ratio_of_found={fmt_pct(s_nn['rhy_only'], s_nn['rhy_only_ci'])}")
        if d["subsets"]["non_overlapping_ble384"]["n"] != d["n_beginnings"]:
            sn = d["subsets"]["non_overlapping_ble384"]
            lines.append(f"Non-overlapping dates with BLE2018-384 ({sn['n']}, {sn['n_weeks']} wks): raw={fmt_pct(sn['raw'], sn['raw_ci'])}, adj1216={fmt_pct(sn['adj1216'], sn['adj1216_ci'])}, rhythm_ratio_of_found={fmt_pct(sn['rhy_only'], sn['rhy_only_ci'])}")
        # P2
        sr = d["subsets"]["rule_all"]; snr = d["subsets"]["not_rule_all"]
        sr_nn = d["subsets"]["rule_no_noise"]; snr_nn = d["subsets"]["not_rule_no_noise"]
        lines.append(f"P2 Table-only rule (loud>=18 & before60==0):")
        lines.append(f"  All:      rule ({sr['n']})={fmt_pct(sr['raw'], sr['raw_ci'])} vs other ({snr['n']})={fmt_pct(snr['raw'], snr['raw_ci'])} | gap={fmt_pp(d['p2']['all_gap'], d['p2']['all_gap_ci'])}")
        lines.append(f"  No-noise: rule ({sr_nn['n']})={fmt_pct(sr_nn['raw'], sr_nn['raw_ci'])} vs other ({snr_nn['n']})={fmt_pct(snr_nn['raw'], snr_nn['raw_ci'])} | gap={fmt_pp(d['p2']['nn_gap'], d['p2']['nn_gap_ci'])}")
        # P4
        p4 = d["p4"]
        lines.append(f"P4 Noise-drop / hourly hum: {p4['after_noise_n']}/{p4['total_n']} = {fmt_pct(p4['after_noise_rate'], p4['after_noise_ci'])}")
        top_mins = sorted(p4["by_minute"].items(), key=lambda kv: -kv[1][0])[:5]
        lines.append(f"  Top minutes of hour with noise drops: {top_mins}")
        # P5b
        p5b = d["p5b"]
        sc = d["subsets"]["comp_no_noise"]; ss = d["subsets"]["solo_no_noise"]
        lines.append(f"P5b Companion vs Solo (no-noise):")
        lines.append(f"  comp (n={sc['n']}, {sc['n_weeks']} wks, med_loud={p5b['comp_median_loud']:.1f}, med_nearest={p5b['comp_median_nearest']:.1f}deg, med_clicks={p5b['comp_median_clicks']:.0f}): raw={fmt_pct(sc['raw'], sc['raw_ci'])}, adj1216={fmt_pct(sc['adj1216'], sc['adj1216_ci'])}, rhythm_ratio_of_all={fmt_pct(sc['rhy_all'], sc['rhy_all_ci'])}")
        lines.append(f"  solo (n={ss['n']}, {ss['n_weeks']} wks, med_loud={p5b['solo_median_loud']:.1f}, med_nearest={p5b['solo_median_nearest']:.1f}deg, med_clicks={p5b['solo_median_clicks']:.0f}): raw={fmt_pct(ss['raw'], ss['raw_ci'])}, adj1216={fmt_pct(ss['adj1216'], ss['adj1216_ci'])}, rhythm_ratio_of_all={fmt_pct(ss['rhy_all'], ss['rhy_all_ci'])}")
        lines.append(f"  Raw diff: {fmt_pp(p5b['raw_diff'], p5b['raw_diff_ci'])} | Adj1216 diff: {fmt_pp(p5b['adj_diff'], p5b['adj_diff_ci'])} | Loudness-standardized diff: {fmt_pp(p5b['loud_std_diff'], p5b['loud_std_ci'])}")
        lines.append(f"  Far companion (nearest>=45deg, n={p5b['far_comp_n']}, {p5b['far_comp_weeks']} wks) vs solo: raw={fmt_pp(p5b['far_comp_raw_diff'], p5b['far_comp_raw_ci'])}, loud-std={fmt_pp(p5b['far_comp_loud_std_diff'], p5b['far_comp_loud_std_ci'])}")
        lines.append("  Companion by nearest tracked whale angle:")
        for row in p5b["angle_bins"]:
            lines.append(f"    {row['bin']:>8s}: n={row['n']:3d} ({row['n_weeks']:2d}w) real={fmt_pct(row['real_faint']):>6s} adj1216={fmt_pct(row['adj1216']):>6s} planted_all={fmt_pct(row['planted_all']):>6s} planted_clean({row['planted_clean_n']:2d})={fmt_pct(row['planted_clean']):>6s} med_loud={row['median_loud']:.1f}")
        lines.append("  Matched clicks_all_sides bins (comp vs solo):")
        for row in p5b["click_bins"]:
            lines.append(f"    {row['bin']:>12s}: comp={fmt_pct(row['comp_faint']):>6s} (n={row['comp_n']:3d}) vs solo={fmt_pct(row['solo_faint']):>6s} (n={row['solo_n']:3d}) diff={fmt_pp(row['diff'])}")
        # P5a
        if d["p5a"]:
            m = d["p5a"]
            lines.append(f"P5a Unconfounded Paired Angular Masking ({m['n_hosts']} total hosts, {m['n_weeks']} weeks):")
            for lvl in ("none", "5.8", "2.8"):
                parts = []
                for delta in MASK_DELTAS:
                    c_d = m["curve"][lvl].get(str(delta))
                    if c_d:
                        extra = f" [off>5deg={c_d['n_off_pulled']}, low={c_d['n_score_low']}, veto={100*c_d['rest_veto_of_fpass']:.1f}%]" if lvl != "none" else ""
                        parts.append(f"{delta}°={100*c_d['found_rate']:.1f}%({c_d['n']}){extra}")
                lines.append(f"  lvl={lvl:>4s}: " + " | ".join(parts))
            for lvl in ("5.8", "2.8", "none"):
                lines.append(f"  Paired diffs vs 90° (lvl={lvl}):")
                for k_p in ("15_vs_90", "20_vs_90", "30_vs_90", "60_vs_90"):
                    pr = m["paired"][lvl][k_p]
                    lines.append(f"    {k_p}: n={pr['n_pairs']:3d} ({pr['n_weeks']:2d}w) {100*pr['rate_delta']:.1f}% vs {100*pr['rate_90']:.1f}% -> {fmt_pp(pr['diff'], pr['ci'])} [LOWO: {100*pr['lowo_range'][0]:+.1f} to {100*pr['lowo_range'][1]:+.1f} pp]")
            lines.append(f"  Masking-corrected pre-clicking (eff_A_comp={100*m['eff_A_comp_mean']:.1f}%, A_solo={100*m['a58_solo']:.1f}%; calibration refitted in every weekly draw):")
            lines.append(f"    p_comp={fmt_pct(m['p_comp'], m['p_comp_ci'])}, p_solo={fmt_pct(m['p_solo'], m['p_solo_ci'])}, diff={fmt_pp(m['p_diff'], m['p_diff_ci'])}, loud-std diff={fmt_pp(m['p_lstd_diff'], m['p_lstd_diff_ci'])}")
            lines.append(f"    (conditional on fixed calibration: diff={fmt_pp(m['p_diff'], m['p_diff_ci_fixed_cal'])}, loud-std diff={fmt_pp(m['p_lstd_diff'], m['p_lstd_diff_ci_fixed_cal'])})")
            lines.append(f"  Density split at 5.8dB: " + ", ".join(f"{k}°: <150={100*v['lt150_rate']:.1f}%({v['lt150_n']}) vs >=150={100*v['ge150_rate']:.1f}%({v['ge150_n']})" for k, v in m["by_density"].items()))
        lines.append("")
    return "\n".join(lines)


def main():
    res_root = pathlib.Path(sys.argv[1])
    with gzip.open(BEGIN_CSV, "rt") as f:
        ble384_dates = {r["recording"][:8] for r in csv.DictReader(f) if r["recorder"] == "BLE2018-384"}

    summary = {}
    for rec in ("BLE2019-705", "SAV2018-509"):
        d = res_root / rec
        if (d / "beginnings.csv.gz").exists():
            summary[rec] = analyze_recorder(d, rec, ble384_dates)

    (res_root / "summary.json").write_text(json.dumps(summary, indent=2))
    txt = format_report(summary)
    (res_root / "summary.txt").write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
