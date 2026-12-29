#!/usr/bin/env python3
"""
Pre-registered scorer for coda-tempo-slope-following.
Tests whether another sperm whale's scale-invariant directional tempo-contour
slope S(O) predicts a listener whale's next-coda slope change dS = S(T) - S(P)
beyond the listener's own prior slope S(P) on S01 (LODO) with frozen transfer
to S05.
"""

import csv
import hashlib
import json
import math
import os
import random
import re
import sys

DATA_DIR = os.environ.get("W2H_DATA_DIR", "/tmp/w2h_data")
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

EXPECTED_SHA = {
    "sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def tempo_slope(icis):
    """OLS slope of ln(ICI_k) on normalized position x_k = (k-1)/(m-1) in [0, 1]."""
    m = len(icis)
    if m < 3:
        return None
    ys = [math.log(v) for v in icis]
    num = 0.0
    den = 0.0
    for k in range(m):
        dx = (k / (m - 1)) - 0.5
        num += dx * ys[k]
        den += dx * dx
    return num / den


def date_key_s01(rec):
    m = re.match(r"^(sw\d{3})", rec)
    if m:
        return m.group(1)
    return rec.split("_")[0]


def load_codas(path, seg_col, spk_col, time_col, ici_prefix, max_ici, group_fn):
    codas_by_seg = {}
    stats = {
        "total_rows": 0,
        "dropped_invalid": 0,
        "codas_m_ge_3": 0,
        "codas_m_lt_3": 0,
    }
    with open(path, newline="", errors="replace") as f:
        reader = csv.DictReader(f)
        ici_cols = [f"{ici_prefix}{k}" for k in range(1, max_ici + 1) if f"{ici_prefix}{k}" in reader.fieldnames]
        for idx, row in enumerate(reader):
            stats["total_rows"] += 1
            seg = (row.get(seg_col) or "").strip()
            spk = (row.get(spk_col) or "").strip()
            t_raw = (row.get(time_col) or "").strip()
            if not seg or not spk or not t_raw:
                stats["dropped_invalid"] += 1
                continue
            try:
                t_start = float(t_raw)
                if not math.isfinite(t_start):
                    stats["dropped_invalid"] += 1
                    continue
            except ValueError:
                stats["dropped_invalid"] += 1
                continue
            icis = []
            for col in ici_cols:
                v_raw = (row.get(col) or "").strip()
                if not v_raw:
                    continue
                try:
                    v = float(v_raw)
                    if math.isfinite(v) and v > 0.0:
                        icis.append(v)
                except ValueError:
                    continue
            m = len(icis)
            dur = sum(icis)
            slope = tempo_slope(icis)
            if m >= 3:
                stats["codas_m_ge_3"] += 1
            else:
                stats["codas_m_lt_3"] += 1
            rec = {
                "row_idx": idx,
                "seg": seg,
                "group": group_fn(seg),
                "spk": spk,
                "t_start": t_start,
                "t_end": t_start + dur,
                "dur": dur,
                "m": m,
                "n_clicks": m + 1,
                "slope": slope,
            }
            codas_by_seg.setdefault(seg, []).append(rec)

    for seg in codas_by_seg:
        codas_by_seg[seg].sort(key=lambda r: (r["t_start"], r["row_idx"]))
    return codas_by_seg, stats


def extract_events(codas_by_seg):
    events = []
    excl = {
        "target_m_lt_3": 0,
        "no_prior_same_spk": 0,
        "prior_m_lt_3": 0,
        "prior_gap_out_of_range": 0,
        "no_intervening_other": 0,
        "other_m_lt_3": 0,
        "qualifying": 0,
    }
    for seg in sorted(codas_by_seg.keys()):
        rows = codas_by_seg[seg]
        last_by_spk = {}
        n_rows = len(rows)
        for i, T in enumerate(rows):
            spk_B = T["spk"]
            P = last_by_spk.get(spk_B)
            last_by_spk[spk_B] = T

            if T["m"] < 3:
                excl["target_m_lt_3"] += 1
                continue
            if P is None:
                excl["no_prior_same_spk"] += 1
                continue
            if P["m"] < 3:
                excl["prior_m_lt_3"] += 1
                continue
            gap_PT = T["t_start"] - P["t_end"]
            if not (0.0 < gap_PT <= 30.0):
                excl["prior_gap_out_of_range"] += 1
                continue

            # Find most recent completed other-whale coda O with
            # P.t_start < O.t_start and O.t_end < T.t_start and T.t_start - O.t_end <= 10.0
            O_best = None
            for j in range(i - 1, -1, -1):
                cand = rows[j]
                if cand["t_start"] <= P["t_start"]:
                    break
                if cand["spk"] == spk_B:
                    continue
                if cand["t_end"] < T["t_start"]:
                    gap_OT = T["t_start"] - cand["t_end"]
                    if gap_OT <= 10.0:
                        if O_best is None or cand["t_end"] > O_best["t_end"] or (
                            cand["t_end"] == O_best["t_end"] and cand["row_idx"] > O_best["row_idx"]
                        ):
                            O_best = cand

            if O_best is None:
                excl["no_intervening_other"] += 1
                continue
            if O_best["m"] < 3:
                excl["other_m_lt_3"] += 1
                continue

            # Unheard future mirror: first other-whale coda strictly after T.t_end within 10.0 s with m >= 3
            O_fut = None
            for j in range(i + 1, n_rows):
                cand = rows[j]
                if cand["t_start"] > T["t_end"] + 10.0:
                    break
                if cand["spk"] == spk_B:
                    continue
                if cand["t_start"] > T["t_end"]:
                    if cand["m"] >= 3:
                        O_fut = cand
                        break

            excl["qualifying"] += 1
            events.append({
                "seg": seg,
                "group": T["group"],
                "spk_B": spk_B,
                "spk_A": O_best["spk"],
                "t_T": T["t_start"],
                "gap_PT": gap_PT,
                "gap_OT": T["t_start"] - O_best["t_end"],
                "n_P": P["n_clicks"],
                "n_O": O_best["n_clicks"],
                "n_T": T["n_clicks"],
                "S_P": P["slope"],
                "S_O": O_best["slope"],
                "S_T": T["slope"],
                "dS": T["slope"] - P["slope"],
                "S_Ofut": O_fut["slope"] if O_fut is not None else None,
            })
    return events, excl


def fit_ols_2(x1, y):
    """OLS for y = b0 + b1*x1."""
    n = len(y)
    mx = sum(x1) / n
    my = sum(y) / n
    sxx = sum((a - mx) * (a - mx) for a in x1)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x1, y))
    b1 = sxy / sxx if sxx > 1e-15 else 0.0
    b0 = my - b1 * mx
    return b0, b1


