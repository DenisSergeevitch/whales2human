#!/usr/bin/env python3
"""
Pre-registered scoring script for s19a-closing-decel-onset-lead.
Tests whether partner closing deceleration (rho_end_A) predicts recipient
onset-to-onset latency Y = ln(t_B_start - t_A_start) beyond duration D = ln(dur_A),
coda type (guy_coda_type), and local bout onset tempo (T_prev) in S19A.
"""

import argparse
import csv
import hashlib
import json
import math
import os
import random
from collections import Counter, defaultdict

EXPECTED_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HEBREW_MONTHS = {"מרץ": "03", "מאי": "05"}
SEED = 20261229
N_SHUFFLES = 200
N_BOOT = 2000


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_date(raw):
    parts = raw.strip().split("-")
    if len(parts) != 3:
        raise ValueError(f"Unexpected date format: {raw!r}")
    day, mon, yr = parts
    mon = HEBREW_MONTHS.get(mon, mon)
    return f"{int(yr):04d}-{int(mon):02d}-{int(day):02d}"


def median(vals):
    s = sorted(vals)
    n = len(s)
    mid = n // 2
    if n % 2 == 1:
        return s[mid]
    return 0.5 * (s[mid - 1] + s[mid])


def pearson_r(xs, ys):
    n = len(xs)
    if n < 2:
        return None
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    if sxx <= 1e-18 or syy <= 1e-18:
        return None
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / math.sqrt(sxx * syy)


