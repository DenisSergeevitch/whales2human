#!/usr/bin/env python3
"""Pre-registered scorer: Cross-whale within-coda rhythmic dispersion following (S01 + S05).

Plan: experiments/coda-dispersion-following/plan.md (frozen before scoring).
Standard library only. Usage:
    python3 -I experiments/coda-dispersion-following/score.py /tmp/w2h_data
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

SHAS = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}

DEV_TAGS = {
    "106a": "2014-04-16",
    "114b": "2014-04-24",
    "119b": "2014-04-29",
    "061b": "2015-03-02",
    "078a": "2015-03-19",
    "085a": "2015-03-26",
    "090b": "2015-03-31",
}

DUP_TOL = 0.002
OWN_WINDOW = 60.0
CUE_WINDOW = 10.0
LAMBDA = 1.0
SEED = 20261229
N_PERM = 1000
PLANTED_KS = (0.10, 0.20, 0.25, 0.35)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def verify_inputs(root: Path) -> dict[str, str]:
    verified = {}
    for rel, expected in SHAS.items():
        p = root / rel
        if not p.is_file():
            raise SystemExit(f"Missing required input file: {p}")
        got = sha256_file(p)
        if got != expected:
            raise SystemExit(f"SHA-256 mismatch for {rel}: got {got}, expected {expected}")
        verified[rel] = got
    return verified


def compute_dispersion(icis: list[float]) -> float | None:
    if len(icis) < 3:
        return None
    for x in icis:
        if not math.isfinite(x) or x <= 0.0:
            return None
    logs = [math.log(x) for x in icis]
    mu = sum(logs) / len(logs)
    var = sum((x - mu) ** 2 for x in logs) / len(logs)
    return math.sqrt(var)


def parse_s05_icis(row: dict[str, str]) -> list[float]:
    g = []
    for k in range(1, 41):
        v = (row.get(f"ICI{k}") or "").strip()
        if not v or v in ("NaN", "NA", "#N/A"):
            g.append(0.0)
        else:
            x = float(v)
            g.append(0.0 if math.isnan(x) else x)
    while g and g[-1] == 0.0:
        g.pop()
    return g


def load_s01(root: Path):
    path = root / "S01/sperm-whale-dialogues.csv"
    views = defaultdict(list)
    tag_of = {}
    units = defaultdict(list)
    row_counts = Counter()

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            row_counts["total_rows"] += 1
            rec = r["REC"].strip()
            tag = rec[2:6]
            role = int(r["Whale"].strip())
            n = int(r["nClicks"].strip())
            icis = [float(r[f"ICI{k}"]) for k in range(1, n)]
            if role == 1:
                views[(tag[:3], n)].append((line_no, tag, icis))
                tag_of[line_no] = tag
            if tag not in DEV_TAGS:
                row_counts["unused_tag_rows"] += 1
                continue
            row_counts["dev_tag_rows"] += 1
            s = float(r["TsTo"])
            dur = sum(icis)
            e = s + dur
            v = compute_dispersion(icis)
            units[(DEV_TAGS[tag], tag, rec)].append({
                "line": line_no,
                "date": DEV_TAGS[tag],
                "tag": tag,
                "rec": rec,
                "role": role,
                "n": n,
                "s": s,
                "e": e,
                "dur": dur,
                "V": v,
            })

    flagged = set()
    dup_pairs = 0
    for bucket in views.values():
        m = len(bucket)
        for i in range(m):
            ra, ta, ga = bucket[i]
            for j in range(i + 1, m):
                rb, tb, gb = bucket[j]
                if ta != tb and len(ga) == len(gb) and all(abs(x - y) <= DUP_TOL for x, y in zip(ga, gb)):
                    flagged.add(ra)
                    flagged.add(rb)
                    dup_pairs += 1

    for u in units.values():
        u.sort(key=lambda c: (c["s"], c["line"]))

    return units, flagged, dup_pairs, row_counts


def load_s05(root: Path):
    path = root / "S05/Haifa_annotations.csv"
    units = defaultdict(list)
    row_counts = Counter()

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            row_counts["total_rows"] += 1
            rec = r["Recording"].strip()
            role = int(r["SegmentWhale"].strip())
            icis = parse_s05_icis(r)
            n = len(icis) + 1
            s = float(r["TfS"])
            dur = sum(icis)
            e = s + dur
            v = compute_dispersion(icis)
            units[(rec, rec, rec)].append({
                "line": line_no,
                "date": rec,
                "tag": rec,
                "rec": rec,
                "role": role,
                "n": n,
                "s": s,
                "e": e,
                "dur": dur,
                "V": v,
            })

    for u in units.values():
        u.sort(key=lambda c: (c["s"], c["line"]))

    return units, row_counts


def build_events(units, target_roles_fn, flagged=frozenset()):
    events = []
    exclusions = Counter()
    context_only = 0

    for key in sorted(units):
        codas = units[key]
        roles = target_roles_fn(codas)
        role_set = set(roles)
        context_only += sum(1 for c in codas if c["role"] not in role_set)

        for b in roles:
            mine = [c for c in codas if c["role"] == b]
            others = [c for c in codas if c["role"] != b]
            for T in mine:
                if T["V"] is None:
                    exclusions["short_or_invalid_T"] += 1
                    continue

                prev_cands = [
                    c for c in mine
                    if c["line"] != T["line"]
                    and c["V"] is not None
                    and c["e"] <= T["s"]
                    and 0.0 <= T["s"] - c["s"] <= OWN_WINDOW
                ]
                if not prev_cands:
                    exclusions["no_prev_B"] += 1
                    continue
                P = max(prev_cands, key=lambda c: (c["s"], c["line"]))

                cue_cands = [
                    c for c in others
                    if c["V"] is not None
                    and c["s"] > P["s"]
                    and T["s"] - CUE_WINDOW <= c["e"] <= T["s"]
                ]
                if not cue_cands:
                    exclusions["no_heard_cue"] += 1
                    continue
                H = max(cue_cands, key=lambda c: (c["e"], c["s"], -c["line"]))

                if P["line"] in flagged or H["line"] in flagged or T["line"] in flagged:
                    exclusions["duplicate"] += 1
                    continue

                n_other = sum(1 for c in others if T["s"] - CUE_WINDOW < c["e"] <= T["s"])
                fut_cands = [
                    c for c in others
                    if c["role"] == H["role"]
                    and c["V"] is not None
                    and T["e"] < c["s"] <= T["e"] + CUE_WINDOW
                    and c["line"] not in flagged
                ]
                F = min(fut_cands, key=lambda c: (c["s"], c["line"])) if fut_cands else None

                events.append({
                    "group": T["date"],
                    "tag": T["tag"],
                    "rec": T["rec"],
                    "role_B": b,
                    "role_H": H["role"],
                    "lines": (P["line"], H["line"], T["line"], F["line"] if F else None),
                    "n_P": P["n"],
                    "n_H": H["n"],
                    "n_T": T["n"],
                    "V_P": P["V"],
                    "V_H": H["V"],
                    "V_T": T["V"],
                    "V_F": F["V"] if F else None,
                    "y": T["V"] - P["V"],
                    "z": H["V"] - P["V"],
                    "z_future": (F["V"] - P["V"]) if F else None,
                    "x_base": [
                        P["V"],
                        math.log(P["dur"]),
                        math.log(max(T["s"] - P["s"], 1e-6)),
                        math.log1p(n_other),
                        float(P["n"]),
                        float(H["n"]),
                    ],
                })

    return events, exclusions, context_only


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        if abs(diag) < 1e-15:
            raise ValueError("Singular matrix in ridge solve")
        for r in range(col + 1, n):
            factor = M[r][col] / diag
            for c in range(col, n + 1):
                M[r][c] -= factor * M[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = M[r][n] - sum(M[r][c] * x[c] for c in range(r + 1, n))
        x[r] = s / M[r][r]
    return x


def fit_ridge(X: list[list[float]], y: list[float], lam: float = LAMBDA):
    n = len(X)
    p = len(X[0])
    means = [sum(row[j] for row in X) / n for j in range(p)]
    sds = []
    for j in range(p):
        var = sum((row[j] - means[j]) ** 2 for row in X) / n
        sd = math.sqrt(var)
        sds.append(sd if sd > 0.0 else 1.0)

    A = [[0.0] * (p + 1) for _ in range(p + 1)]
    b = [0.0] * (p + 1)
    for row, yi in zip(X, y):
        z = [1.0] + [(row[j] - means[j]) / sds[j] for j in range(p)]
        for i in range(p + 1):
            zi = z[i]
            b[i] += zi * yi
            Ai = A[i]
            for j in range(i, p + 1):
                Ai[j] += zi * z[j]
    for i in range(p + 1):
        for j in range(i):
            A[i][j] = A[j][i]
    for j in range(1, p + 1):
        A[j][j] += lam

    beta = solve_linear(A, b)
    return beta, means, sds


def predict_ridge(X: list[list[float]], beta: list[float], means: list[float], sds: list[float]) -> list[float]:
    p = len(means)
    out = []
    for row in X:
        val = beta[0]
        for j in range(p):
            val += beta[j + 1] * ((row[j] - means[j]) / sds[j])
        out.append(val)
    return out


def mse(y_true: list[float], y_pred: list[float]) -> float:
    return sum((a - b) ** 2 for a, b in zip(y_true, y_pred)) / len(y_true)


def lodo_score(events: list[dict], z_vals: list[float], y_vals: list[float] | None = None):
    if y_vals is None:
        y_vals = [e["y"] for e in events]
    groups = sorted({e["group"] for e in events})
    by_group = {}
    for g in groups:
        tr_idx = [i for i, e in enumerate(events) if e["group"] != g]
        te_idx = [i for i, e in enumerate(events) if e["group"] == g]
        X0_tr = [events[i]["x_base"] for i in tr_idx]
        X0_te = [events[i]["x_base"] for i in te_idx]
        X1_tr = [events[i]["x_base"] + [z_vals[i]] for i in tr_idx]
        X1_te = [events[i]["x_base"] + [z_vals[i]] for i in te_idx]
        y_tr = [y_vals[i] for i in tr_idx]
        y_te = [y_vals[i] for i in te_idx]

        b0, m0, s0 = fit_ridge(X0_tr, y_tr)
        b1, m1, s1 = fit_ridge(X1_tr, y_tr)
        p0 = predict_ridge(X0_te, b0, m0, s0)
        p1 = predict_ridge(X1_te, b1, m1, s1)
        e0 = mse(y_te, p0)
        e1 = mse(y_te, p1)
        by_group[g] = {
            "n": len(te_idx),
            "mse0": e0,
            "mse1": e1,
            "gain": e0 - e1,
            "beta_z": b1[-1],
        }
    mean_mse0 = sum(d["mse0"] for d in by_group.values()) / len(groups)
    mean_mse1 = sum(d["mse1"] for d in by_group.values()) / len(groups)
    mean_gain = sum(d["gain"] for d in by_group.values()) / len(groups)
    rel_pct = 100.0 * mean_gain / mean_mse0 if mean_mse0 > 0 else 0.0
    pos_dates = sum(1 for d in by_group.values() if d["gain"] > 0.0)
    pos_betas = sum(1 for d in by_group.values() if d["beta_z"] > 0.0)
    return {
        "n_events": len(events),
        "n_groups": len(groups),
        "mean_mse0": mean_mse0,
        "mean_mse1": mean_mse1,
        "mean_gain": mean_gain,
        "rel_pct": rel_pct,
        "pos_dates": pos_dates,
        "pos_betas": pos_betas,
        "by_group": by_group,
    }


def quantile(xs: list[float], q: float) -> float:
    s = sorted(xs)
    idx = q * (len(s) - 1)
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return s[lo]
    return s[lo] + (idx - lo) * (s[hi] - s[lo])


def run_nulls(events: list[dict], z_vals: list[float], y_vals: list[float], obs_gain: float, seed: int = SEED):
    rec_indices = defaultdict(list)
    for i, e in enumerate(events):
        rec_indices[e["rec"]].append(i)
    rec_keys = sorted(rec_indices)

    rng_shuf = random.Random(seed)
    shuf_gains = []
    for _ in range(N_PERM):
        zp = z_vals[:]
        for rk in rec_keys:
            idxs = rec_indices[rk]
            if len(idxs) > 1:
                vals = [z_vals[i] for i in idxs]
                rng_shuf.shuffle(vals)
                for i, v in zip(idxs, vals):
                    zp[i] = v
        shuf_gains.append(lodo_score(events, zp, y_vals)["mean_gain"])

    rng_rot = random.Random(seed + 1)
    rot_gains = []
    for _ in range(N_PERM):
        zp = z_vals[:]
        for rk in rec_keys:
            idxs = rec_indices[rk]
            k = len(idxs)
            if k > 1:
                shift = rng_rot.randrange(k)
                vals = [z_vals[i] for i in idxs]
                vals = vals[shift:] + vals[:shift]
                for i, v in zip(idxs, vals):
                    zp[i] = v
        rot_gains.append(lodo_score(events, zp, y_vals)["mean_gain"])

    shuf_ge = sum(1 for g in shuf_gains if g >= obs_gain)
    rot_ge = sum(1 for g in rot_gains if g >= obs_gain)
    return {
        "shuffle": {
            "n_perm": N_PERM,
            "ge_count": shuf_ge,
            "p_value": (1 + shuf_ge) / (1 + N_PERM),
            "median": quantile(shuf_gains, 0.50),
            "q95": quantile(shuf_gains, 0.95),
        },
        "rotation": {
            "n_perm": N_PERM,
            "ge_count": rot_ge,
            "p_value": (1 + rot_ge) / (1 + N_PERM),
            "median": quantile(rot_gains, 0.50),
            "q95": quantile(rot_gains, 0.95),
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir", type=Path)
    ap.add_argument("--out-json", type=Path, default=Path("experiments/coda-dispersion-following/results.json"))
    args = ap.parse_args()

    verified = verify_inputs(args.data_dir)
    s01_units, flagged, dup_pairs, s01_rows = load_s01(args.data_dir)
    s05_units, s05_rows = load_s05(args.data_dir)

    s01_events, s01_excl, s01_ctx = build_events(s01_units, lambda cs: [1], flagged=flagged)
    s05_events, s05_excl, s05_ctx = build_events(s05_units, lambda cs: sorted({c["role"] for c in cs}))

    z_s01 = [e["z"] for e in s01_events]
    y_s01 = [e["y"] for e in s01_events]
    primary = lodo_score(s01_events, z_s01, y_s01)
    nulls = run_nulls(s01_events, z_s01, y_s01, primary["mean_gain"], seed=SEED)

    # Leave-one-date-out deletions
    dates = sorted({e["group"] for e in s01_events})
    dom_date = max(dates, key=lambda d: primary["by_group"][d]["n"])
    drop_date_results = {}
    for d in dates:
        sub = [e for e in s01_events if e["group"] != d]
        res = lodo_score(sub, [e["z"] for e in sub], [e["y"] for e in sub])
        drop_date_results[d] = {
            "n_events": res["n_events"],
            "mean_gain": res["mean_gain"],
            "rel_pct": res["rel_pct"],
            "pos_dates": res["pos_dates"],
            "pos_betas": res["pos_betas"],
        }

    # Matched time-mirror placebo (past H vs unheard future F)
    mirror_events = [e for e in s01_events if e["z_future"] is not None]
    mirror_past = lodo_score(mirror_events, [e["z"] for e in mirror_events], [e["y"] for e in mirror_events])
    mirror_fut = lodo_score(mirror_events, [e["z_future"] for e in mirror_events], [e["y"] for e in mirror_events])

    # Same-click-count and 5-click subsets
    same_n_events = [e for e in s01_events if e["n_P"] == e["n_H"] == e["n_T"]]
    same_n_res = lodo_score(same_n_events, [e["z"] for e in same_n_events], [e["y"] for e in same_n_events])
    five_events = [e for e in s01_events if e["n_P"] == e["n_H"] == e["n_T"] == 5]
    five_res = lodo_score(five_events, [e["z"] for e in five_events], [e["y"] for e in five_events])

    # Independent S05 transfer (fit on all 7 S01 dates)
    X0_tr = [e["x_base"] for e in s01_events]
    X1_tr = [e["x_base"] + [e["z"]] for e in s01_events]
    b0_full, m0_full, s0_full = fit_ridge(X0_tr, y_s01)
    b1_full, m1_full, s1_full = fit_ridge(X1_tr, y_s01)

    s05_by_rec = defaultdict(list)
    for e in s05_events:
        s05_by_rec[e["rec"]].append(e)
    s05_rec_stats = {}
    all_y5, all_p0_5, all_p1_5 = [], [], []
    for rec in sorted(s05_by_rec):
        evs = s05_by_rec[rec]
        X0_5 = [e["x_base"] for e in evs]
        X1_5 = [e["x_base"] + [e["z"]] for e in evs]
        y5 = [e["y"] for e in evs]
        p0_5 = predict_ridge(X0_5, b0_full, m0_full, s0_full)
        p1_5 = predict_ridge(X1_5, b1_full, m1_full, s1_full)
        all_y5.extend(y5)
        all_p0_5.extend(p0_5)
        all_p1_5.extend(p1_5)
        e0, e1 = mse(y5, p0_5), mse(y5, p1_5)
        s05_rec_stats[rec] = {"n": len(evs), "mse0": e0, "mse1": e1, "gain": e0 - e1}

    qual_recs = [r for r, st in s05_rec_stats.items() if st["n"] >= 10]
    s05_mean_mse0 = sum(s05_rec_stats[r]["mse0"] for r in qual_recs) / len(qual_recs)
    s05_mean_mse1 = sum(s05_rec_stats[r]["mse1"] for r in qual_recs) / len(qual_recs)
    s05_mean_gain = sum(s05_rec_stats[r]["gain"] for r in qual_recs) / len(qual_recs)
    s05_pos_recs = sum(1 for r in qual_recs if s05_rec_stats[r]["gain"] > 0.0)
    s05_pooled_mse0 = mse(all_y5, all_p0_5)
    s05_pooled_mse1 = mse(all_y5, all_p1_5)
    s05_transfer = {
        "full_fit_beta_z": b1_full[-1],
        "n_events": len(s05_events),
        "n_recordings_total": len(s05_rec_stats),
        "n_recordings_ge10": len(qual_recs),
        "mean_mse0": s05_mean_mse0,
        "mean_mse1": s05_mean_mse1,
        "mean_gain": s05_mean_gain,
        "rel_pct": 100.0 * s05_mean_gain / s05_mean_mse0,
        "pos_recordings_ge10": s05_pos_recs,
        "pooled_mse0": s05_pooled_mse0,
        "pooled_mse1": s05_pooled_mse1,
        "pooled_gain": s05_pooled_mse0 - s05_pooled_mse1,
        "by_recording": s05_rec_stats,
    }

    # Planted-effect power check
    planted = {}
    for k in PLANTED_KS:
        yp = [y + k * z for y, z in zip(y_s01, z_s01)]
        pr = lodo_score(s01_events, z_s01, yp)
        pn = run_nulls(s01_events, z_s01, yp, pr["mean_gain"], seed=SEED)
        sub_dom = [i for i, e in enumerate(s01_events) if e["group"] != dom_date]
        pr_nodom = lodo_score([s01_events[i] for i in sub_dom], [z_s01[i] for i in sub_dom], [yp[i] for i in sub_dom])
        pass_a = pr["mean_gain"] > 0.0 and pr["mean_gain"] > pn["shuffle"]["q95"] and pr["mean_gain"] > pn["rotation"]["q95"]
        pass_b = pr["pos_dates"] >= 5
        pass_c = pr["pos_betas"] >= 5
        pass_d = pr_nodom["mean_gain"] > 0.0
        planted[f"{k:.2f}"] = {
            "mean_gain": pr["mean_gain"],
            "rel_pct": pr["rel_pct"],
            "pos_dates": pr["pos_dates"],
            "pos_betas": pr["pos_betas"],
            "p_shuffle": pn["shuffle"]["p_value"],
            "p_rotation": pn["rotation"]["p_value"],
            "nodom_gain": pr_nodom["mean_gain"],
            "passes_abcd": pass_a and pass_b and pass_c and pass_d,
        }

    # Frozen decision rule
    crit_a = (
        primary["mean_gain"] > 0.0
        and primary["mean_gain"] > nulls["shuffle"]["q95"]
        and primary["mean_gain"] > nulls["rotation"]["q95"]
    )
    crit_b = primary["pos_dates"] >= 5
    crit_c = primary["pos_betas"] >= 5
    crit_d = drop_date_results[dom_date]["mean_gain"] > 0.0
    crit_e = mirror_past["mean_gain"] > mirror_fut["mean_gain"]
    crit_s05 = s05_transfer["mean_gain"] > 0.0

    if not crit_a or not crit_b or not crit_e:
        verdict = "NOT_SUPPORTED"
    elif not crit_c or not crit_d or not crit_s05:
        verdict = "INCONCLUSIVE"
    else:
        verdict = "SUPPORTED"

    results = {
        "inputs_sha256": verified,
        "s01_accounting": {
            "rows": dict(s01_rows),
            "dup_pairs": dup_pairs,
            "flagged_rows": len(flagged),
            "context_only_codas": s01_ctx,
            "exclusions": dict(s01_excl),
            "retained": len(s01_events),
        },
        "s05_accounting": {
            "rows": dict(s05_rows),
            "context_only_codas": s05_ctx,
            "exclusions": dict(s05_excl),
            "retained": len(s05_events),
        },
        "primary_s01": primary,
        "nulls_s01": nulls,
        "dominant_date": dom_date,
        "drop_date_lodo": drop_date_results,
        "time_mirror_s01": {
            "n_events": len(mirror_events),
            "past_H": mirror_past,
            "future_F": mirror_fut,
            "past_minus_future_gain": mirror_past["mean_gain"] - mirror_fut["mean_gain"],
        },
        "same_n_subset": same_n_res,
        "five_click_subset": five_res,
        "s05_transfer": s05_transfer,
        "planted_power": planted,
        "criteria": {
            "a_perm_rot": crit_a,
            "b_pos_dates_ge5": crit_b,
            "c_pos_betas_ge5": crit_c,
            "d_drop_dominant_pos": crit_d,
            "e_past_gt_future": crit_e,
            "s05_transfer_pos": crit_s05,
        },
        "verdict": verdict,
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    # Human-readable summary
    print("=== Cross-Whale Within-Coda Rhythmic Dispersion Following ===")
    print(f"VERDICT: {verdict}")
    print(f"S01 rows={s01_rows['total_rows']} (unused={s01_rows['unused_tag_rows']}, dev={s01_rows['dev_tag_rows']}), "
          f"context={s01_ctx}, retained={len(s01_events)}, excl={dict(s01_excl)}, dup_pairs={dup_pairs}")
    print(f"S05 rows={s05_rows['total_rows']}, retained={len(s05_events)}, excl={dict(s05_excl)}")
    print(f"Primary S01 LODO (7 dates, n={primary['n_events']}): "
          f"MSE0={primary['mean_mse0']:.8f}, MSE1={primary['mean_mse1']:.8f}, "
          f"Gain={primary['mean_gain']:+.8f} ({primary['rel_pct']:+.3f}%), "
          f"pos_dates={primary['pos_dates']}/7, pos_betas={primary['pos_betas']}/7")
    print(f"  Shuffle null (1000): median={nulls['shuffle']['median']:+.8f}, q95={nulls['shuffle']['q95']:+.8f}, "
          f"ge={nulls['shuffle']['ge_count']}/1000, p={nulls['shuffle']['p_value']:.4f}")
    print(f"  Rotation null (1000): median={nulls['rotation']['median']:+.8f}, q95={nulls['rotation']['q95']:+.8f}, "
          f"ge={nulls['rotation']['ge_count']}/1000, p={nulls['rotation']['p_value']:.4f}")
    print("Per-date S01 breakdown:")
    for d in dates:
        g = primary["by_group"][d]
        print(f"  {d}: n={g['n']:3d}, MSE0={g['mse0']:.6f}, MSE1={g['mse1']:.6f}, Gain={g['gain']:+.6f}, beta_z={g['beta_z']:+.6f}")
    print(f"Drop dominant ({dom_date}) 6-date LODO: Gain={drop_date_results[dom_date]['mean_gain']:+.8f} "
          f"({drop_date_results[dom_date]['rel_pct']:+.3f}%), pos_dates={drop_date_results[dom_date]['pos_dates']}/6")
    print(f"Time-mirror placebo (n={len(mirror_events)}, {mirror_past['n_groups']} dates): "
          f"Past H Gain={mirror_past['mean_gain']:+.8f} ({mirror_past['rel_pct']:+.3f}%), "
          f"Unheard Future F Gain={mirror_fut['mean_gain']:+.8f} ({mirror_fut['rel_pct']:+.3f}%), "
          f"Diff={mirror_past['mean_gain'] - mirror_fut['mean_gain']:+.8f}")
    print(f"Same-click-count subset (n={same_n_res['n_events']}, {same_n_res['n_groups']} dates): "
          f"Gain={same_n_res['mean_gain']:+.8f} ({same_n_res['rel_pct']:+.3f}%), pos_dates={same_n_res['pos_dates']}/{same_n_res['n_groups']}")
    print(f"5-click subset (n={five_res['n_events']}, {five_res['n_groups']} dates): "
          f"Gain={five_res['mean_gain']:+.8f} ({five_res['rel_pct']:+.3f}%), pos_dates={five_res['pos_dates']}/{five_res['n_groups']}")
    print(f"S05 independent transfer (n={s05_transfer['n_events']}, {s05_transfer['n_recordings_ge10']} recs>=10): "
          f"MSE0={s05_transfer['mean_mse0']:.8f}, MSE1={s05_transfer['mean_mse1']:.8f}, "
          f"Gain={s05_transfer['mean_gain']:+.8f} ({s05_transfer['rel_pct']:+.3f}%), "
          f"pos_recs={s05_transfer['pos_recordings_ge10']}/{s05_transfer['n_recordings_ge10']}, "
          f"pooled_gain={s05_transfer['pooled_gain']:+.8f}")
    print("Planted-effect power check (y' = y + k*z):")
    for k_str, pv in planted.items():
        print(f"  k={k_str}: Gain={pv['mean_gain']:+.8f} ({pv['rel_pct']:+.2f}%), pos_dates={pv['pos_dates']}/7, "
              f"pos_betas={pv['pos_betas']}/7, p_shuf={pv['p_shuffle']:.4f}, p_rot={pv['p_rotation']:.4f}, "
              f"nodom={pv['nodom_gain']:+.8f}, pass_abcd={pv['passes_abcd']}")
    print(f"Criteria: {results['criteria']}")


if __name__ == "__main__":
    main()