def fit_ols_3(x1, x2, y):
    """OLS for y = b0 + b1*x1 + b2*x2 via exact 3x3 normal equations."""
    n = float(len(y))
    s1 = sum(x1)
    s2 = sum(x2)
    sy = sum(y)
    s11 = sum(a * a for a in x1)
    s22 = sum(a * a for a in x2)
    s12 = sum(a * b for a, b in zip(x1, x2))
    s1y = sum(a * b for a, b in zip(x1, y))
    s2y = sum(a * b for a, b in zip(x2, y))
    A = [
        [n, s1, s2, sy],
        [s1, s11, s12, s1y],
        [s2, s12, s22, s2y],
    ]
    # Gaussian elimination with partial pivoting
    for col in range(3):
        piv = max(range(col, 3), key=lambda r: abs(A[r][col]))
        A[col], A[piv] = A[piv], A[col]
        div = A[col][col]
        if abs(div) < 1e-15:
            return 0.0, 0.0, 0.0
        for c in range(col, 4):
            A[col][c] /= div
        for r in range(3):
            if r != col:
                f = A[r][col]
                for c in range(col, 4):
                    A[r][c] -= f * A[col][c]
    return A[0][3], A[1][3], A[2][3]


def lodo_score(events, o_key="S_O"):
    groups = sorted(set(e["group"] for e in events))
    by_g = {g: [e for e in events if e["group"] == g] for g in groups}
    se0_all = []
    se1_all = []
    per_group = {}
    for g in groups:
        test = by_g[g]
        train = [e for gg in groups if gg != g for e in by_g[gg]]
        tr_sp = [e["S_P"] for e in train]
        tr_so = [e[o_key] for e in train]
        tr_y = [e["dS"] for e in train]
        a0, g0 = fit_ols_2(tr_sp, tr_y)
        a1, g1, b1 = fit_ols_3(tr_sp, tr_so, tr_y)
        se0 = [(e["dS"] - (a0 + g0 * e["S_P"])) ** 2 for e in test]
        se1 = [(e["dS"] - (a1 + g1 * e["S_P"] + b1 * e[o_key])) ** 2 for e in test]
        m0 = sum(se0) / len(se0)
        m1 = sum(se1) / len(se1)
        per_group[g] = {
            "n": len(test),
            "mse0": m0,
            "mse1": m1,
            "delta_mse": m0 - m1,
            "gain_pct": 100.0 * (m0 - m1) / m0 if m0 > 0 else 0.0,
            "beta_O_train": b1,
        }
        se0_all.extend(se0)
        se1_all.extend(se1)
    mse0 = sum(se0_all) / len(se0_all)
    mse1 = sum(se1_all) / len(se1_all)
    dmse = mse0 - mse1
    gain_pct = 100.0 * dmse / mse0 if mse0 > 0 else 0.0
    pos_groups = sum(1 for g in groups if per_group[g]["delta_mse"] > 0.0)
    return {
        "n_events": len(events),
        "n_groups": len(groups),
        "mse0": mse0,
        "mse1": mse1,
        "delta_mse": dmse,
        "gain_pct": gain_pct,
        "pos_groups": pos_groups,
        "pos_group_frac": pos_groups / len(groups),
        "per_group": per_group,
    }


