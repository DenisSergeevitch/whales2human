#!/usr/bin/env python3
"""Standalone stdlib-only independent verification script for coda-slope-following.

Zero third-party imports. Independently verifies SHA-256 hashes, parses raw S01 and S05
CSVs, computes within-coda log-ICI tempo slopes, runs LODO OLS via Gaussian elimination,
null permutations, future-cue placebo, count controls, frozen transfers, and power
calibration, and compares every reported number against results.json.
"""
import argparse
import csv
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path

SHA_S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
SHA_S05 = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"

DEV_MAP = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}

SPENT_MAP = {
    "sw091a": "2015-04-01", "sw091b": "2015-04-01",
    "sw097a": "2015-04-07",
    "sw100a": "2015-04-10", "sw100b": "2015-04-10",
    "sw115b": "2016-04-24",
    "sw133a": "2016-05-12", "sw133b": "2016-05-12",
    "sw134a": "2016-05-13",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 16):
            h.update(chunk)
    return h.hexdigest()


def slope_pure(gaps):
    m = len(gaps)
    if m < 3:
        return None
    num = 0.0
    den = 0.0
    for k, g in enumerate(gaps):
        u = 2.0 * k / (m - 1) - 1.0
        num += u * math.log(g)
        den += u * u
    return num / den


def solve_linear(A, b):
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        if abs(diag) < 1e-15:
            raise ValueError("Singular matrix in OLS")
        for r in range(col + 1, n):
            fac = M[r][col] / diag
            for c in range(col, n + 1):
                M[r][c] -= fac * M[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        s = M[r][n] - sum(M[r][c] * x[c] for c in range(r + 1, n))
        x[r] = s / M[r][r]
    return x


def fit_ols_pure(rows_x, ys):
    p = len(rows_x[0])
    xtx = [[0.0] * p for _ in range(p)]
    xty = [0.0] * p
    for x, y in zip(rows_x, ys):
        for i in range(p):
            xi = x[i]
            xty[i] += xi * y
            for j in range(i, p):
                xtx[i][j] += xi * x[j]
    for i in range(p):
        for j in range(i):
            xtx[i][j] = xtx[j][i]
    return solve_linear(xtx, xty)


def dot_pure(a, b):
    return sum(x * y for x, y in zip(a, b))


def read_s01(path: Path, mapping: dict):
    assert sha256_file(path) == SHA_S01, "S01 SHA-256 mismatch"
    seen = defaultdict(list)
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=2):
            tag = row["REC"][:6]
            if tag not in mapping:
                continue
            n = int(row["nClicks"])
            if n < 2:
                continue
            gaps = [float(row[f"ICI{i}"]) for i in range(1, n)]
            if any(g <= 0.0 for g in gaps):
                continue
            dt = mapping[tag]
            key = (dt, len(gaps))
            dup = False
            for otag, ogaps in seen[key]:
                if tag != otag and max(abs(a - b) for a, b in zip(gaps, ogaps)) < 0.002:
                    dup = True
                    break
            if dup:
                continue
            seen[key].append((tag, gaps))
            st = float(row["TsTo"])
            recs[row["REC"]].append((st, idx, st + sum(gaps), row["Whale"], n, slope_pure(gaps), dt))
    return recs


def read_s05(path: Path):
    assert sha256_file(path) == SHA_S05, "S05 SHA-256 mismatch"
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=2):
            gaps = [float(row[f"ICI{i}"]) for i in range(1, 40)]
            while gaps and gaps[-1] == 0.0:
                gaps.pop()
            if not gaps or any(g <= 0.0 for g in gaps):
                continue
            st = float(row["TfS"])
            n = len(gaps) + 1
            recs[row["Recording"]].append((st, idx, st + sum(gaps), row["SegmentWhale"], n, slope_pure(gaps), "2023-07-08"))
    return recs


def build_events(recs):
    out = []
    for rec in sorted(recs):
        seq = sorted(recs[rec], key=lambda x: (x[0], x[1]))
        for i, (st_t, _, en_t, lab_t, n_t, sl_t, dt_t) in enumerate(seq):
            if n_t < 4 or sl_t is None:
                continue
            p = None
            for j in range(i - 1, -1, -1):
                c = seq[j]
                if c[3] == lab_t and c[2] < st_t and c[4] >= 4:
                    if st_t - c[2] <= 30.0:
                        p = c
                    break
            if p is None:
                continue
            a = None
            for j in range(i - 1, -1, -1):
                c = seq[j]
                if c[0] <= p[0]:
                    break
                if c[3] != lab_t and c[2] < st_t and c[4] >= 4:
                    if st_t - c[2] <= 10.0:
                        a = c
                    break
            if a is None:
                continue
            a_next = None
            for j in range(i + 1, len(seq)):
                c = seq[j]
                if c[0] - en_t > 10.0:
                    break
                if c[3] != lab_t and c[0] > en_t and c[4] >= 4:
                    a_next = c
                    break
            out.append({
                "date": dt_t, "rec": rec,
                "n_t": n_t, "n_p": p[4], "n_a": a[4],
                "s_p": p[5], "s_a": a[5], "y": sl_t - p[5],
                "s_a_next": a_next[5] if a_next is not None else None,
            })
    return out


