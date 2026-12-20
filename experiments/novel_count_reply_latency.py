"""T-45. Test whether changing click count elicits a faster reply in S01.

Uses only the Python standard library. Pass the S01 CSV from Sharma et al.
(2024) via --dominica. Verifies SHA-256 before reading.
"""
import argparse
import csv
import hashlib
import math
import random
from collections import defaultdict
from pathlib import Path
from statistics import median

S01_SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"

DEV_DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}


def load_rows(path: Path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != S01_SHA256:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {digest}")
    by_rec = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for idx, row in enumerate(csv.DictReader(f), start=2):
            rec = row["REC"]
            tag = rec[:6]
            by_rec[rec].append({
                "line": idx,
                "rec": rec,
                "tag": tag,
                "date": DEV_DATES.get(tag, f"later:{tag}"),
                "is_dev": tag in DEV_DATES,
                "n_clicks": int(row["nClicks"]),
                "duration": float(row["Duration"]),
                "tsto": float(row["TsTo"]),
                "whale": row["Whale"].strip(),
            })
    for rec in by_rec:
        by_rec[rec].sort(key=lambda r: (r["tsto"], r["line"]))
    return by_rec


def build_opportunities(by_rec, dev_only=True, horizon=10.0, lookback=30.0):
    counts = defaultdict(int)
    opps = []
    for rec, rows in sorted(by_rec.items()):
        if dev_only and not rows[0]["is_dev"]:
            continue
        if not dev_only and rows[0]["is_dev"]:
            continue
        counts["total_rows"] += len(rows)
        if len({r["whale"] for r in rows}) < 2:
            counts["excl_single_whale_rec"] += len(rows)
            continue

        last_by_whale = {}
        prev_gap = 0.0
        for i, r in enumerate(rows):
            cur_prev_gap = prev_gap
            if i > 0:
                prev_gap = max(-5.0, min(10.0, r["tsto"] - (rows[i - 1]["tsto"] + rows[i - 1]["duration"])))

            prev_same = last_by_whale.get(r["whale"])
            last_by_whale[r["whale"]] = r

            if prev_same is None or (r["tsto"] - prev_same["tsto"]) > lookback:
                counts["excl_no_prior_same_whale"] += 1
                continue
            if i + 1 >= len(rows):
                counts["excl_no_next"] += 1
                continue
            nxt = rows[i + 1]
            if nxt["whale"] == r["whale"]:
                counts["excl_same_whale_next"] += 1
                continue
            if nxt["tsto"] <= r["tsto"]:
                counts["excl_nonincreasing"] += 1
                continue
            dt = nxt["tsto"] - (r["tsto"] + r["duration"])
            if dt > horizon:
                counts["excl_beyond_horizon"] += 1
                continue

            changed = 1 if r["n_clicks"] != prev_same["n_clicks"] else 0
            opps.append({
                "line": r["line"],
                "rec": rec,
                "tag": r["tag"],
                "date": r["date"],
                "whale": r["whale"],
                "next_whale": nxt["whale"],
                "n_clicks": r["n_clicks"],
                "prev_clicks": prev_same["n_clicks"],
                "duration": r["duration"],
                "prev_gap": cur_prev_gap,
                "changed": changed,
                "dt": dt,
            })
    counts["eligible"] = len(opps)
    return opps, counts


def latency_stats(opps):
    d1 = [o["dt"] for o in opps if o["changed"] == 1]
    d0 = [o["dt"] for o in opps if o["changed"] == 0]
    m1 = sum(d1) / len(d1) if d1 else float("nan")
    m0 = sum(d0) / len(d0) if d0 else float("nan")
    med1 = median(d1) if d1 else float("nan")
    med0 = median(d0) if d0 else float("nan")
    return len(d1), m1, med1, len(d0), m0, med0, m1 - m0


def permutation_test(opps, n_perm=2000, seed=20261220):
    rng = random.Random(seed)
    _, _, _, _, _, _, obs_delta = latency_stats(opps)
    groups = defaultdict(list)
    for idx, o in enumerate(opps):
        groups[(o["rec"], o["whale"])].append(idx)

    dts = [o["dt"] for o in opps]
    ch = [o["changed"] for o in opps]
    n1 = sum(ch)
    n0 = len(ch) - n1

    null_deltas = []
    for _ in range(n_perm):
        perm = ch[:]
        for idxs in groups.values():
            if len(idxs) > 1:
                vals = [perm[i] for i in idxs]
                rng.shuffle(vals)
                for i, v in zip(idxs, vals):
                    perm[i] = v
        s1 = sum(y for y, p in zip(dts, perm) if p == 1)
        s0 = sum(y for y, p in zip(dts, perm) if p == 0)
        null_deltas.append(s1 / n1 - s0 / n0)

    mean_null = sum(null_deltas) / len(null_deltas)
    sd_null = math.sqrt(sum((d - mean_null) ** 2 for d in null_deltas) / len(null_deltas))
    extreme = sum(1 for d in null_deltas if abs(d - mean_null) >= abs(obs_delta - mean_null) - 1e-12)
    p_val = (extreme + 1) / (n_perm + 1)
    return obs_delta, mean_null, sd_null, p_val


def _solve_linear(A, b):
    n = len(b)
    M = [row[:] + [rhs] for row, rhs in zip(A, b)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        if abs(M[col][col]) < 1e-12:
            return [0.0] * n
        for r in range(col + 1, n):
            factor = M[r][col] / M[col][col]
            for c in range(col, n + 1):
                M[r][c] -= factor * M[col][c]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][c] * x[c] for c in range(r + 1, n))) / M[r][r]
    return x