def within_group_shuffle_null(events, obs_dmse, n_perm=1000, seed=20261229):
    rng = random.Random(seed)
    groups = sorted(set(e["group"] for e in events))
    by_g_idx = {g: [i for i, e in enumerate(events) if e["group"] == g] for g in groups}
    base_so = [e["S_O"] for e in events]
    ge_count = 0
    null_dmses = []
    work = [dict(e) for e in events]
    for _ in range(n_perm):
        for g in groups:
            idxs = by_g_idx[g]
            vals = [base_so[i] for i in idxs]
            rng.shuffle(vals)
            for idx, v in zip(idxs, vals):
                work[idx]["S_O"] = v
        res = lodo_score(work)
        dm = res["delta_mse"]
        null_dmses.append(dm)
        if dm >= obs_dmse:
            ge_count += 1
    p_val = (1 + ge_count) / (n_perm + 1)
    mean_null = sum(null_dmses) / len(null_dmses)
    return {"n_perm": n_perm, "ge_count": ge_count, "p": p_val, "mean_null_dmse": mean_null}


def within_group_rotation_null(events, obs_dmse, n_perm=1000, seed=20261230):
    rng = random.Random(seed)
    groups = sorted(set(e["group"] for e in events))
    by_g_idx = {g: [i for i, e in enumerate(events) if e["group"] == g] for g in groups}
    base_so = [e["S_O"] for e in events]
    ge_count = 0
    null_dmses = []
    work = [dict(e) for e in events]
    for _ in range(n_perm):
        for g in groups:
            idxs = by_g_idx[g]
            m = len(idxs)
            shift = rng.randint(1, m - 1) if m > 1 else 0
            vals = [base_so[i] for i in idxs]
            rot = vals[shift:] + vals[:shift]
            for idx, v in zip(idxs, rot):
                work[idx]["S_O"] = v
        res = lodo_score(work)
        dm = res["delta_mse"]
        null_dmses.append(dm)
        if dm >= obs_dmse:
            ge_count += 1
    p_val = (1 + ge_count) / (n_perm + 1)
    mean_null = sum(null_dmses) / len(null_dmses)
    return {"n_perm": n_perm, "ge_count": ge_count, "p": p_val, "mean_null_dmse": mean_null}


