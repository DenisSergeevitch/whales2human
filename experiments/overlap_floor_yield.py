"""T-35. Test whether overlapping another whale's coda predicts floor yielding in S01.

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


def build_opportunities(by_rec, dev_only=True, horizon=10.0):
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

        streak = 0
        prev_whale = None
        prev_end = None
        streaks = []
        for r in rows:
            if prev_whale is None or (r["tsto"] - prev_end) > horizon:
                streak = 1
            elif r["whale"] == prev_whale:
                streak += 1
            else:
                streak = 1
            streaks.append(streak)
            prev_whale = r["whale"]
            prev_end = r["tsto"] + r["duration"]

        for i in range(1, len(rows)):
            A = rows[i - 1]
            B = rows[i]
            if B["whale"] == A["whale"]:
                counts["excl_same_whale_entry"] += 1
                continue
            if B["tsto"] <= A["tsto"]:
                counts["excl_nonincreasing_ab"] += 1
                continue
            gap_ab = B["tsto"] - (A["tsto"] + A["duration"])
            if gap_ab > horizon:
                counts["excl_ab_beyond_horizon"] += 1
                continue
            if i + 1 >= len(rows):
                counts["excl_no_next_c"] += 1
                continue
            C = rows[i + 1]
            if C["tsto"] <= B["tsto"]:
                counts["excl_nonincreasing_bc"] += 1
                continue
            gap_bc = C["tsto"] - (B["tsto"] + B["duration"])
            if gap_bc > horizon:
                counts["excl_bc_beyond_horizon"] += 1
                continue

            overlap = 1 if B["tsto"] < (A["tsto"] + A["duration"]) else 0
            floor_kept = 1 if C["whale"] == B["whale"] else 0
            opps.append({
                "line_a": A["line"],
                "line_b": B["line"],
                "line_c": C["line"],
                "rec": rec,
                "tag": B["tag"],
                "date": B["date"],
                "whale_a": A["whale"],
                "whale_b": B["whale"],
                "whale_c": C["whale"],
                "gap_ab": gap_ab,
                "gap_bc": gap_bc,
                "b_clicks": B["n_clicks"],
                "b_dur": B["duration"],
                "a_dur": A["duration"],
                "a_streak": streaks[i - 1],
                "overlap": overlap,
                "floor_kept": floor_kept,
            })
    counts["eligible"] = len(opps)
    return opps, counts


def kept_stats(opps):
    k1 = [o["floor_kept"] for o in opps if o["overlap"] == 1]
    k0 = [o["floor_kept"] for o in opps if o["overlap"] == 0]
    p1 = sum(k1) / len(k1) if k1 else float("nan")
    p0 = sum(k0) / len(k0) if k0 else float("nan")
    return len(k1), sum(k1), p1, len(k0), sum(k0), p0, p1 - p0


def permutation_test(opps, n_perm=2000, seed=20261220):
    rng = random.Random(seed)
    _, _, _, _, _, _, obs_delta = kept_stats(opps)
    groups = defaultdict(list)
    for idx, o in enumerate(opps):
        groups[(o["rec"], o["whale_b"])].append(idx)

    kept = [o["floor_kept"] for o in opps]
    ov = [o["overlap"] for o in opps]
    n1 = sum(ov)
    n0 = len(ov) - n1

    null_deltas = []
    for _ in range(n_perm):
        perm = ov[:]
        for idxs in groups.values():
            if len(idxs) > 1:
                vals = [perm[i] for i in idxs]
                rng.shuffle(vals)
                for i, v in zip(idxs, vals):
                    perm[i] = v
        k1 = sum(y for y, p in zip(kept, perm) if p == 1)
        k0 = sum(y for y, p in zip(kept, perm) if p == 0)
        null_deltas.append(k1 / n1 - k0 / n0)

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


def fit_logistic(X, y, l2=1e-4, max_iter=25):
    p = len(X[0])
    w = [0.0] * p
    for _ in range(max_iter):
        grad = [0.0] * p
        H = [[0.0] * p for _ in range(p)]
        for xi, yi in zip(X, y):
            z = max(-30.0, min(30.0, sum(wj * xij for wj, xij in zip(w, xi))))
            prob = 1.0 / (1.0 + math.exp(-z))
            err = prob - yi
            wt = prob * (1.0 - prob)
            for j in range(p):
                grad[j] += err * xi[j]
                for k in range(p):
                    H[j][k] += wt * xi[j] * xi[k]
        for j in range(1, p):
            grad[j] += l2 * w[j]
            H[j][j] += l2
        H[0][0] += 1e-8
        step = _solve_linear(H, grad)
        w = [wj - sj for wj, sj in zip(w, step)]
        if max(abs(s) for s in step) < 1e-7:
            break
    return w


def predict_logistic(X, w):
    return [1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, sum(wj * xij for wj, xij in zip(w, xi)))))) for xi in X]


def lodo_cv(opps, include_cue=False):
    dates = sorted({o["date"] for o in opps})
    sq_errs, log_losses, by_date = [], [], {}
    for d in dates:
        train = [o for o in opps if o["date"] != d]
        test = [o for o in opps if o["date"] == d]
        def feats(o):
            base = [1.0, float(o["b_clicks"]), float(o["b_dur"]),
                    float(o["a_dur"]), float(o["a_streak"])]
            return base + ([float(o["overlap"])] if include_cue else [])
        w = fit_logistic([feats(o) for o in train], [o["floor_kept"] for o in train])
        preds = predict_logistic([feats(o) for o in test], w)
        y_te = [o["floor_kept"] for o in test]
        d_sq = [(p - y) ** 2 for p, y in zip(preds, y_te)]
        d_ll = [-(y * math.log(max(1e-12, p)) + (1 - y) * math.log(max(1e-12, 1 - p))) for p, y in zip(preds, y_te)]
        sq_errs.extend(d_sq)
        log_losses.extend(d_ll)
        by_date[d] = (len(test), sum(d_sq) / len(d_sq), sum(d_ll) / len(d_ll))
    return sum(sq_errs) / len(sq_errs), sum(log_losses) / len(log_losses), by_date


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
    n1, k1, p1, n0, k0, p0, delta = kept_stats(opps)
    print(f"Overlap: {k1}/{n1} ({p1:.4f}) | No overlap: {k0}/{n0} ({p0:.4f}) | Delta: {delta:+.4f}")
    obs, m_null, sd_null, p_val = permutation_test(opps)
    print(f"Within-(REC,Whale_B) perm (2000): obs={obs:+.4f}, null={m_null:+.4f} +/- {sd_null:.4f}, two-sided p={p_val:.4f}")
    b_base, ll_base, d_base = lodo_cv(opps, include_cue=False)
    b_cue, ll_cue, d_cue = lodo_cv(opps, include_cue=True)
    print(f"LODO-CV Brier: base={b_base:.5f}, +cue={b_cue:.5f} (diff={b_cue - b_base:+.5f})")
    print(f"LODO-CV LogLoss: base={ll_base:.5f}, +cue={ll_cue:.5f} (diff={ll_cue - ll_base:+.5f})")
    print("By date:")
    for d in sorted({o["date"] for o in opps}):
        sub = [o for o in opps if o["date"] == d]
        dn1, dk1, dp1, dn0, dk0, dp0, ddel = kept_stats(sub)
        print(f"  {d}: n={len(sub):4d} | ov {dk1:3d}/{dn1:3d} ({dp1:.3f}) vs no {dk0:3d}/{dn0:3d} ({dp0:.3f}) | Delta={ddel:+.3f} | Brier diff={d_cue[d][1]-d_base[d][1]:+.5f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    args = ap.parse_args()
    by_rec = load_rows(args.dominica)

    dev_opps, dev_counts = build_opportunities(by_rec, dev_only=True, horizon=10.0)
    print_report("PRIMARY: 7 development dates (all tags)", dev_opps, dev_counts)

    dedup_opps = dedup_one_tag_per_date(dev_opps)
    print_report("DEDUPLICATED: 7 development dates (one tag per date)", dedup_opps, {"eligible": len(dedup_opps)})

    later_opps, later_counts = build_opportunities(by_rec, dev_only=False, horizon=10.0)
    print_report("NON-UNSEEN CHECK: 6 later dates (already scored in F04)", later_opps, later_counts)

    print("\n=== SENSITIVITY (7 dev dates) ===")
    for hor in (5.0, 10.0, 20.0):
        s_opps, _ = build_opportunities(by_rec, dev_only=True, horizon=hor)
        n1, k1, p1, n0, k0, p0, delta = kept_stats(s_opps)
        _, _, _, p_val = permutation_test(s_opps, n_perm=500)
        print(f"  horizon={hor:4.1f}s: n={len(s_opps):4d} | ov {k1}/{n1} ({p1:.3f}) vs no {k0}/{n0} ({p0:.3f}) | Delta={delta:+.4f}, p={p_val:.4f}")

    print("\n=== FALSIFICATION CHECK: non-overlapping BC (gap_bc >= 0, where B can physically speak next) ===")
    bc_nonov = [o for o in dev_opps if o["gap_bc"] >= 0]
    n1, k1, p1, n0, k0, p0, delta = kept_stats(bc_nonov)
    ov_bc_when_ov = sum(1 for o in dev_opps if o["overlap"] == 1 and o["gap_bc"] < 0)
    ov_bc_when_no = sum(1 for o in dev_opps if o["overlap"] == 0 and o["gap_bc"] < 0)
    print(f"  BC overlaps excluded (impossible for B to self-overlap): {ov_bc_when_ov} after overlap, {ov_bc_when_no} after non-overlap")
    print(f"  Conditioned on gap_bc >= 0 (n={len(bc_nonov)}): ov {k1}/{n1} ({p1:.4f}) vs no_ov {k0}/{n0} ({p0:.4f}) | Delta={delta:+.4f}")

    print("\n=== COUNTEREXAMPLES (dev dates: strong overlap, A or other whale replies immediately) ===")
    ce = [o for o in dev_opps if o["overlap"] == 1 and o["floor_kept"] == 0]
    ce.sort(key=lambda o: o["gap_ab"])
    for o in ce[:5]:
        print(f"  lines {o['line_a']}->{o['line_b']}->{o['line_c']} | {o['date']} {o['rec']} | {o['whale_a']}->{o['whale_b']}->{o['whale_c']} | overlap={-o['gap_ab']:.2f}s | reply_gap={o['gap_bc']:.2f}s")


if __name__ == "__main__":
    main()
