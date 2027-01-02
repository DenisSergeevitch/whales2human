#!/usr/bin/env python3
"""Score T261227-b201 outputs using direct-path-only cohort selection on isolated foraging/mixed
tracks (<=300 s untruncated), five mutually exclusive echo outcomes under exact stationary seabed
geometry over [h_lo, h_hi], PR #3794 moving-bottom G(d,R,r) exclusion (evaluating both full-track
and standalone Half-1 / Half-2 bounds across candidate heights; dual {10, 14.5} m on PHR B +
{10, 20} m sensitivity), equal-encounter rate, week-aware permutation p-value, long-window
(>=120 s, >=180 s, n_pairs>=80), no-ladd, and sign-flip sensitivities, non-vacuous quiet-window
noise controls, @crimeacs q>=1.5 audit, and fail-closed Stage-B error gating.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import pathlib
import random
import sys
from collections import Counter
from datetime import datetime, timezone

Q_PRIMARY = 2.0
Q_DIRECT_AUDIT = 1.5
MIN_CUTS = 16
MATCH_TOL_MS = 0.15
LOW_CUT_MS = 3.74
EDGE_LO_MS = 2.24
EDGE_HI_MS = 9.96
SEABED_SHIFT_TOL_MS = 0.50
ENC_GAP_S = 6.0 * 3600.0
PERM_DRAWS = 2000
PERM_SEED = 404
STAGE_B_MAX_ERR_FRAC = 0.05
C_WATER = 1500.0
M_PER_MS = C_WATER / 1000.0
EPS = 1e-6


def _f(row: dict, key: str) -> float | None:
    val = row.get(key, "")
    if val in ("", None):
        return None
    v = float(val)
    return v if math.isfinite(v) else None


def _non_edge(vals: list[float]) -> bool:
    return all(EDGE_LO_MS < v < EDGE_HI_MS for v in vals)


def _slope(d: float, radius: float) -> float:
    return d / math.sqrt(4.0 * radius * radius - d * d)


def _pair_motion_limits(
    lag_d: float, lag_e: float, z_h: float, h_bot: float, dur_s: float,
    dt_med_ms: float, dt_drift_ms: float, v_max: float, tol_ms: float, pad_s: float,
) -> tuple[bool, bool, float, float] | None:
    a = M_PER_MS * (lag_d - tol_ms)
    b = M_PER_MS * (lag_e + tol_ms)
    s0 = M_PER_MS * (dt_med_ms - 1.0)
    s1 = M_PER_MS * max(0.0, dt_med_ms - dt_drift_ms - 1.0)
    if not (0.0 <= a < 2.0 * h_bot and 0.0 <= b < 2.0 * h_bot and 0.0 <= s1 <= s0 < 2.0 * z_h):
        return None
    A = _slope(a, h_bot)
    B = _slope(b, h_bot)
    P = _slope(s0, z_h)
    Q = _slope(s1, z_h)
    U = z_h + h_bot
    u = math.hypot(1.0, A)
    v = math.hypot(1.0, B)
    factor = max(0.0, B - P) / (A + P)
    budget = v_max * (dur_s + pad_s) / (1.0 - v_max / C_WATER)
    lower = (U - b / 2.0 - factor * U) / (v + u * factor)
    med_rej = (lower - budget) * (v + u * factor) > EPS
    radial = (U - b / 2.0) / (B - Q) - U / (A + Q) if B > Q else math.inf
    both_rej = med_rej or (radial - budget > EPS)
    return med_rej, both_rej, max(0.0, radial), budget


def _t3794_at_height(row: dict, h_bot: float, stress: bool = False) -> dict:
    v_max, tol_ms, pad_s = (20.0, 0.50, 2.01) if stress else (10.0, 0.25, 0.01)
    z_h = float(row["z_h_m"])
    dur_s = float(row["dur_s"])
    dt_med = float(row["dt_med_ms"])
    dt_drift = float(row["dt_drift_ms"])
    d1, d2, e1, e2 = (_f(row, f"{k}_ipi_ms") for k in ("d1", "d2", "e1", "e2"))
    qd1, qd2, qe1, qe2 = (_f(row, f"{k}_q") or 0.0 for k in ("d1", "d2", "e1", "e2"))
    o1 = min(qd1, qe2) if (d1 is not None and e2 is not None) else -1.0
    o2 = min(qd2, qe1) if (d2 is not None and e1 is not None) else -1.0
    ld, le = (d1, e2) if o1 >= o2 else (d2, e1)
    if ld is None or le is None:
        return {"abstain": True, "median": False, "range": False, "full_union": False, "union_same_half": False}
    main = _pair_motion_limits(ld, le, z_h, h_bot, dur_s, dt_med, dt_drift, v_max, tol_ms, pad_s)
    if main is None:
        return {"abstain": True, "median": False, "range": False, "full_union": False, "union_same_half": False}
    med_rej, both_rej, _rad, budget = main
    same_sum = 0.0
    for li, qi, lj, qj in ((d1, qd1, e1, qe1), (d2, qd2, e2, qe2)):
        if li is not None and lj is not None and min(qi, qj) >= Q_PRIMARY:
            sh = _pair_motion_limits(li, lj, z_h, h_bot, dur_s, dt_med, dt_drift, v_max, tol_ms, pad_s)
            if sh is not None:
                same_sum += sh[2]
    full_union = both_rej or (same_sum > budget + EPS)

    # Standalone per-half bounds (D1 vs E1 over Half-1 dur/dt/drift; D2 vs E2 over Half-2 dur/dt/drift).
    # Any valid moving-bottom trajectory over [0, T] must also satisfy both half sub-intervals.
    half_excl = False
    for hk, li, qi, lj, qj in (("h1", d1, qd1, e1, qe1), ("h2", d2, qd2, e2, qe2)):
        hd = _f(row, f"{hk}_dur_s")
        hs = _f(row, f"{hk}_dt_med_ms")
        hw = _f(row, f"{hk}_dt_drift_ms")
        if hd is not None and hs is not None and hw is not None and li is not None and lj is not None and min(qi, qj) >= Q_PRIMARY:
            hb = _pair_motion_limits(li, lj, z_h, h_bot, hd, hs, hw, v_max, tol_ms, pad_s)
            if hb is not None and hb[1]:
                half_excl = True
    return {
        "abstain": False,
        "median": med_rej,
        "range": both_rej,
        "full_union": full_union,
        "union_same_half": full_union or half_excl,
    }


def _candidate_heights(row: dict) -> list[float]:
    src = row.get("h_bot_source", "metadata_json")
    if src == "phrb_dual_10_14.5m":
        return [10.0, 14.5]
    return [float(row["h_bot_m"])]


def _exact_seabed_e_lag(l_d_ms: float, dt_ms: float, z_h: float, h_bot: float) -> float | None:
    a = M_PER_MS * l_d_ms
    s = M_PER_MS * dt_ms
    if not (0.0 < a < 2.0 * h_bot and 0.0 < s < 2.0 * z_h):
        return None
    z = (2.0 * h_bot * (z_h + h_bot) / a - 0.5 * a + 0.5 * s) / (2.0 * z_h / s + 2.0 * h_bot / a)
    d = 2.0 * z_h * z / s - 0.5 * s
    if z <= 0.0 or z >= z_h or d <= abs(z_h - z):
        return None
    r2 = d * d - (z_h - z) ** 2
    if r2 < 0.0:
        return None
    e = math.sqrt(r2 + (z_h + z) ** 2)
    eb = math.sqrt(r2 + (z_h + 2.0 * h_bot + z) ** 2)
    return (eb - e) / M_PER_MS


def exact_seabed_e_interval(row: dict, l_d_ms: float) -> tuple[float, float] | None:
    z_h = _f(row, "z_h_m")
    dt_med = _f(row, "dt_med_ms")
    if z_h is None or z_h <= 0.0 or dt_med is None or dt_med <= 0.0:
        bs = _f(row, "bot_shift_pred_ms")
        return (l_d_ms + bs, l_d_ms + bs) if bs is not None else None
    hs_ends = _candidate_heights(row)
    h_lo, h_hi = min(hs_ends), max(hs_ends)
    hs = [h_lo] if h_hi <= h_lo else [h_lo + (h_hi - h_lo) * i / 16.0 for i in range(17)]
    vals = [v for h in hs if (v := _exact_seabed_e_lag(l_d_ms, dt_med, z_h, h)) is not None]
    return (min(vals), max(vals)) if vals else None


def _eff_date_week(row: dict) -> tuple[str, str]:
    b = row.get("block_utc", "")
    if b and b != "unknown" and len(b) >= 10:
        try:
            dt = datetime.strptime(b[:10], "%Y-%m-%d").replace(tzinfo=timezone.utc)
            iy, iw, _ = dt.isocalendar()
            return b[:10], f"{iy}-W{iw:02d}"
        except ValueError:
            pass
    return row["date_utc"], row["iso_week"]


def t3794_verdict(row: dict, h_bot_override: float | list[float] | None = None, stress: bool = False) -> dict:
    """Require T-3794 exclusion across ALL candidate mooring heights."""
    if isinstance(h_bot_override, list):
        heights = [float(h) for h in h_bot_override]
    elif h_bot_override is not None:
        heights = [float(h_bot_override)]
    else:
        heights = _candidate_heights(row)
    vs = [_t3794_at_height(row, h, stress=stress) for h in heights]
    return {
        "abstain": any(v["abstain"] for v in vs),
        "median": all(v["median"] for v in vs),
        "range": all(v["range"] for v in vs),
        "full_union": all(v["full_union"] for v in vs),
        "union_same_half": all(v["union_same_half"] for v in vs),
    }


def echo_outcome(row: dict, d1: float, d2: float) -> str:
    """Five mutually exclusive echo outcomes for a track already selected on direct path (D1, D2)."""
    e1, e2 = _f(row, "e1_ipi_ms"), _f(row, "e2_ipi_ms")
    qe1, qe2 = _f(row, "e1_q") or 0.0, _f(row, "e2_q") or 0.0
    c1 = e1 is not None and qe1 >= Q_PRIMARY and _non_edge([e1])
    c2 = e2 is not None and qe2 >= Q_PRIMARY and _non_edge([e2])
    if c1 and c2:
        all4 = [d1, d2, float(e1), float(e2)]
        if round(max(all4) - min(all4), 6) <= MATCH_TOL_MS:
            return "matched_4h"
    iv1 = exact_seabed_e_interval(row, d1)
    iv2 = exact_seabed_e_interval(row, d2)
    if c1 and iv1 is not None and round(abs(float(e1) - d1), 6) > MATCH_TOL_MS and round(iv1[0] - SEABED_SHIFT_TOL_MS, 6) <= float(e1) <= round(iv1[1] + SEABED_SHIFT_TOL_MS, 6):
        return "shifted_seabed"
    if c2 and iv2 is not None and round(abs(float(e2) - d2), 6) > MATCH_TOL_MS and round(iv2[0] - SEABED_SHIFT_TOL_MS, 6) <= float(e2) <= round(iv2[1] + SEABED_SHIFT_TOL_MS, 6):
        return "shifted_seabed"
    sh1, sh2 = _f(row, "e1_shift_d1_q") or 0.0, _f(row, "e2_shift_d2_q") or 0.0
    if iv1 is not None and round(iv1[1] - d1, 6) > SEABED_SHIFT_TOL_MS and sh1 >= Q_PRIMARY and (e1 is None or round(abs(float(e1) - d1), 6) > MATCH_TOL_MS):
        return "shifted_seabed"
    if iv2 is not None and round(iv2[1] - d2, 6) > SEABED_SHIFT_TOL_MS and sh2 >= Q_PRIMARY and (e2 is None or round(abs(float(e2) - d2), 6) > MATCH_TOL_MS):
        return "shifted_seabed"
    if c1 or c2:
        vals = [d1, d2] + ([float(e1)] if c1 else []) + ([float(e2)] if c2 else [])
        if round(max(vals) - min(vals), 6) > MATCH_TOL_MS:
            return "disagreed_other"
        return "partial_agree"
    return "echo_unclear"


def _row_ts(row: dict) -> float:
    b = row.get("block_utc", "")
    if b and b != "unknown":
        try:
            ts = datetime.strptime(b, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
            return ts + float(row.get("track_start_s") or 0.0)
        except ValueError:
            pass
    d = row.get("date_utc", "")
    ts = datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    return ts + float(row.get("track_start_s") or 0.0)


def encounter_stats(items: list[tuple[dict, str]]) -> tuple[int, float]:
    """Return (n_encounters, equal_encounter_match_rate) using 6 h gap per deployment."""
    if not items:
        return 0, 0.0
    by_dep: dict[str, list[tuple[float, str]]] = {}
    for r, out in items:
        by_dep.setdefault(r["deployment"], []).append((_row_ts(r), out))
    enc_rates: list[float] = []
    for lst in by_dep.values():
        lst.sort(key=lambda x: x[0])
        grp = [lst[0][1]]
        for i in range(1, len(lst)):
            if lst[i][0] - lst[i - 1][0] > ENC_GAP_S:
                enc_rates.append(sum(1 for o in grp if o == "matched_4h") / float(len(grp)))
                grp = []
            grp.append(lst[i][1])
        enc_rates.append(sum(1 for o in grp if o == "matched_4h") / float(len(grp)))
    return len(enc_rates), sum(enc_rates) / float(len(enc_rates))


def _sens_match(row: dict, prefix: str) -> bool:
    vals = [_f(row, f"{k}_{prefix}_ms") for k in ("d1", "d2", "e1", "e2")]
    qs = [_f(row, f"{k}_{prefix}_q") or 0.0 for k in ("d1", "d2", "e1", "e2")]
    if any(v is None for v in vals) or min(qs) < Q_PRIMARY:
        return False
    fvals = [float(v) for v in vals if v is not None]
    return _non_edge(fvals) and (round(max(fvals) - min(fvals), 6) <= MATCH_TOL_MS)


def summarize_group(rows: list[dict], low_only: bool) -> dict:
    cohort: list[tuple[dict, float, float, str]] = []
    for r in rows:
        d1, d2 = _f(r, "d1_ipi_ms"), _f(r, "d2_ipi_ms")
        qd1, qd2 = _f(r, "d1_q") or 0.0, _f(r, "d2_q") or 0.0
        if d1 is None or d2 is None or min(qd1, qd2) < Q_PRIMARY:
            continue
        if not _non_edge([d1, d2]) or round(abs(d1 - d2), 6) > MATCH_TOL_MS:
            continue
        if low_only and max(d1, d2) >= LOW_CUT_MS:
            continue
        if (not low_only) and max(d1, d2) < LOW_CUT_MS:
            continue
        cohort.append((r, d1, d2, echo_outcome(r, d1, d2)))

    n_dir = len(cohort)
    oc = Counter(out for _, _, _, out in cohort)
    matched = [(r, d1, d2) for r, d1, d2, out in cohort if out == "matched_4h"]
    e_clear = [(r, d1, d2, out) for r, d1, d2, out in cohort if out not in ("echo_unclear", "partial_agree")]
    n_matched = len(matched)
    n_e_clear = len(e_clear)
    rate_e = (n_matched / float(n_e_clear)) if n_e_clear else 0.0
    rate_all = (n_matched / float(n_dir)) if n_dir else 0.0
    n_enc, eq_enc_rate = encounter_stats([(r, o) for r, _, _, o in e_clear])

    t_nom = [t3794_verdict(r, stress=False) for r, _, _ in matched]
    t_h10 = [t3794_verdict(r, h_bot_override=10.0, stress=False) for r, _, _ in matched]
    t_h14 = [t3794_verdict(r, h_bot_override=14.5, stress=False) for r, _, _ in matched]
    t_h20 = [t3794_verdict(r, h_bot_override=20.0, stress=False) for r, _, _ in matched]
    t_d1020 = [t3794_verdict(r, h_bot_override=[10.0, 20.0], stress=False) for r, _, _ in matched]
    t_str = [t3794_verdict(r, stress=True) for r, _, _ in matched]

    p2_ok = sum(
        1 for r, _, _ in matched
        if max(_f(r, "d1_p2_ratio") or 0.0, _f(r, "d2_p2_ratio") or 0.0) >= 2.0
        and max(_f(r, "e1_p2_ratio") or 0.0, _f(r, "e2_p2_ratio") or 0.0) >= 2.0
    )
    tested_4h_matched = sum(
        1 for r, _, _ in matched
        if min(int(float(r.get(f"noise_{k}_n") or 0)) for k in ("d1", "d2", "e1", "e2")) >= MIN_CUTS
    )

    def loo_range(key: str) -> list[float] | None:
        key_fn = (lambda r: _eff_date_week(r)[0]) if key == "date_utc" else (lambda r: r[key])
        groups = sorted({key_fn(r) for r, _, _, _ in e_clear})
        if len(groups) < 2:
            return None
        rates = []
        for g in groups:
            sub = [x for x in e_clear if key_fn(x[0]) != g]
            if sub:
                rates.append(sum(1 for x in sub if x[3] == "matched_4h") / float(len(sub)))
        return [round(min(rates), 4), round(max(rates), 4)]

    decoy_n = 0
    decoy_hit = 0
    e_pool = []
    for r, d1, d2, _out in cohort:
        e1, e2 = _f(r, "e1_ipi_ms"), _f(r, "e2_ipi_ms")
        qe1, qe2 = _f(r, "e1_q") or 0.0, _f(r, "e2_q") or 0.0
        if e1 is not None and e2 is not None and min(qe1, qe2) >= Q_PRIMARY and _non_edge([e1, e2]):
            e_pool.append((_eff_date_week(r)[1], d1, d2, e1, e2))
    for w1, d1, d2, _, _ in e_pool:
        for w2, _, _, e1, e2 in e_pool:
            if w1 == w2:
                continue
            decoy_n += 1
            if round(max(d1, d2, e1, e2) - min(d1, d2, e1, e2), 6) <= MATCH_TOL_MS:
                decoy_hit += 1
    decoy_rate = (decoy_hit / float(decoy_n)) if decoy_n else 0.0

    perm_p: float | None = None
    if len(e_pool) >= 4 and len({x[0] for x in e_pool}) >= 2 and n_e_clear > 0:
        rng = random.Random(PERM_SEED)
        ge = 0
        idxs = list(range(len(e_pool)))
        for _ in range(PERM_DRAWS):
            perm = idxs[:]
            rng.shuffle(perm)
            dh = 0
            for i, j in enumerate(perm):
                comb = (e_pool[i][1], e_pool[i][2], e_pool[j][3], e_pool[j][4])
                if round(max(comb) - min(comb), 6) <= MATCH_TOL_MS:
                    dh += 1
            if dh / float(len(e_pool)) >= rate_e - 1e-12:
                ge += 1
        perm_p = round((1 + ge) / float(1 + PERM_DRAWS), 6)

    c2_n = 0
    c2_hit = 0
    for r in rows:
        offers = []
        for dk, ek in (("d1", "e2"), ("d2", "e1")):
            dv, ev = _f(r, f"{dk}_ipi_ms"), _f(r, f"{ek}_ipi_ms")
            dq, eq = _f(r, f"{dk}_q") or 0.0, _f(r, f"{ek}_q") or 0.0
            if dv is not None and ev is not None:
                offers.append((min(dq, eq), dv, ev))
        if not offers:
            continue
        qb, dv, ev = max(offers, key=lambda x: x[0])
        if qb < Q_PRIMARY or not _non_edge([dv, ev]):
            continue
        if (low_only and max(dv, ev) >= LOW_CUT_MS) or ((not low_only) and max(dv, ev) < LOW_CUT_MS):
            continue
        c2_n += 1
        if round(abs(dv - ev), 6) <= MATCH_TOL_MS:
            c2_hit += 1

    e_rows = [r for r, _, _, _ in e_clear]
    by_dep = {
        dep: {
            "n_e_clear": sum(1 for r, _, _, _ in e_clear if r["deployment"] == dep),
            "matched_4h": sum(1 for r, _, _, o in e_clear if r["deployment"] == dep and o == "matched_4h"),
            "shifted_seabed": sum(1 for r, _, _, o in e_clear if r["deployment"] == dep and o == "shifted_seabed"),
            "n_dates": len({_eff_date_week(r)[0] for r, _, _, _ in e_clear if r["deployment"] == dep}),
        }
        for dep in sorted({r["deployment"] for r in e_rows})
    }
    return {
        "n_direct_cohort": n_dir,
        "n_e_clear": n_e_clear,
        "matched_4h": n_matched,
        "shifted_seabed": oc["shifted_seabed"],
        "disagreed_other": oc["disagreed_other"],
        "partial_agree": oc["partial_agree"],
        "echo_unclear": oc["echo_unclear"],
        "rate_among_e_clear": round(rate_e, 6),
        "equal_encounter_rate": round(eq_enc_rate, 6),
        "rate_among_all_direct": round(rate_all, 6),
        "n_encounters": n_enc,
        "n_dates": len({_eff_date_week(r)[0] for r in e_rows}),
        "n_weeks": len({_eff_date_week(r)[1] for r in e_rows}),
        "n_deployments": len({r["deployment"] for r in e_rows}),
        "by_deployment": by_dep,
        "loo_date": loo_range("date_utc"),
        "loo_deployment": loo_range("deployment"),
        "decoy_hit": decoy_hit,
        "decoy_n": decoy_n,
        "decoy_rate": round(decoy_rate, 6),
        "excess_pp": round((rate_e - decoy_rate) * 100.0, 2) if n_e_clear and decoy_n else None,
        "perm_p": perm_p,
        "t3794_nom_median_excl": sum(1 for x in t_nom if x["median"]),
        "t3794_nom_range_excl": sum(1 for x in t_nom if x["range"]),
        "t3794_full_union_excl": sum(1 for x in t_nom if x["full_union"]),
        "t3794_nom_union_excl": sum(1 for x in t_nom if x["union_same_half"]),
        "t3794_nom_abstain": sum(1 for x in t_nom if x["abstain"]),
        "t3794_h10_union_excl": sum(1 for x in t_h10 if x["union_same_half"]),
        "t3794_h14_5_union_excl": sum(1 for x in t_h14 if x["union_same_half"]),
        "t3794_h20_union_excl": sum(1 for x in t_h20 if x["union_same_half"]),
        "t3794_dual_10_20_union_excl": sum(1 for x in t_d1020 if x["union_same_half"]),
        "t3794_stress_union_excl": sum(1 for x in t_str if x["union_same_half"]),
        "p2_both_ge2": p2_ok,
        "tested_4h_matched": tested_4h_matched,
        "alt_match_4h": sum(1 for r, _, _ in matched if _sens_match(r, "alt")),
        "s9_match_4h": sum(1 for r, _, _ in matched if _sens_match(r, "s9")),
        "compat_2h_clear": c2_n,
        "compat_2h_match": c2_hit,
    }


def noise_control_summary(rows: list[dict]) -> dict:
    tested_4h = clear_4h = match_4h = low_match_4h = 0
    for r in rows:
        ns = [int(float(r.get(f"noise_{k}_n") or 0)) for k in ("d1", "d2", "e1", "e2")]
        if min(ns) >= MIN_CUTS:
            tested_4h += 1
        vals = [_f(r, f"noise_{k}_ms") for k in ("d1", "d2", "e1", "e2")]
        qs = [_f(r, f"noise_{k}_q") or 0.0 for k in ("d1", "d2", "e1", "e2")]
        if any(v is None for v in vals) or min(qs) < Q_PRIMARY:
            continue
        fvals = [float(v) for v in vals if v is not None]
        if not _non_edge(fvals):
            continue
        clear_4h += 1
        if round(max(fvals) - min(fvals), 6) <= MATCH_TOL_MS:
            match_4h += 1
            if max(fvals) < LOW_CUT_MS:
                low_match_4h += 1
    return {"tested_4h": tested_4h, "clear_4h": clear_4h, "match_4h": match_4h, "low_match_4h": low_match_4h}


def direct_only_audit(rows: list[dict]) -> dict:
    pairs = echo_clear = echo_agrees = echo_shifted = 0
    for r in rows:
        d1, d2 = _f(r, "d1_ipi_ms"), _f(r, "d2_ipi_ms")
        qd1, qd2 = _f(r, "d1_q") or 0.0, _f(r, "d2_q") or 0.0
        if d1 is None or d2 is None or min(qd1, qd2) < Q_DIRECT_AUDIT:
            continue
        if max(d1, d2) >= LOW_CUT_MS or not _non_edge([d1, d2]) or round(abs(d1 - d2), 6) > MATCH_TOL_MS:
            continue
        pairs += 1
        d_mid = 0.5 * (d1 + d2)
        iv = exact_seabed_e_interval(r, d_mid)
        clr = [(float(v), _f(r, f"{k}_q") or 0.0) for k in ("e1", "e2") if (v := _f(r, f"{k}_ipi_ms")) is not None and (_f(r, f"{k}_q") or 0.0) >= Q_DIRECT_AUDIT]
        if clr:
            echo_clear += 1
            if any(round(abs(v - d_mid), 6) <= MATCH_TOL_MS for v, _ in clr):
                echo_agrees += 1
            elif iv is not None and any(round(iv[0] - SEABED_SHIFT_TOL_MS, 6) <= v <= round(iv[1] + SEABED_SHIFT_TOL_MS, 6) for v, _ in clr):
                echo_shifted += 1
    return {"direct_low_pairs": pairs, "with_clear_echo": echo_clear, "echo_agrees": echo_agrees, "echo_shifted": echo_shifted}


def decide_verdict(stats: dict, noise: dict, stage_b_failed_closed: bool = False) -> str:
    if stage_b_failed_closed:
        return "FAILED_CLOSED"
    n = stats["n_e_clear"]
    m = stats["matched_4h"]
    if n < 10 or stats["n_dates"] < 4 or stats["n_encounters"] < 4:
        return "UNDERPOWERED"
    rate = stats["rate_among_e_clear"]
    # Direct refutation ONLY (rate < 50% or stationary seabed shifts outnumber matches).
    # Insufficient T-3794 geometric exclusion is inconclusive (UNDECIDED), never REFUTED.
    if rate < 0.50 or stats["shifted_seabed"] > m:
        return "REFUTED"
    t_frac = (stats["t3794_nom_union_excl"] / float(m)) if m > 0 else 0.0
    noise_ok = (
        stats["tested_4h_matched"] >= max(1, m // 2)
        and noise["low_match_4h"] == 0
        and (noise["clear_4h"] == 0 or noise["match_4h"] / float(noise["clear_4h"]) <= 0.05)
    )
    decoy_ok = stats["decoy_n"] > 0 and stats["excess_pp"] is not None and stats["excess_pp"] >= 25.0 and stats["perm_p"] is not None and stats["perm_p"] <= 0.01
    if (
        stats["n_deployments"] >= 2
        and rate >= 0.75
        and stats["equal_encounter_rate"] >= 0.75
        and decoy_ok
        and stats["shifted_seabed"] == 0
        and m > 0
        and t_frac >= 0.75
        and noise_ok
    ):
        return "CONFIRMED"
    return "UNDECIDED"


BLOCKED_DATES_SHA256 = "fbf8a2d6e73426a2bdd5450f0805c2b49f23f53497d800b9c9a3ca53ca57c470"


def load_blocked_dates(path: pathlib.Path, verify_sha256: bool = True) -> dict[str, set[str]]:
    if not path.is_file():
        raise FileNotFoundError(f"Missing frozen blocked_dates manifest: {path}")
    if verify_sha256:
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        if got != BLOCKED_DATES_SHA256:
            raise ValueError(f"blocked_dates.tsv SHA-256 mismatch: got {got}, expected {BLOCKED_DATES_SHA256}")
    blocked: dict[str, set[str]] = {}
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if not reader.fieldnames or not {"deployment", "date_utc"}.issubset(set(reader.fieldnames)):
            raise ValueError(f"Invalid blocked_dates header in {path}: {reader.fieldnames}")
        for row in reader:
            dep = row.get("deployment", "").strip()
            ds = row.get("date_utc", "").strip()
            if dep and ds:
                blocked.setdefault(dep, set()).add(ds)
    if not blocked:
        raise ValueError(f"Empty blocked_dates manifest: {path}")
    return blocked


def score_files(
    tracks_path: pathlib.Path,
    proc_path: pathlib.Path | None = None,
    blocked_path: pathlib.Path | None = None,
) -> dict:
    with tracks_path.open(encoding="utf-8", newline="") as f:
        raw_tracks = list(csv.DictReader(f, delimiter="\t"))
    blk_p = blocked_path if blocked_path is not None else (pathlib.Path(__file__).resolve().parent / "blocked_dates.tsv")
    blocked = load_blocked_dates(blk_p, verify_sha256=(blocked_path is None))
    tracks = []
    n_excl_blk = 0
    for r in raw_tracks:
        if r["stratum"] in ("A", "B"):
            bdate, _ = _eff_date_week(r)
            if bdate in blocked.get(r["deployment"], set()):
                n_excl_blk += 1
                continue
        tracks.append(r)

    n_proc = 0
    n_b_err = 0
    stage_b_failed = False
    if proc_path is not None:
        if not proc_path.is_file():
            raise FileNotFoundError(f"Missing processed file: {proc_path}")
        with proc_path.open(encoding="utf-8", newline="") as f:
            proc_rows = list(csv.DictReader(f, delimiter="\t"))
        n_proc = len(proc_rows)
        n_b_err = sum(1 for r in proc_rows if r.get("error"))
        proc_keys = [(r.get("stratum", ""), r.get("deployment", ""), r.get("file_name", "")) for r in proc_rows]
        sum_tracks = sum(int(r.get("n_tracks") or 0) for r in proc_rows)
        stage_b_failed = (
            n_proc == 0
            or (n_b_err / float(n_proc) > STAGE_B_MAX_ERR_FRAC)
            or len(set(proc_keys)) != n_proc
            or sum_tracks != len(raw_tracks)
        )
        screen_p = proc_path.parent / "screen.tsv"
        if not stage_b_failed and screen_p.is_file():
            with screen_p.open(encoding="utf-8", newline="") as f:
                srows = list(csv.DictReader(f, delimiter="\t"))
            s_err = sum(1 for r in srows if r.get("screen_err"))
            if not srows or (s_err / float(len(srows)) > STAGE_B_MAX_ERR_FRAC):
                stage_b_failed = True
            else:
                hits_set = {
                    (r.get("stratum", ""), r.get("deployment", ""), r.get("file_name", ""))
                    for r in srows
                    if not r.get("screen_err") and int(r.get("screen_pass") or 0) == 1
                }
                if not set(proc_keys).issubset(hits_set):
                    stage_b_failed = True
                for st in ("A", "B"):
                    dep_hits = Counter(dep for s, dep, _ in hits_set if s == st)
                    exp_n = min(90, sum(min(30, c) for c in dep_hits.values()))
                    got_n = sum(1 for s, _, _ in proc_keys if s == st)
                    if got_n != exp_n:
                        stage_b_failed = True

    out_classes = {f"{s}:{c}": n for (s, c), n in sorted(Counter((r["stratum"], r["track_class"]) for r in tracks).items())}
    sa_fm = [r for r in tracks if r["stratum"] == "A" and r["track_class"] in ("foraging", "mixed")]
    sab_fm = [r for r in tracks if r["stratum"] in ("A", "B") and r["track_class"] in ("foraging", "mixed")]
    sab_for = [r for r in tracks if r["stratum"] in ("A", "B") and r["track_class"] == "foraging"]
    sab_mix = [r for r in tracks if r["stratum"] in ("A", "B") and r["track_class"] == "mixed"]
    sab_all = [r for r in tracks if r["stratum"] in ("A", "B")]

    a_low = summarize_group(sa_fm, True)
    ab_low = summarize_group(sab_fm, True)
    noise_a = noise_control_summary(sa_fm)
    noise_ab = noise_control_summary(sab_fm)
    return {
        "n_tracks_total": len(tracks),
        "n_tracks_raw": len(raw_tracks),
        "n_excluded_block_utc_overlap": n_excl_blk,
        "n_processed_files": n_proc,
        "processed_checked": proc_path is not None,
        "n_stage_b_errors": n_b_err,
        "stage_b_failed_closed": stage_b_failed,
        "class_counts": out_classes,
        "stratum_a_fm_low": a_low,
        "stratum_a_fm_high": summarize_group(sa_fm, False),
        "stratum_a_verdict": decide_verdict(a_low, noise_a, stage_b_failed),
        "stratum_ab_fm_low": ab_low,
        "stratum_ab_fm_high": summarize_group(sab_fm, False),
        "stratum_ab_verdict": decide_verdict(ab_low, noise_ab, stage_b_failed),
        "stratum_ab_fm_low_long120": summarize_group([r for r in sab_fm if (_f(r, "dur_s") or 0.0) >= 120.0], True),
        "stratum_ab_fm_low_long180": summarize_group([r for r in sab_fm if (_f(r, "dur_s") or 0.0) >= 180.0], True),
        "stratum_ab_fm_low_npairs80": summarize_group([r for r in sab_fm if int(float(r.get("n_pairs") or 0)) >= 80], True),
        "stratum_ab_fm_low_no_ladd": summarize_group([r for r in sab_fm if r["deployment"] != "ladd_d_03"], True),
        "stratum_ab_fm_low_signflip": summarize_group([r for r in sab_fm if int(float(r.get("dsnr_sign_flip") or 0)) == 1], True),
        "stratum_ab_foraging_low": summarize_group(sab_for, True),
        "stratum_ab_mixed_low": summarize_group(sab_mix, True),
        "stratum_ab_all_low": summarize_group(sab_all, True),
        "noise_a_fm": noise_a,
        "noise_ab_fm": noise_ab,
        "direct_only_ab": direct_only_audit(sab_fm),
    }


def main() -> int:
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage: score.py <tracks.tsv> [processed.tsv]")
    tracks_p = pathlib.Path(sys.argv[1])
    proc_p = pathlib.Path(sys.argv[2]) if len(sys.argv) == 3 else None
    res = score_files(tracks_p, proc_p)
    print(json.dumps(res, indent=2, sort_keys=True))
    return 1 if res["stage_b_failed_closed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