def frozen_transfer_score(events, m0_params, m1_params, n_perm=1000, seed=20261232):
    a0, g0 = m0_params
    a1, g1, b1 = m1_params
    groups = sorted(set(e["group"] for e in events))
    by_g = {g: [e for e in events if e["group"] == g] for g in groups}
    se0_all = []
    se1_all = []
    per_group = {}
    for g in groups:
        sub = by_g[g]
        se0 = [(e["dS"] - (a0 + g0 * e["S_P"])) ** 2 for e in sub]
        se1 = [(e["dS"] - (a1 + g1 * e["S_P"] + b1 * e["S_O"])) ** 2 for e in sub]
        m0 = sum(se0) / len(se0)
        m1 = sum(se1) / len(se1)
        per_group[g] = {
            "n": len(sub),
            "mse0": m0,
            "mse1": m1,
            "delta_mse": m0 - m1,
            "gain_pct": 100.0 * (m0 - m1) / m0 if m0 > 0 else 0.0,
        }
        se0_all.extend(se0)
        se1_all.extend(se1)
    mse0 = sum(se0_all) / len(se0_all)
    mse1 = sum(se1_all) / len(se1_all)
    dmse = mse0 - mse1
    gain_pct = 100.0 * dmse / mse0 if mse0 > 0 else 0.0
    pos_g = sum(1 for g in groups if per_group[g]["delta_mse"] > 0.0)

    # Within-recording shuffle of S_O with frozen weights
    rng = random.Random(seed)
    ge = 0
    for _ in range(n_perm):
        se1_p = 0.0
        for g in groups:
            sub = by_g[g]
            sos = [e["S_O"] for e in sub]
            rng.shuffle(sos)
            for e, so in zip(sub, sos):
                se1_p += (e["dS"] - (a1 + g1 * e["S_P"] + b1 * so)) ** 2
        dm_p = mse0 - (se1_p / len(events))
        if dm_p >= dmse:
            ge += 1
    p_shuf = (1 + ge) / (n_perm + 1)
    return {
        "n_events": len(events),
        "n_groups": len(groups),
        "mse0": mse0,
        "mse1": mse1,
        "delta_mse": dmse,
        "gain_pct": gain_pct,
        "pos_groups": pos_g,
        "pos_group_frac": pos_g / len(groups),
        "shuffle_p": p_shuf,
        "shuffle_ge": ge,
        "per_group": per_group,
    }


