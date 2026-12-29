#!/usr/bin/env python3
"""Standalone stdlib-only independent verification script (zero shared code with score.py).

Re-implements SHA-256 verification, CSV ingestion, cross-tag duplicate screening,
event construction, Cholesky-based ridge regression, LODO evaluation, time-mirror
placebo, subsets, leave-one-date-out deletions, and S05 transfer directly from
plan.md, then compares every scalar metric against results.json.

Usage:
    python3 -I experiments/coda-dispersion-following/check.py /tmp/w2h_data
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

EXPECTED_SHAS = {
    "S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}

TAG_TO_DATE = {
    "106a": "2014-04-16",
    "114b": "2014-04-24",
    "119b": "2014-04-29",
    "061b": "2015-03-02",
    "078a": "2015-03-19",
    "085a": "2015-03-26",
    "090b": "2015-03-31",
}


def digest(fp: Path) -> str:
    return hashlib.sha256(fp.read_bytes()).hexdigest()


def log_ici_sd(gaps: list[float]) -> float | None:
    m = len(gaps)
    if m < 3:
        return None
    lvals = []
    for g in gaps:
        if not (math.isfinite(g) and g > 0.0):
            return None
        lvals.append(math.log(g))
    mean_l = math.fsum(lvals) / m
    return math.sqrt(math.fsum((v - mean_l) ** 2 for v in lvals) / m)


def cholesky_solve(mat: list[list[float]], rhs: list[float]) -> list[float]:
    """Solve SPD system mat * x = rhs via Cholesky decomposition L L^T."""
    n = len(rhs)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            acc = mat[i][j] - math.fsum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                if acc <= 0.0:
                    raise ValueError("Matrix not positive definite")
                L[i][j] = math.sqrt(acc)
            else:
                L[i][j] = acc / L[j][j]
    # Forward substitution L y = rhs
    y = [0.0] * n
    for i in range(n):
        y[i] = (rhs[i] - math.fsum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    # Back substitution L^T x = y
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - math.fsum(L[k][i] * x[k] for k in range(i + 1, n))) / L[i][i]
    return x


def ridge_fit_predict(X_tr, y_tr, X_te, lam=1.0):
    n = len(X_tr)
    p = len(X_tr[0])
    mu = [math.fsum(r[j] for r in X_tr) / n for j in range(p)]
    sd = []
    for j in range(p):
        v = math.fsum((r[j] - mu[j]) ** 2 for r in X_tr) / n
        s = math.sqrt(v)
        sd.append(s if s > 0.0 else 1.0)
    Z_tr = [[1.0] + [(r[j] - mu[j]) / sd[j] for j in range(p)] for r in X_tr]
    dim = p + 1
    G = [[0.0] * dim for _ in range(dim)]
    rhs = [0.0] * dim
    for zi, yi in zip(Z_tr, y_tr):
        for a in range(dim):
            rhs[a] += zi[a] * yi
            for b in range(dim):
                G[a][b] += zi[a] * zi[b]
    for a in range(1, dim):
        G[a][a] += lam
    w = cholesky_solve(G, rhs)
    preds = []
    for r in X_te:
        preds.append(w[0] + math.fsum(w[j + 1] * (r[j] - mu[j]) / sd[j] for j in range(p)))
    return w, preds


def run_lodo(rows, z_key):
    grps = sorted({r["group"] for r in rows})
    res = {}
    for g in grps:
        tr = [r for r in rows if r["group"] != g]
        te = [r for r in rows if r["group"] == g]
        X0_tr = [r["xb"] for r in tr]
        X0_te = [r["xb"] for r in te]
        X1_tr = [r["xb"] + [r[z_key]] for r in tr]
        X1_te = [r["xb"] + [r[z_key]] for r in te]
        y_tr = [r["y"] for r in tr]
        y_te = [r["y"] for r in te]
        _, p0 = ridge_fit_predict(X0_tr, y_tr, X0_te)
        w1, p1 = ridge_fit_predict(X1_tr, y_tr, X1_te)
        e0 = math.fsum((a - b) ** 2 for a, b in zip(y_te, p0)) / len(y_te)
        e1 = math.fsum((a - b) ** 2 for a, b in zip(y_te, p1)) / len(y_te)
        res[g] = (len(te), e0, e1, e0 - e1, w1[-1])
    m0 = math.fsum(v[1] for v in res.values()) / len(grps)
    m1 = math.fsum(v[2] for v in res.values()) / len(grps)
    mg = math.fsum(v[3] for v in res.values()) / len(grps)
    return res, m0, m1, mg


def ingest_s01(path: Path):
    by_day_n = {}
    units = {}
    total = unused = 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for ln, r in enumerate(csv.DictReader(f), 2):
            total += 1
            rec = r["REC"].strip()
            tag = rec[2:6]
            role = int(r["Whale"].strip())
            n = int(r["nClicks"].strip())
            gaps = [float(r[f"ICI{k}"]) for k in range(1, n)]
            if role == 1:
                by_day_n.setdefault((tag[:3], n), []).append((ln, tag, gaps))
            if tag not in TAG_TO_DATE:
                unused += 1
                continue
            s = float(r["TsTo"])
            dur = math.fsum(gaps)
            units.setdefault(rec, []).append({
                "ln": ln, "group": TAG_TO_DATE[tag], "rec": rec, "role": role,
                "n": n, "s": s, "e": s + dur, "dur": dur, "V": log_ici_sd(gaps),
            })
    flagged = set()
    pairs = 0
    for items in by_day_n.values():
        for i in range(len(items)):
            la, ta, ga = items[i]
            for j in range(i + 1, len(items)):
                lb, tb, gb = items[j]
                if ta != tb and len(ga) == len(gb) and all(abs(x - y) <= 0.002 for x, y in zip(ga, gb)):
                    flagged.add(la)
                    flagged.add(lb)
                    pairs += 1
    for u in units.values():
        u.sort(key=lambda c: (c["s"], c["ln"]))
    return units, flagged, pairs, total, unused


def ingest_s05(path: Path):
    units = {}
    total = 0
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for ln, r in enumerate(csv.DictReader(f), 2):
            total += 1
            rec = r["Recording"].strip()
            role = int(r["SegmentWhale"].strip())
            gaps = []
            for k in range(1, 41):
                raw = (r.get(f"ICI{k}") or "").strip()
                val = 0.0 if raw in ("", "NaN", "NA", "#N/A") else float(raw)
                gaps.append(0.0 if math.isnan(val) else val)
            while gaps and gaps[-1] == 0.0:
                gaps.pop()
            s = float(r["TfS"])
            dur = math.fsum(gaps)
            units.setdefault(rec, []).append({
                "ln": ln, "group": rec, "rec": rec, "role": role,
                "n": len(gaps) + 1, "s": s, "e": s + dur, "dur": dur, "V": log_ici_sd(gaps),
            })
    for u in units.values():
        u.sort(key=lambda c: (c["s"], c["ln"]))
    return units, total


def extract_rows(units, only_role1: bool, flagged: set[int]):
    out = []
    excl = {"short_or_invalid_T": 0, "no_prev_B": 0, "no_heard_cue": 0, "duplicate": 0}
    for rec in sorted(units):
        cs = units[rec]
        roles = [1] if only_role1 else sorted({c["role"] for c in cs})
        for b in roles:
            mine = [c for c in cs if c["role"] == b]
            oth = [c for c in cs if c["role"] != b]
            for T in mine:
                if T["V"] is None:
                    excl["short_or_invalid_T"] += 1
                    continue
                ps = [c for c in mine if c["ln"] != T["ln"] and c["V"] is not None and c["e"] <= T["s"] and 0.0 <= T["s"] - c["s"] <= 60.0]
                if not ps:
                    excl["no_prev_B"] += 1
                    continue
                P = max(ps, key=lambda c: (c["s"], c["ln"]))
                hs = [c for c in oth if c["V"] is not None and c["s"] > P["s"] and T["s"] - 10.0 <= c["e"] <= T["s"]]
                if not hs:
                    excl["no_heard_cue"] += 1
                    continue
                H = max(hs, key=lambda c: (c["e"], c["s"], -c["ln"]))
                if P["ln"] in flagged or H["ln"] in flagged or T["ln"] in flagged:
                    excl["duplicate"] += 1
                    continue
                n_oth = sum(1 for c in oth if T["s"] - 10.0 < c["e"] <= T["s"])
                fs = [c for c in oth if c["role"] == H["role"] and c["V"] is not None and T["e"] < c["s"] <= T["e"] + 10.0 and c["ln"] not in flagged]
                F = min(fs, key=lambda c: (c["s"], c["ln"])) if fs else None
                out.append({
                    "group": T["group"], "rec": rec,
                    "n_P": P["n"], "n_H": H["n"], "n_T": T["n"],
                    "y": T["V"] - P["V"],
                    "z": H["V"] - P["V"],
                    "zf": (F["V"] - P["V"]) if F else None,
                    "xb": [P["V"], math.log(P["dur"]), math.log(max(T["s"] - P["s"], 1e-6)), math.log1p(n_oth), float(P["n"]), float(H["n"])],
                })
    return out, excl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir", type=Path)
    ap.add_argument("--results-json", type=Path, default=Path("experiments/coda-dispersion-following/results.json"))
    args = ap.parse_args()

    ref = json.loads(args.results_json.read_text(encoding="utf-8"))
    checks = []

    def cmp_exact(name, a, b):
        ok = (a == b)
        checks.append((name, ok, 0.0 if ok else float("inf")))
        if not ok:
            print(f"MISMATCH {name}: got {a!r}, ref {b!r}")

    def cmp_float(name, a, b, tol=1e-12):
        diff = abs(a - b)
        ok = diff <= tol
        checks.append((name, ok, diff))
        if not ok:
            print(f"MISMATCH {name}: got {a:.15g}, ref {b:.15g}, diff={diff:.3e}")

    for rel, sha in EXPECTED_SHAS.items():
        got = digest(args.data_dir / rel)
        cmp_exact(f"sha256:{rel}", got, sha)

    s01_u, flagged, pairs, s01_tot, s01_unused = ingest_s01(args.data_dir / "S01/sperm-whale-dialogues.csv")
    s05_u, s05_tot = ingest_s05(args.data_dir / "S05/Haifa_annotations.csv")

    s01_rows, s01_ex = extract_rows(s01_u, True, flagged)
    s05_rows, s05_ex = extract_rows(s05_u, False, set())

    cmp_exact("s01_total_rows", s01_tot, ref["s01_accounting"]["rows"]["total_rows"])
    cmp_exact("s01_unused_rows", s01_unused, ref["s01_accounting"]["rows"]["unused_tag_rows"])
    cmp_exact("s01_dup_pairs", pairs, ref["s01_accounting"]["dup_pairs"])
    cmp_exact("s01_retained", len(s01_rows), ref["s01_accounting"]["retained"])
    for k, v in s01_ex.items():
        cmp_exact(f"s01_excl:{k}", v, ref["s01_accounting"]["exclusions"].get(k, 0))
    cmp_exact("s05_total_rows", s05_tot, ref["s05_accounting"]["rows"]["total_rows"])
    cmp_exact("s05_retained", len(s05_rows), ref["s05_accounting"]["retained"])
    for k, v in s05_ex.items():
        cmp_exact(f"s05_excl:{k}", v, ref["s05_accounting"]["exclusions"].get(k, 0))

    # Primary LODO
    by_g, m0, m1, mg = run_lodo(s01_rows, "z")
    cmp_float("primary_mse0", m0, ref["primary_s01"]["mean_mse0"])
    cmp_float("primary_mse1", m1, ref["primary_s01"]["mean_mse1"])
    cmp_float("primary_gain", mg, ref["primary_s01"]["mean_gain"])
    for g, (n, e0, e1, dg, bz) in by_g.items():
        rg = ref["primary_s01"]["by_group"][g]
        cmp_exact(f"date_n:{g}", n, rg["n"])
        cmp_float(f"date_mse0:{g}", e0, rg["mse0"])
        cmp_float(f"date_mse1:{g}", e1, rg["mse1"])
        cmp_float(f"date_gain:{g}", dg, rg["gain"])
        cmp_float(f"date_beta_z:{g}", bz, rg["beta_z"])

    # Drop-one-date LODO
    for d in sorted(by_g):
        sub = [r for r in s01_rows if r["group"] != d]
        _, _, _, dmg = run_lodo(sub, "z")
        cmp_float(f"drop_date_gain:{d}", dmg, ref["drop_date_lodo"][d]["mean_gain"])

    # Time-mirror placebo
    mir = [r for r in s01_rows if r["zf"] is not None]
    cmp_exact("mirror_n", len(mir), ref["time_mirror_s01"]["n_events"])
    _, _, _, mp = run_lodo(mir, "z")
    _, _, _, mf = run_lodo(mir, "zf")
    cmp_float("mirror_past_gain", mp, ref["time_mirror_s01"]["past_H"]["mean_gain"])
    cmp_float("mirror_future_gain", mf, ref["time_mirror_s01"]["future_F"]["mean_gain"])

    # Subsets
    sn = [r for r in s01_rows if r["n_P"] == r["n_H"] == r["n_T"]]
    cmp_exact("same_n_count", len(sn), ref["same_n_subset"]["n_events"])
    _, _, _, sng = run_lodo(sn, "z")
    cmp_float("same_n_gain", sng, ref["same_n_subset"]["mean_gain"])

    fv = [r for r in s01_rows if r["n_P"] == r["n_H"] == r["n_T"] == 5]
    cmp_exact("five_click_count", len(fv), ref["five_click_subset"]["n_events"])
    _, _, _, fvg = run_lodo(fv, "z")
    cmp_float("five_click_gain", fvg, ref["five_click_subset"]["mean_gain"])

    # S05 transfer
    X0_tr = [r["xb"] for r in s01_rows]
    X1_tr = [r["xb"] + [r["z"]] for r in s01_rows]
    y_tr = [r["y"] for r in s01_rows]
    _, p0_5 = ridge_fit_predict(X0_tr, y_tr, [r["xb"] for r in s05_rows])
    w1_full, p1_5 = ridge_fit_predict(X1_tr, y_tr, [r["xb"] + [r["z"]] for r in s05_rows])
    cmp_float("full_fit_beta_z", w1_full[-1], ref["s05_transfer"]["full_fit_beta_z"])

    rec_map = {}
    for r, a, b in zip(s05_rows, p0_5, p1_5):
        rec_map.setdefault(r["rec"], []).append((r["y"], a, b))
    qual = [rc for rc, vals in rec_map.items() if len(vals) >= 10]
    cmp_exact("s05_qual_recs", len(qual), ref["s05_transfer"]["n_recordings_ge10"])
    gains5 = []
    for rc in sorted(qual):
        vals = rec_map[rc]
        e0 = math.fsum((y - a) ** 2 for y, a, _ in vals) / len(vals)
        e1 = math.fsum((y - b) ** 2 for y, _, b in vals) / len(vals)
        gains5.append(e0 - e1)
        cmp_float(f"s05_rec_gain:{rc}", e0 - e1, ref["s05_transfer"]["by_recording"][rc]["gain"])
    cmp_float("s05_mean_gain", math.fsum(gains5) / len(gains5), ref["s05_transfer"]["mean_gain"])

    passed = sum(1 for _, ok, _ in checks if ok)
    total = len(checks)
    max_diff = max(d for _, _, d in checks)
    print(f"Independent stdlib check: {passed}/{total} checks passed, max_abs_diff={max_diff:.3e}")
    if passed != total:
        print("CHECK_FAIL")
        sys.exit(1)
    print("CHECK_PASS")


if __name__ == "__main__":
    main()