def fit_ridge(X, y, l2=1e-2):
    p = len(X[0])
    A = [[0.0] * p for _ in range(p)]
    b = [0.0] * p
    for xi, yi in zip(X, y):
        for j in range(p):
            b[j] += xi[j] * yi
            for k in range(p):
                A[j][k] += xi[j] * xi[k]
    for j in range(1, p):
        A[j][j] += l2
    A[0][0] += 1e-8
    return _solve_linear(A, b)


def lodo_cv(opps, include_cue=False):
    dates = sorted({o["date"] for o in opps})
    sq_errs, abs_errs, by_date = [], [], {}
    for d in dates:
        train = [o for o in opps if o["date"] != d]
        test = [o for o in opps if o["date"] == d]
        def feats(o):
            base = [1.0, float(o["duration"]), float(o["n_clicks"]), float(o["prev_gap"])]
            return base + ([float(o["changed"])] if include_cue else [])
        w = fit_ridge([feats(o) for o in train], [o["dt"] for o in train])
        preds = [sum(wj * xij for wj, xij in zip(w, feats(o))) for o in test]
        y_te = [o["dt"] for o in test]
        d_sq = [(p - y) ** 2 for p, y in zip(preds, y_te)]
        d_ae = [abs(p - y) for p, y in zip(preds, y_te)]
        sq_errs.extend(d_sq)
        abs_errs.extend(d_ae)
        by_date[d] = (len(test), math.sqrt(sum(d_sq) / len(d_sq)), sum(d_ae) / len(d_ae))
    return math.sqrt(sum(sq_errs) / len(sq_errs)), sum(abs_errs) / len(abs_errs), by_date


def dedup_one_tag_per_date(opps):
    by_dt = defaultdict(list)
    for o in opps:
        by_dt[(o["date"], o["tag"])].append(o)
    best = {}
    for (d, t), items in by_dt.items():
        if d not in best or len(items) > best[d][1]:
            best[d] = (t, len(items))
    return [o for o in opps if best[o["date"]][0] == o["tag"]]


def print_report(label, opps, counts):
    print(f"\n=== {label} ===")
    print("Counts:", dict(counts))
    n1, m1, med1, n0, m0, med0, delta = latency_stats(opps)
    print(f"Changed count: n={n1}, mean={m1:.4f}s (med={med1:.4f}s) | Same count: n={n0}, mean={m0:.4f}s (med={med0:.4f}s) | Delta={delta:+.4f}s")
    obs, m_null, sd_null, p_val = permutation_test(opps)
    print(f"Within-(REC,Whale) perm (2000): obs={obs:+.4f}s, null={m_null:+.4f}s +/- {sd_null:.4f}s, two-sided p={p_val:.4f}")
    r_base, a_base, d_base = lodo_cv(opps, include_cue=False)
    r_cue, a_cue, d_cue = lodo_cv(opps, include_cue=True)
    print(f"LODO-CV RMSE: base={r_base:.5f}s, +cue={r_cue:.5f}s (diff={r_cue - r_base:+.5f}s)")
    print(f"LODO-CV MAE:  base={a_base:.5f}s, +cue={a_cue:.5f}s (diff={a_cue - a_base:+.5f}s)")
    print("By date:")
    for d in sorted({o["date"] for o in opps}):
        sub = [o for o in opps if o["date"] == d]
        dn1, dm1, _, dn0, dm0, _, ddel = latency_stats(sub)
        print(f"  {d}: n={len(sub):4d} | chg {dn1:3d} ({dm1:+.3f}s) vs same {dn0:3d} ({dm0:+.3f}s) | Delta={ddel:+.3f}s | RMSE diff={d_cue[d][1]-d_base[d][1]:+.5f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    args = ap.parse_args()
    by_rec = load_rows(args.dominica)

    dev_opps, dev_counts = build_opportunities(by_rec, dev_only=True, horizon=10.0)
    print_report("PRIMARY: 7 development dates (all tags)", dev_opps, dev_counts)

    dedup_opps = dedup_one_tag_per_date(dev_opps)
    print_report("DEDUPLICATED: 7 development dates (one tag per date)", dedup_opps, {"eligible": len(dedup_opps)})

    nonov_opps = [o for o in dev_opps if o["dt"] >= 0]
    print_report("NON-OVERLAPPING REPLIES (dt >= 0, 7 dev dates)", nonov_opps, {"eligible": len(nonov_opps)})

    later_opps, later_counts = build_opportunities(by_rec, dev_only=False, horizon=10.0)
    print_report("NON-UNSEEN CHECK: 6 later dates (already scored in F04)", later_opps, later_counts)

    print("\n=== COUNTEREXAMPLES (dev dates: changed click count, slow reply >= 5s) ===")
    ce = [o for o in dev_opps if o["changed"] == 1 and o["dt"] >= 5.0]
    ce.sort(key=lambda o: -o["dt"])
    for o in ce[:5]:
        print(f"  line {o['line']} | {o['date']} {o['rec']} | Whale {o['whale']}->{o['next_whale']} | clicks {o['prev_clicks']}->{o['n_clicks']} | dt={o['dt']:.2f}s")


if __name__ == "__main__":
    main()