def planted_power_sim(events, k_levels=(0.0, 0.10, 0.20, 0.30, 0.40, 0.50), n_draws=500, seed=20261231):
    rng = random.Random(seed)
    sp_all = [e["S_P"] for e in events]
    st_all = [e["S_T"] for e in events]
    a0, g0 = fit_ols_2(sp_all, st_all)
    # Within-date M0 residuals
    groups = sorted(set(e["group"] for e in events))
    resid_by_g = {
        g: [e["S_T"] - (a0 + g0 * e["S_P"]) for e in events if e["group"] == g]
        for g in groups
    }

    def run_for_subset(sub_events, ks):
        out = {}
        sub_groups = sorted(set(e["group"] for e in sub_events))
        for k in ks:
            hits = 0
            gains = []
            for _ in range(n_draws):
                syn = []
                for e in sub_events:
                    eps = rng.choice(resid_by_g[e["group"]])
                    mu0 = a0 + g0 * e["S_P"]
                    st_syn = (1.0 - k) * mu0 + k * e["S_O"] + eps
                    syn.append({
                        "group": e["group"],
                        "S_P": e["S_P"],
                        "S_O": e["S_O"],
                        "dS": st_syn - e["S_P"],
                    })
                res = lodo_score(syn)
                # Full-data beta_O check
                _, _, b_full = fit_ols_3(
                    [x["S_P"] for x in syn],
                    [x["S_O"] for x in syn],
                    [x["dS"] for x in syn],
                )
                gains.append(res["gain_pct"])
                if res["gain_pct"] >= 1.0 and b_full > 0.0 and res["pos_group_frac"] >= 0.60:
                    hits += 1
            out[str(k)] = {
                "k": k,
                "n_draws": n_draws,
                "hits": hits,
                "power": hits / n_draws,
                "mean_gain_pct": sum(gains) / n_draws,
                "n_groups": len(sub_groups),
            }
        return out

    main_pow = run_for_subset(events, k_levels)
    # LLDO power at k=0.30
    counts = {g: sum(1 for e in events if e["group"] == g) for g in groups}
    largest_g = max(groups, key=lambda g: (counts[g], g))
    lldo_events = [e for e in events if e["group"] != largest_g]
    lldo_pow = run_for_subset(lldo_events, (0.30,))
    return {"main": main_pow, "lldo_k030": lldo_pow["0.3"], "largest_group": largest_g}