def solve_linear(A, b):
    """Gaussian elimination with partial pivoting for small dense systems."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-15:
            return None
        M[col], M[piv] = M[piv], M[col]
        div = M[col][col]
        for j in range(col, n + 1):
            M[col][j] /= div
        for r in range(n):
            if r != col:
                fac = M[r][col]
                for j in range(col, n + 1):
                    M[r][j] -= fac * M[col][j]
    return [M[i][n] for i in range(n)]


def ols_residuals(y, X_cols):
    """OLS residuals of y on intercept + X_cols (list of column lists)."""
    n = len(y)
    p = len(X_cols) + 1
    if n <= p:
        return None
    cols = [[1.0] * n] + X_cols
    XtX = [[sum(cols[i][k] * cols[j][k] for k in range(n)) for j in range(p)] for i in range(p)]
    Xty = [sum(cols[i][k] * y[k] for k in range(n)) for i in range(p)]
    beta = solve_linear(XtX, Xty)
    if beta is None:
        return None
    return [y[k] - sum(beta[j] * cols[j][k] for j in range(p)) for k in range(n)]


def partial_r(x, y, Z_cols):
    rx = ols_residuals(x, Z_cols)
    ry = ols_residuals(y, Z_cols)
    if rx is None or ry is None:
        return None, None, None
    r = pearson_r(rx, ry)
    return r, rx, ry


def exact_sign_flip_p(vals):
    u = len(vals)
    if u == 0:
        return None
    obs = abs(sum(vals) / u)
    ge = 0
    total = 1 << u
    for mask in range(total):
        s = 0.0
        for i in range(u):
            s += vals[i] if (mask & (1 << i)) else -vals[i]
        if abs(s / u) >= obs - 1e-15:
            ge += 1
    return ge / total


def date_bootstrap_ci(vals, n_boot=N_BOOT, seed=SEED):
    u = len(vals)
    if u == 0:
        return [None, None]
    rng = random.Random(seed)
    means = []
    for _ in range(n_boot):
        means.append(sum(vals[rng.randrange(u)] for _ in range(u)) / u)
    means.sort()
    lo = means[int(0.025 * (n_boot - 1))]
    hi = means[int(0.975 * (n_boot - 1))]
    return [lo, hi]


def summarize_arm(date_to_r, date_to_n):
    dates = sorted(date_to_r.keys())
    vals = [date_to_r[d] for d in dates]
    u = len(vals)
    total_turns = sum(date_to_n[d] for d in dates)
    if u == 0:
        return {"U": 0, "turns": 0, "mean_r": None}
    mean_r = sum(vals) / u
    ci = date_bootstrap_ci(vals)
    p_sf = exact_sign_flip_p(vals)
    neg = sum(1 for v in vals if v < 0.0)
    pos = sum(1 for v in vals if v > 0.0)
    lodo = [
        sum(vals[j] for j in range(u) if j != i) / (u - 1)
        for i in range(u)
    ] if u > 1 else [mean_r]
    return {
        "U": u,
        "turns": total_turns,
        "mean_r": mean_r,
        "ci95": ci,
        "sign_flip_p": p_sf,
        "neg": neg,
        "pos": pos,
        "lodo_min": min(lodo),
        "lodo_max": max(lodo),
        "by_date": {d: {"r": date_to_r[d], "n": date_to_n[d]} for d in dates},
    }


def load_and_filter(data_path, coda_pairs_path):
    actual_sha = sha256_file(data_path)
    if actual_sha != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch: expected {EXPECTED_SHA256}, got {actual_sha}")

    counts = {
        "raw_rows": 0,
        "excluded_sw106a_tagoff": 0,
        "excluded_invalid_fields": 0,
        "valid_rows_all_tags": 0,
    }
    valid_rows = []
    with open(data_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            counts["raw_rows"] += 1
            tag = (row.get("Tag") or "").strip()
            try:
                tsto = float(row["TsTo"])
                if not math.isfinite(tsto):
                    raise ValueError
            except Exception:
                counts["excluded_invalid_fields"] += 1
                continue

            if tag == "sw106a" and tsto >= 30625.0:
                counts["excluded_sw106a_tagoff"] += 1
                continue

            try:
                nclicks = int(float(row["nClicks"]))
                if nclicks < 2:
                    raise ValueError
                rec = (row.get("REC") or "").strip()
                bout = (row.get("Bout") or "").strip()
                whale = (row.get("Whale") or "").strip()
                ctype = (row.get("guy_coda_type") or "").strip()
                date_iso = normalize_date(row["Date"])
                if not (tag and rec and bout and whale and ctype):
                    raise ValueError
                k = nclicks - 1
                icis = []
                for j in range(1, k + 1):
                    v = float(row[f"ICI{j}"])
                    if not (math.isfinite(v) and v > 0.0):
                        raise ValueError
                    icis.append(v)
            except Exception:
                counts["excluded_invalid_fields"] += 1
                continue

            focal_raw = (row.get("Focal") or "").strip()
            focal_flag = (focal_raw != "" and float(focal_raw) == 1.0)
            dur = sum(icis)
            valid_rows.append({
                "row_idx": idx,
                "date": date_iso,
                "tag": tag,
                "rec": rec,
                "bout": bout,
                "whale": whale,
                "ctype": ctype,
                "focal": focal_flag,
                "t_start": tsto,
                "dur": dur,
                "t_end": tsto + dur,
                "nclicks": nclicks,
                "icis": icis,
            })

    counts["valid_rows_all_tags"] = len(valid_rows)

    # Select one tag per normalized ISO date (largest valid row count; tie-break lexicographically)
    by_date_tag = defaultdict(Counter)
    for r in valid_rows:
        by_date_tag[r["date"]][r["tag"]] += 1

    selected_tag_by_date = {}
    for d in sorted(by_date_tag):
        best_tag = sorted(by_date_tag[d].items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
        selected_tag_by_date[d] = best_tag

    selected_tags = set(selected_tag_by_date.values())
    kept_rows = [r for r in valid_rows if selected_tag_by_date[r["date"]] == r["tag"]]
    counts["selected_dates"] = len(selected_tag_by_date)
    counts["kept_rows_one_view"] = len(kept_rows)

    # Verify cross-tag duplicates against tools/coda-pairs.csv
    total_s19a_pairs = 0
    remaining_s19a_pairs = 0
    if coda_pairs_path and os.path.exists(coda_pairs_path):
        with open(coda_pairs_path, "r", encoding="utf-8-sig") as f:
            for prow in csv.DictReader(f):
                if (prow.get("table") or "").strip() == "S19A":
                    total_s19a_pairs += 1
                    t1 = (prow.get("tag") or "").strip()
                    t2 = (prow.get("other_tag") or "").strip()
                    if t1 in selected_tags and t2 in selected_tags:
                        remaining_s19a_pairs += 1

    counts["coda_pairs_s19a_total"] = total_s19a_pairs
    counts["coda_pairs_s19a_remaining"] = remaining_s19a_pairs
    return actual_sha, counts, selected_tag_by_date, kept_rows


def extract_turns(kept_rows, allow_overlap=False):
    groups = defaultdict(list)
    for r in kept_rows:
        groups[(r["date"], r["tag"], r["rec"], r["bout"])].append(r)

    turns = []
    for key in sorted(groups.keys()):
        seq = sorted(groups[key], key=lambda r: (r["t_start"], r["row_idx"]))
        for i in range(len(seq) - 1):
            A = seq[i]
            B = seq[i + 1]
            if A["whale"] == B["whale"]:
                continue
            if A["nclicks"] < 4:
                continue
            gap_ab = B["t_start"] - A["t_end"]
            onset_gap = B["t_start"] - A["t_start"]
            if allow_overlap:
                if not (0.0 < onset_gap <= 5.0 and gap_ab <= 5.0):
                    continue
            else:
                if not (0.0 < gap_ab <= 5.0):
                    continue

            k = len(A["icis"])
            rho_end = math.log(A["icis"][k - 1] / median(A["icis"][: k - 1]))
            t_prev = None
            if i >= 1:
                dt_prev = A["t_start"] - seq[i - 1]["t_start"]
                if 0.0 < dt_prev <= 10.0:
                    t_prev = math.log(dt_prev)

            turns.append({
                "date": A["date"],
                "tag": A["tag"],
                "rec": A["rec"],
                "bout": A["bout"],
                "row_idx_A": A["row_idx"],
                "row_idx_B": B["row_idx"],
                "t_A_start": A["t_start"],
                "rho_end_A": rho_end,
                "Y": math.log(onset_gap),
                "D": math.log(A["dur"]),
                "gap_AB": gap_ab,
                "onset_gap_AB": onset_gap,
                "type_A": A["ctype"],
                "focal_B": B["focal"],
                "T_prev": t_prev,
            })
    return turns


def run_analysis(data_path, coda_pairs_path, out_dir):
    actual_sha, counts, selected_tag_by_date, kept_rows = load_and_filter(data_path, coda_pairs_path)
    primary_turns = extract_turns(kept_rows, allow_overlap=False)
    overlap_incl_turns = extract_turns(kept_rows, allow_overlap=True)
    overlap_only_turns = [t for t in overlap_incl_turns if t["gap_AB"] <= 0.0]

    counts["primary_turns_total"] = len(primary_turns)
    counts["overlap_incl_turns_total"] = len(overlap_incl_turns)
    counts["overlap_only_turns_total"] = len(overlap_only_turns)

    by_date = defaultdict(list)
    for t in primary_turns:
        by_date[t["date"]].append(t)

    # P0: unadjusted r(rho_end_A, Y)
    p0_r, p0_n = {}, {}
    # P1: partial r(rho_end_A, Y | D)
    p1_r, p1_n, p1_res = {}, {}, {}
    # G1: within-type demeaned partial r(rho_end_A, Y | D, type_A)
    g1_r, g1_n = {}, {}
    # G2: partial r(rho_end_A, Y | D, T_prev)
    g2_r, g2_n = {}, {}
    # G3: P1 excluding sw061b00*
    g3_r, g3_n = {}, {}
    # G4: P1 restricted to Focal_B == 1
    g4_r, g4_n = {}, {}

    for d in sorted(by_date):
        ts = by_date[d]
        if len(ts) >= 5:
            xs = [t["rho_end_A"] for t in ts]
            ys = [t["Y"] for t in ts]
            ds = [t["D"] for t in ts]
            r0 = pearson_r(xs, ys)
            if r0 is not None:
                p0_r[d] = r0
                p0_n[d] = len(ts)
            r1, rx, ry = partial_r(xs, ys, [ds])
            if r1 is not None:
                p1_r[d] = r1
                p1_n[d] = len(ts)
                p1_res[d] = (rx, ry)

        # G1: within-type demeaned (types with >= 2 turns on date d)
        by_type = defaultdict(list)
        for t in ts:
            by_type[t["type_A"]].append(t)
        dm_x, dm_y, dm_d = [], [], []
        for ctype, grp in by_type.items():
            if len(grp) < 2:
                continue
            mx = sum(t["rho_end_A"] for t in grp) / len(grp)
            my = sum(t["Y"] for t in grp) / len(grp)
            md = sum(t["D"] for t in grp) / len(grp)
            for t in grp:
                dm_x.append(t["rho_end_A"] - mx)
                dm_y.append(t["Y"] - my)
                dm_d.append(t["D"] - md)
        if len(dm_x) >= 5:
            rg1, _, _ = partial_r(dm_x, dm_y, [dm_d])
            if rg1 is not None:
                g1_r[d] = rg1
                g1_n[d] = len(dm_x)

        # G2: valid T_prev
        ts_tp = [t for t in ts if t["T_prev"] is not None]
        if len(ts_tp) >= 5:
            rg2, _, _ = partial_r(
                [t["rho_end_A"] for t in ts_tp],
                [t["Y"] for t in ts_tp],
                [[t["D"] for t in ts_tp], [t["T_prev"] for t in ts_tp]],
            )
            if rg2 is not None:
                g2_r[d] = rg2
                g2_n[d] = len(ts_tp)

        # G3: exclude sw061b00*
        ts_no61 = [t for t in ts if not t["rec"].startswith("sw061b00")]
        if len(ts_no61) >= 5:
            rg3, _, _ = partial_r(
                [t["rho_end_A"] for t in ts_no61],
                [t["Y"] for t in ts_no61],
                [[t["D"] for t in ts_no61]],
            )
            if rg3 is not None:
                g3_r[d] = rg3
                g3_n[d] = len(ts_no61)

        # G4: Focal_B == 1
        ts_fb = [t for t in ts if t["focal_B"]]
        if len(ts_fb) >= 5:
            rg4, _, _ = partial_r(
                [t["rho_end_A"] for t in ts_fb],
                [t["Y"] for t in ts_fb],
                [[t["D"] for t in ts_fb]],
            )
            if rg4 is not None:
                g4_r[d] = rg4
                g4_n[d] = len(ts_fb)

    # G5_past vs G5_future (next qualifying turn in same REC, Bout)
    by_rec_bout = defaultdict(list)
    for t in primary_turns:
        by_rec_bout[(t["date"], t["tag"], t["rec"], t["bout"])].append(t)
    g5_pairs_by_date = defaultdict(list)
    for key in sorted(by_rec_bout):
        seq = sorted(by_rec_bout[key], key=lambda t: (t["t_A_start"], t["row_idx_A"]))
        for m in range(len(seq) - 1):
            g5_pairs_by_date[key[0]].append((seq[m]["rho_end_A"], seq[m + 1]["rho_end_A"], seq[m]["Y"], seq[m]["D"]))

    g5p_r, g5p_n, g5f_r, g5f_n = {}, {}, {}, {}
    for d in sorted(g5_pairs_by_date):
        ps = g5_pairs_by_date[d]
        if len(ps) >= 5:
            xp = [p[0] for p in ps]
            xf = [p[1] for p in ps]
            yy = [p[2] for p in ps]
            dd = [p[3] for p in ps]
            rp, _, _ = partial_r(xp, yy, [dd])
            rf, _, _ = partial_r(xf, yy, [dd])
            if rp is not None and rf is not None:
                g5p_r[d] = rp
                g5p_n[d] = len(ps)
                g5f_r[d] = rf
                g5f_n[d] = len(ps)

    # G6: overlap-inclusive P1
    ov_by_date = defaultdict(list)
    for t in overlap_incl_turns:
        ov_by_date[t["date"]].append(t)
    g6_r, g6_n = {}, {}
    for d in sorted(ov_by_date):
        ts = ov_by_date[d]
        if len(ts) >= 5:
            rg6, _, _ = partial_r(
                [t["rho_end_A"] for t in ts],
                [t["Y"] for t in ts],
                [[t["D"] for t in ts]],
            )
            if rg6 is not None:
                g6_r[d] = rg6
                g6_n[d] = len(ts)

    # Diagnostic: overlap-only turns (gap_AB <= 0)
    ovo_by_date = defaultdict(list)
    for t in overlap_only_turns:
        ovo_by_date[t["date"]].append(t)
    g6o_r, g6o_n = {}, {}
    for d in sorted(ovo_by_date):
        ts = ovo_by_date[d]
        if len(ts) >= 5:
            rgo, _, _ = partial_r(
                [t["rho_end_A"] for t in ts],
                [t["Y"] for t in ts],
                [[t["D"] for t in ts]],
            )
            if rgo is not None:
                g6o_r[d] = rgo
                g6o_n[d] = len(ts)

    # Diagnostic: r(rho_end_A, D) to show mechanical duration coupling directly
    rd_r, rd_n = {}, {}
    for d in sorted(by_date):
        ts = by_date[d]
        if len(ts) >= 5:
            r_rho_d = pearson_r([t["rho_end_A"] for t in ts], [t["D"] for t in ts])
            if r_rho_d is not None:
                rd_r[d] = r_rho_d
                rd_n[d] = len(ts)

    # Within-date shuffle null for P1
    p1_dates = sorted(p1_res.keys())
    obs_p1 = sum(p1_r[d] for d in p1_dates) / len(p1_dates)
    rng = random.Random(SEED)
    null_means = []
    for _ in range(N_SHUFFLES):
        rs = []
        for d in p1_dates:
            rx, ry = p1_res[d]
            rx_shuf = rx[:]
            rng.shuffle(rx_shuf)
            rs.append(pearson_r(rx_shuf, ry))
        null_means.append(sum(rs) / len(rs))
    null_mean_r = sum(null_means) / len(null_means)
    ge_neg = sum(1 for m in null_means if m <= obs_p1 + 1e-15)
    p_shift_neg = (1 + ge_neg) / (N_SHUFFLES + 1)

    arms = {
        "P0": summarize_arm(p0_r, p0_n),
        "P1": summarize_arm(p1_r, p1_n),
        "G1": summarize_arm(g1_r, g1_n),
        "G2": summarize_arm(g2_r, g2_n),
        "G3": summarize_arm(g3_r, g3_n),
        "G4": summarize_arm(g4_r, g4_n),
        "G5_past": summarize_arm(g5p_r, g5p_n),
        "G5_future": summarize_arm(g5f_r, g5f_n),
        "G6_overlap_incl": summarize_arm(g6_r, g6_n),
        "diag_overlap_only": summarize_arm(g6o_r, g6o_n),
        "diag_rho_vs_D": summarize_arm(rd_r, rd_n),
    }

    shuffle_info = {
        "n_shuffles": N_SHUFFLES,
        "seed": SEED,
        "null_mean_r": null_mean_r,
        "excess": obs_p1 - null_mean_r,
        "ge_neg": ge_neg,
        "p_shift_neg": p_shift_neg,
    }

    # Pre-registered decision rule
    c_u = arms["P1"]["U"] >= 6
    c_p1_dir = (arms["P1"]["mean_r"] is not None and arms["P1"]["mean_r"] < 0.0)
    c_p1_sf = (arms["P1"]["sign_flip_p"] is not None and arms["P1"]["sign_flip_p"] < 0.025)
    c_p1_shuf = (p_shift_neg < 0.025)
    c_same_neg = all(
        arms[k]["mean_r"] is not None and arms[k]["mean_r"] < 0.0
        for k in ("P1", "G1", "G2", "G3", "G4")
    )
    c_g1_sf = (arms["G1"]["sign_flip_p"] is not None and arms["G1"]["sign_flip_p"] < 0.05)
    c_g5 = (
        arms["G5_past"]["mean_r"] is not None
        and arms["G5_future"]["mean_r"] is not None
        and abs(arms["G5_past"]["mean_r"]) > abs(arms["G5_future"]["mean_r"])
    )

    if not c_u:
        verdict = "INCONCLUSIVE"
    elif c_p1_dir and c_p1_sf and c_p1_shuf and c_same_neg and c_g1_sf and c_g5:
        verdict = "SUPPORTED"
    else:
        verdict = "NOT_SUPPORTED"

    decision = {
        "verdict": verdict,
        "P1_U_ge_6": c_u,
        "P1_mean_r_lt_0": c_p1_dir,
        "P1_sign_flip_p_lt_0.025": c_p1_sf,
        "P1_shuffle_p_neg_lt_0.025": c_p1_shuf,
        "same_neg_P1_G1_G2_G3_G4": c_same_neg,
        "G1_sign_flip_p_lt_0.05": c_g1_sf,
        "G5_past_abs_gt_future_abs": c_g5,
    }

    results = {
        "sha256": actual_sha,
        "counts": counts,
        "selected_tag_by_date": selected_tag_by_date,
        "arms": arms,
        "p1_shuffle": shuffle_info,
        "decision": decision,
    }

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "results.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, sort_keys=True)

    # Human-readable summary output.txt
    lines = []
    lines.append("S19A Closing Deceleration (rho_end_A) vs. Onset-to-Onset Latency (Y = ln(t_B_start - t_A_start))")
    lines.append(f"Input SHA-256: {actual_sha}")
    lines.append(
        f"Rows: raw={counts['raw_rows']}, excl_sw106a_tagoff={counts['excluded_sw106a_tagoff']}, "
        f"excl_invalid={counts['excluded_invalid_fields']}, valid_all_tags={counts['valid_rows_all_tags']}, "
        f"kept_one_view={counts['kept_rows_one_view']} ({counts['selected_dates']} dates)"
    )
    lines.append(
        f"Cross-tag duplicate audit (tools/coda-pairs.csv, S19A): "
        f"{counts['coda_pairs_s19a_remaining']} / {counts['coda_pairs_s19a_total']} pairs remaining"
    )
    lines.append(
        f"Eligible turns: primary={counts['primary_turns_total']}, "
        f"overlap_incl={counts['overlap_incl_turns_total']} (overlap_only={counts['overlap_only_turns_total']})"
    )
    lines.append("")
    lines.append(f"{'Arm':<18} {'U':>3} {'Turns':>6} {'mean_r':>9} {'CI95':>21} {'p_sf':>9} {'Neg/Pos':>8} {'LODO':>19}")
    lines.append("-" * 100)
    for name in ["P0", "P1", "G1", "G2", "G3", "G4", "G5_past", "G5_future", "G6_overlap_incl", "diag_overlap_only", "diag_rho_vs_D"]:
        a = arms[name]
        if a["U"] == 0:
            lines.append(f"{name:<18}   0      0       N/A")
            continue
        ci_s = f"[{a['ci95'][0]:+.4f}, {a['ci95'][1]:+.4f}]"
        lodo_s = f"[{a['lodo_min']:+.4f}, {a['lodo_max']:+.4f}]"
        np_s = f"{a['neg']}/{a['pos']}"
        lines.append(
            f"{name:<18} {a['U']:>3} {a['turns']:>6} {a['mean_r']:>+9.5f} {ci_s:>21} {a['sign_flip_p']:>9.6f} {np_s:>8} {lodo_s:>19}"
        )
    lines.append("")
    lines.append(
        f"P1 within-date shuffle ({N_SHUFFLES} perms, seed={SEED}): "
        f"null_mean_r={null_mean_r:+.5f}, excess={obs_p1 - null_mean_r:+.5f}, "
        f"ge_neg={ge_neg}/{N_SHUFFLES}, p_shift_neg={p_shift_neg:.6f}"
    )
    lines.append("")
    lines.append("Per-date breakdown (P0, P1, G1, G2):")
    lines.append(f"{'Date':<12} {'Tag':<8} {'n_P1':>5} {'r_P0':>9} {'r_P1':>9} {'r_G1':>9} {'r_G2':>9}")
    for d in sorted(p1_r.keys()):
        r0_s = f"{p0_r[d]:+.4f}" if d in p0_r else "     N/A"
        r1_s = f"{p1_r[d]:+.4f}"
        rg1_s = f"{g1_r[d]:+.4f}" if d in g1_r else "     N/A"
        rg2_s = f"{g2_r[d]:+.4f}" if d in g2_r else "     N/A"
        lines.append(f"{d:<12} {selected_tag_by_date[d]:<8} {p1_n[d]:>5} {r0_s:>9} {r1_s:>9} {rg1_s:>9} {rg2_s:>9}")
    lines.append("")
    lines.append(f"VERDICT: {verdict}")
    for k, v in decision.items():
        if k != "verdict":
            lines.append(f"  {k}: {v}")

    txt = "\n".join(lines) + "\n"
    with open(os.path.join(out_dir, "output.txt"), "w", encoding="utf-8") as f:
        f.write(txt)
    print(txt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="s19a.csv", help="Path to S19A CSV")
    ap.add_argument("--coda-pairs", default="tools/coda-pairs.csv", help="Path to tools/coda-pairs.csv")
    ap.add_argument("--out-dir", default="experiments/s19a-closing-decel-onset-lead", help="Output directory")
    args = ap.parse_args()
    run_analysis(args.data, args.coda_pairs, args.out_dir)