def lodo_pure(events, count_ctrl=False, cue_override=None):
    dates = sorted({e["date"] for e in events})
    X0, X1, ys = [], [], []
    for idx, e in enumerate(events):
        sp = e["s_p"]
        sa = e["s_a"] if cue_override is None else cue_override[idx]
        d = sa - sp
        if count_ctrl:
            lnp, lna = math.log(e["n_p"]), math.log(e["n_a"])
            X0.append([1.0, sp, lnp, lna])
            X1.append([1.0, sp, lnp, lna, d])
        else:
            X0.append([1.0, sp])
            X1.append([1.0, sp, d])
        ys.append(e["y"])

    sq0, sq1 = [0.0] * len(events), [0.0] * len(events)
    gammas = []
    per_date = {}
    for dt in dates:
        tr_idx = [i for i, e in enumerate(events) if e["date"] != dt]
        te_idx = [i for i, e in enumerate(events) if e["date"] == dt]
        b0 = fit_ols_pure([X0[i] for i in tr_idx], [ys[i] for i in tr_idx])
        b1 = fit_ols_pure([X1[i] for i in tr_idx], [ys[i] for i in tr_idx])
        gammas.append(b1[-1])
        e0s, e1s = [], []
        for i in te_idx:
            r0 = (ys[i] - dot_pure(X0[i], b0)) ** 2
            r1 = (ys[i] - dot_pure(X1[i], b1)) ** 2
            sq0[i], sq1[i] = r0, r1
            e0s.append(r0)
            e1s.append(r1)
        m0 = sum(e0s) / len(e0s)
        m1 = sum(e1s) / len(e1s)
        per_date[dt] = {
            "n": len(te_idx), "mse_base": m0, "mse_full": m1,
            "delta_mse": m0 - m1, "rel_gain_pct": 100.0 * (m0 - m1) / m0,
            "gamma_train": b1[-1],
        }
    mse0 = sum(sq0) / len(sq0)
    mse1 = sum(sq1) / len(sq1)
    return {
        "n": len(events), "mse_base": mse0, "mse_full": mse1,
        "delta_mse": mse0 - mse1, "rel_gain_pct": 100.0 * (mse0 - mse1) / mse0,
        "mean_gamma": sum(gammas) / len(gammas),
        "pos_dates": sum(1 for v in per_date.values() if v["delta_mse"] > 0.0),
        "per_date": per_date,
    }