def main():
    # 1. Verify SHA-256
    s01_path = os.path.join(DATA_DIR, "sperm-whale-dialogues.csv")
    s05_path = os.path.join(DATA_DIR, "Haifa_annotations.csv")
    sha_s01 = sha256_file(s01_path)
    sha_s05 = sha256_file(s05_path)
    assert sha_s01 == EXPECTED_SHA["sperm-whale-dialogues.csv"], f"S01 SHA mismatch: {sha_s01}"
    assert sha_s05 == EXPECTED_SHA["Haifa_annotations.csv"], f"S05 SHA mismatch: {sha_s05}"

    # 2. Load & extract S01
    s01_codas, s01_load_stats = load_codas(
        s01_path, "REC", "Whale", "TsTo", "ICI", 28, date_key_s01
    )
    s01_raw_events, s01_excl = extract_events(s01_codas)

    # Filter date groups with >= 5 events
    g_counts = {}
    for e in s01_raw_events:
        g_counts[e["group"]] = g_counts.get(e["group"], 0) + 1
    kept_groups = sorted(g for g, c in g_counts.items() if c >= 5)
    dropped_groups = {g: c for g, c in sorted(g_counts.items()) if c < 5}
    s01_events = [e for e in s01_raw_events if e["group"] in kept_groups]

    # Full-data OLS coefficients on S01 (frozen for S05 transfer)
    sp_s01 = [e["S_P"] for e in s01_events]
    so_s01 = [e["S_O"] for e in s01_events]
    ds_s01 = [e["dS"] for e in s01_events]
    m0_s01 = fit_ols_2(sp_s01, ds_s01)
    m1_s01 = fit_ols_3(sp_s01, so_s01, ds_s01)

    # Primary LODO
    lodo_main = lodo_score(s01_events, "S_O")
    shuf_null = within_group_shuffle_null(s01_events, lodo_main["delta_mse"], n_perm=1000, seed=20261229)
    rot_null = within_group_rotation_null(s01_events, lodo_main["delta_mse"], n_perm=1000, seed=20261230)

    # Unheard future mirror (matched subset having S_Ofut)
    fut_matched = [e for e in s01_events if e["S_Ofut"] is not None]
    # Keep groups with >= 1 event (all matched groups)
    lodo_past_matched = lodo_score(fut_matched, "S_O")
    lodo_fut_matched = lodo_score(fut_matched, "S_Ofut")

    # Sensitivity 1: Leave-largest-date-out
    largest_g = max(kept_groups, key=lambda g: (g_counts[g], g))
    s01_lldo = [e for e in s01_events if e["group"] != largest_g]
    lodo_lldo = lodo_score(s01_lldo, "S_O")

    # Sensitivity 2: Arrival margin >= 0.5 s
    s01_arr = [e for e in s01_events if e["gap_OT"] >= 0.5]
    lodo_arr = lodo_score(s01_arr, "S_O")

    # Sensitivity 3: Same click count (n_T == n_P)
    s01_same_n = [e for e in s01_events if e["n_T"] == e["n_P"]]
    lodo_same_n = lodo_score(s01_same_n, "S_O")

    # Power simulation
    power = planted_power_sim(s01_events, n_draws=500, seed=20261231)

    # 3. Independent frozen transfer on S05
    s05_codas, s05_load_stats = load_codas(
        s05_path, "Recording", "SegmentWhale", "TfS", "ICI", 39, lambda s: s
    )
    s05_events, s05_excl = extract_events(s05_codas)
    s05_transfer = frozen_transfer_score(s05_events, m0_s01, m1_s01, n_perm=1000, seed=20261232)

    # 4. Pre-registered decision rule
    gate1 = (lodo_main["gain_pct"] >= 1.0) and (m1_s01[2] > 0.0) and (lodo_main["pos_group_frac"] >= 0.60)
    gate2 = shuf_null["p"] < 0.01
    gate3 = rot_null["p"] < 0.01
    gate4 = lodo_past_matched["delta_mse"] > lodo_fut_matched["delta_mse"]
    all_gates = gate1 and gate2 and gate3 and gate4
    power_adequate = power["main"]["0.3"]["power"] >= 0.80 or power["main"]["0.4"]["power"] >= 0.80
    if all_gates:
        verdict = "SUPPORTED"
    elif power_adequate:
        verdict = "NOT_SUPPORTED"
    else:
        verdict = "INCONCLUSIVE"

    results = {
        "slug": "coda-tempo-slope-following",
        "verdict": verdict,
        "gates": {
            "gate1_gain_beta_dates": gate1,
            "gate2_shuffle_p_lt_001": gate2,
            "gate3_rotation_p_lt_001": gate3,
            "gate4_past_beats_future": gate4,
            "power_adequate": power_adequate,
        },
        "inputs": {
            "S01_sha256": sha_s01,
            "S05_sha256": sha_s05,
        },
        "s01_load_stats": s01_load_stats,
        "s01_exclusions": s01_excl,
        "s01_group_counts_raw": g_counts,
        "s01_dropped_groups_lt_5": dropped_groups,
        "s01_full_ols": {
            "M0_alpha": m0_s01[0],
            "M0_gamma_SP": m0_s01[1],
            "M1_alpha": m1_s01[0],
            "M1_gamma_SP": m1_s01[1],
            "M1_beta_SO": m1_s01[2],
        },
        "s01_lodo": lodo_main,
        "s01_shuffle_null": shuf_null,
        "s01_rotation_null": rot_null,
        "s01_future_mirror": {
            "n_matched": len(fut_matched),
            "past_mse0": lodo_past_matched["mse0"],
            "past_mse1": lodo_past_matched["mse1"],
            "past_delta_mse": lodo_past_matched["delta_mse"],
            "past_gain_pct": lodo_past_matched["gain_pct"],
            "future_mse0": lodo_fut_matched["mse0"],
            "future_mse1": lodo_fut_matched["mse1"],
            "future_delta_mse": lodo_fut_matched["delta_mse"],
            "future_gain_pct": lodo_fut_matched["gain_pct"],
        },
        "s01_sensitivity": {
            "lldo_dropped_group": largest_g,
            "lldo": {k: v for k, v in lodo_lldo.items() if k != "per_group"},
            "arrival_ge_05s": {k: v for k, v in lodo_arr.items() if k != "per_group"},
            "same_nclicks": {k: v for k, v in lodo_same_n.items() if k != "per_group"},
        },
        "power_sim": power,
        "s05_load_stats": s05_load_stats,
        "s05_exclusions": s05_excl,
        "s05_transfer": s05_transfer,
    }

    res_path = os.path.join(OUT_DIR, "results.json")
    with open(res_path, "w") as f:
        json.dump(results, f, indent=2, sort_keys=True)

    # Human-readable summary to stdout
    print(f"VERDICT: {verdict}")
    print(f"S01 SHA-256 verified: {sha_s01}")
    print(f"S05 SHA-256 verified: {sha_s05}")
    print(
        f"S01 events: {lodo_main['n_events']} across {lodo_main['n_groups']} dates "
        f"(raw qualifying={s01_excl['qualifying']}, dropped tiny dates={dropped_groups})"
    )
    print(
        f"S01 full OLS: M0(a={m0_s01[0]:.6f}, g_SP={m0_s01[1]:.6f}); "
        f"M1(a={m1_s01[0]:.6f}, g_SP={m1_s01[1]:.6f}, b_SO={m1_s01[2]:.6f})"
    )
    print(
        f"S01 LODO: MSE0={lodo_main['mse0']:.8f}, MSE1={lodo_main['mse1']:.8f}, "
        f"dMSE={lodo_main['delta_mse']:+.8f} ({lodo_main['gain_pct']:+.4f}%), "
        f"pos_dates={lodo_main['pos_groups']}/{lodo_main['n_groups']}"
    )
    print(
        f"S01 Nulls: shuffle p={shuf_null['p']:.4f} ({shuf_null['ge_count']}/{shuf_null['n_perm']}), "
        f"rotation p={rot_null['p']:.4f} ({rot_null['ge_count']}/{rot_null['n_perm']})"
    )
    print(
        f"S01 Future mirror (n={len(fut_matched)}): "
        f"past dMSE={lodo_past_matched['delta_mse']:+.8f} ({lodo_past_matched['gain_pct']:+.4f}%) vs "
        f"future dMSE={lodo_fut_matched['delta_mse']:+.8f} ({lodo_fut_matched['gain_pct']:+.4f}%)"
    )
    print(
        f"S01 Sensitivity: LLDO(-{largest_g}) n={lodo_lldo['n_events']} gain={lodo_lldo['gain_pct']:+.4f}% | "
        f"arr>=0.5s n={lodo_arr['n_events']} gain={lodo_arr['gain_pct']:+.4f}% | "
        f"same_n n={lodo_same_n['n_events']} gain={lodo_same_n['gain_pct']:+.4f}%"
    )
    print("S01 Per-date breakdown:")
    for g, d in sorted(lodo_main["per_group"].items()):
        print(
            f"  {g}: n={d['n']:4d}, MSE0={d['mse0']:.6f}, MSE1={d['mse1']:.6f}, "
            f"dMSE={d['delta_mse']:+.6f} ({d['gain_pct']:+.3f}%)"
        )
    print("Planted-effect power (500 draws):")
    for k_str, pinfo in power["main"].items():
        print(
            f"  k={pinfo['k']:.2f}: power={pinfo['power']:.3f} ({pinfo['hits']}/{pinfo['n_draws']}), "
            f"mean_gain={pinfo['mean_gain_pct']:+.3f}%"
        )
    lp = power["lldo_k030"]
    print(f"  LLDO(-{power['largest_group']}) k=0.30: power={lp['power']:.3f} ({lp['hits']}/{lp['n_draws']})")
    print(
        f"S05 Frozen Transfer: n={s05_transfer['n_events']} across {s05_transfer['n_groups']} recs, "
        f"MSE0={s05_transfer['mse0']:.8f}, MSE1={s05_transfer['mse1']:.8f}, "
        f"dMSE={s05_transfer['delta_mse']:+.8f} ({s05_transfer['gain_pct']:+.4f}%), "
        f"pos_recs={s05_transfer['pos_groups']}/{s05_transfer['n_groups']}, "
        f"shuffle_p={s05_transfer['shuffle_p']:.4f}"
    )
    print(f"Gates: {results['gates']}")


if __name__ == "__main__":
    main()