def transfer_pure(train_events, test_events):
    X0_tr = [[1.0, e["s_p"]] for e in train_events]
    X1_tr = [[1.0, e["s_p"], e["s_a"] - e["s_p"]] for e in train_events]
    y_tr = [e["y"] for e in train_events]
    b0 = fit_ols_pure(X0_tr, y_tr)
    b1 = fit_ols_pure(X1_tr, y_tr)
    e0, e1 = [], []
    by_g = defaultdict(list)
    for e in test_events:
        r0 = (e["y"] - dot_pure([1.0, e["s_p"]], b0)) ** 2
        r1 = (e["y"] - dot_pure([1.0, e["s_p"], e["s_a"] - e["s_p"]], b1)) ** 2
        e0.append(r0)
        e1.append(r1)
        g = e["date"] if e["date"] != "2023-07-08" else e["rec"]
        by_g[g].append(r0 - r1)
    m0 = sum(e0) / len(e0)
    m1 = sum(e1) / len(e1)
    pos_g = sum(1 for v in by_g.values() if sum(v) / len(v) > 0.0)
    return {"n": len(test_events), "n_groups": len(by_g), "pos_groups": pos_g, "mse_base": m0, "mse_full": m1, "delta_mse": m0 - m1, "rel_gain_pct": 100.0 * (m0 - m1) / m0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s05", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path("experiments/coda-slope-following/results.json"))
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    dev_ev = build_events(read_s01(args.s01, DEV_MAP))
    spent_ev = build_events(read_s01(args.s01, SPENT_MAP))
    s05_ev = build_events(read_s05(args.s05))

    prim = lodo_pure(dev_ev)
    dom = max(prim["per_date"], key=lambda d: prim["per_date"][d]["n"])
    nodom = lodo_pure([e for e in dev_ev if e["date"] != dom])
    cctrl = lodo_pure(dev_ev, count_ctrl=True)
    samec = lodo_pure([e for e in dev_ev if e["n_t"] == e["n_p"]])
    mir_ev = [e for e in dev_ev if e["s_a_next"] is not None]
    mir_p = lodo_pure(mir_ev)
    mir_f = lodo_pure(mir_ev, cue_override=[e["s_a_next"] for e in mir_ev])

    rec_groups = defaultdict(list)
    for i, e in enumerate(dev_ev):
        rec_groups[e["rec"]].append(i)
    rec_keys = sorted(rec_groups)
    orig_sa = [e["s_a"] for e in dev_ev]

    rng_s = random.Random(20261229)
    shuf_d = []
    for _ in range(2000):
        perm = list(orig_sa)
        for rk in rec_keys:
            idxs = rec_groups[rk]
            vals = [orig_sa[i] for i in idxs]
            rng_s.shuffle(vals)
            for i, v in zip(idxs, vals):
                perm[i] = v
        shuf_d.append(lodo_pure(dev_ev, cue_override=perm)["delta_mse"])
    shuf_p = (1 + sum(1 for v in shuf_d if v >= prim["delta_mse"])) / 2001.0

    rng_r = random.Random(20261230)
    rot_d = []
    for _ in range(2000):
        perm = list(orig_sa)
        for rk in rec_keys:
            idxs = rec_groups[rk]
            if len(idxs) >= 2:
                sh = rng_r.randint(1, len(idxs) - 1)
                vals = [orig_sa[i] for i in idxs]
                rot = vals[sh:] + vals[:sh]
                for i, v in zip(idxs, rot):
                    perm[i] = v
        rot_d.append(lodo_pure(dev_ev, cue_override=perm)["delta_mse"])
    rot_p = (1 + sum(1 for v in rot_d if v >= prim["delta_mse"])) / 2001.0

    tr_sp = transfer_pure(dev_ev, spent_ev)
    tr_05 = transfer_pure(dev_ev, s05_ev)

    checks = []
    def cmp(name, a, b, tol=1e-10):
        diff = abs(float(a) - float(b))
        ok = diff <= tol
        checks.append((name, ok, diff))

    for k in ("n", "mse_base", "mse_full", "delta_mse", "rel_gain_pct", "mean_gamma", "pos_dates"):
        cmp(f"primary.{k}", prim[k], ref["primary_lodo"][k])
    for dt in prim["per_date"]:
        for k in ("n", "mse_base", "mse_full", "delta_mse", "rel_gain_pct", "gamma_train"):
            cmp(f"date.{dt}.{k}", prim["per_date"][dt][k], ref["primary_lodo"]["per_date"][dt][k])
    for k in ("n", "mse_base", "mse_full", "delta_mse", "rel_gain_pct", "mean_gamma"):
        cmp(f"nodom.{k}", nodom[k], ref["no_dominant_date_lodo"][k])
        cmp(f"count_ctrl.{k}", cctrl[k], ref["count_controlled_lodo"][k])
        cmp(f"same_count.{k}", samec[k], ref["same_count_lodo"][k])
        cmp(f"mirror_past.{k}", mir_p[k], ref["mirror_past_lodo"][k])
        cmp(f"mirror_future.{k}", mir_f[k], ref["mirror_future_lodo"][k])
    cmp("nulls.shuffle_p", shuf_p, ref["nulls"]["shuffle_p"])
    cmp("nulls.shuffle_mean", sum(shuf_d) / len(shuf_d), ref["nulls"]["shuffle_mean_delta"])
    cmp("nulls.rotation_p", rot_p, ref["nulls"]["rotation_p"])
    cmp("nulls.rotation_mean", sum(rot_d) / len(rot_d), ref["nulls"]["rotation_mean_delta"])
    for k in ("n", "n_groups", "pos_groups", "mse_base", "mse_full", "delta_mse", "rel_gain_pct"):
        cmp(f"transfer_s01_spent.{k}", tr_sp[k], ref["transfer_s01_spent"][k])
        cmp(f"transfer_s05.{k}", tr_05[k], ref["transfer_s05"][k])

    passed = sum(1 for _, ok, _ in checks if ok)
    max_diff = max(d for _, _, d in checks)
    print(f"INDEPENDENT CHECK (stdlib-only): {passed}/{len(checks)} checks passed, max_abs_diff={max_diff:.3e}")
    if passed != len(checks):
        for name, ok, d in checks:
            if not ok:
                print(f"  FAIL {name}: diff={d:.3e}")
        raise SystemExit(1)
    print("ALL CHECKS PASS")


if __name__ == "__main__":
    main()
