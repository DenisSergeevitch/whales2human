"""T-20. Test whether a final-gap slowdown predicts a speaker switch in S01.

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

# Seven development dates from experiments/README.md#which-recordings-count.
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
            n_clicks = int(row["nClicks"])
            duration = float(row["Duration"])
            tsto = float(row["TsTo"])
            whale = row["Whale"].strip()
            icis = [float(row[f"ICI{i}"]) for i in range(1, n_clicks)]
            by_rec[rec].append({
                "line": idx,
                "rec": rec,
                "tag": tag,
                "date": DEV_DATES.get(tag, f"later:{tag}"),
                "is_dev": tag in DEV_DATES,
                "n_clicks": n_clicks,
                "duration": duration,
                "tsto": tsto,
                "whale": whale,
                "icis": icis,
            })
    for rec in by_rec:
        by_rec[rec].sort(key=lambda r: (r["tsto"], r["line"]))
    return by_rec


def build_opportunities(by_rec, dev_only=True, horizon=10.0, ratio_thresh=1.5):
    counts = defaultdict(int)
    opps = []
    for rec, rows in sorted(by_rec.items()):
        if dev_only and not rows[0]["is_dev"]:
            continue
        if not dev_only and rows[0]["is_dev"]:
            continue
        counts["total_rows"] += len(rows)
        whales_in_rec = {r["whale"] for r in rows}
        if len(whales_in_rec) < 2:
            counts["excl_single_whale_rec"] += len(rows)
            continue

        streak = 0
        prev_whale = None
        prev_end = None
        prev_was_switch = 0

        for i, r in enumerate(rows):
            if prev_whale is None or (r["tsto"] - prev_end) > horizon:
                streak = 1
                prev_was_switch = 0
            elif r["whale"] == prev_whale:
                streak += 1
                prev_was_switch = 0
            else:
                streak = 1
                prev_was_switch = 1

            cur_streak = streak
            cur_prev_switch = prev_was_switch
            prev_whale = r["whale"]
            prev_end = r["tsto"] + r["duration"]

            if r["n_clicks"] < 4:
                counts["excl_short_coda"] += 1
                continue
            if min(r["icis"]) <= 0:
                counts["excl_nonpos_ici"] += 1
                continue
            if i + 1 >= len(rows):
                counts["excl_no_next"] += 1
                continue
            nxt = rows[i + 1]
            if nxt["tsto"] <= r["tsto"]:
                counts["excl_simultaneous_or_order"] += 1
                continue
            gap = nxt["tsto"] - (r["tsto"] + r["duration"])
            if gap > horizon:
                counts["excl_beyond_horizon"] += 1
                continue

            ratio = r["icis"][-1] / median(r["icis"][:-1])
            slowdown = 1 if ratio >= ratio_thresh else 0
            switch = 1 if nxt["whale"] != r["whale"] else 0
            opps.append({
                "line": r["line"],
                "rec": rec,
                "tag": r["tag"],
                "date": r["date"],
                "whale": r["whale"],
                "next_whale": nxt["whale"],
                "tsto": r["tsto"],
                "gap": gap,
                "n_clicks": r["n_clicks"],
                "duration": r["duration"],
                "ratio": ratio,
                "slowdown": slowdown,
                "switch": switch,
                "streak": cur_streak,
                "prev_was_switch": cur_prev_switch,
            })
    counts["eligible"] = len(opps)
    return opps, counts


def switch_stats(opps):
    s1 = [o["switch"] for o in opps if o["slowdown"] == 1]
    s0 = [o["switch"] for o in opps if o["slowdown"] == 0]
    p1 = sum(s1) / len(s1) if s1 else float("nan")
    p0 = sum(s0) / len(s0) if s0 else float("nan")
    return len(s1), sum(s1), p1, len(s0), sum(s0), p0, p1 - p0


def permutation_test(opps, n_perm=2000, seed=20261220):
    rng = random.Random(seed)
    _, _, _, _, _, _, obs_delta = switch_stats(opps)
    groups = defaultdict(list)
    for idx, o in enumerate(opps):
        groups[(o["rec"], o["whale"])].append(idx)

    null_deltas = []
    switches = [o["switch"] for o in opps]
    slowdowns = [o["slowdown"] for o in opps]
    n1 = sum(slowdowns)
    n0 = len(slowdowns) - n1

    for _ in range(n_perm):
        perm = slowdowns[:]
        for idxs in groups.values():
            if len(idxs) > 1:
                vals = [perm[i] for i in idxs]
                rng.shuffle(vals)
                for i, v in zip(idxs, vals):
                    perm[i] = v
        sw1 = sum(s for s, p in zip(switches, perm) if p == 1)
        sw0 = sum(s for s, p in zip(switches, perm) if p == 0)
        null_deltas.append(sw1 / n1 - sw0 / n0)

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
    probs = []
    for xi in X:
        z = max(-30.0, min(30.0, sum(wj * xij for wj, xij in zip(w, xi))))
        probs.append(1.0 / (1.0 + math.exp(-z)))
    return probs


def lodo_cv(opps, include_cue=False):
    dates = sorted({o["date"] for o in opps})
    sq_errs = []
    log_losses = []
    by_date = {}
    for d in dates:
        train = [o for o in opps if o["date"] != d]
        test = [o for o in opps if o["date"] == d]
        def feats(o):
            base = [1.0, float(o["streak"]), float(o["prev_was_switch"]),
                    float(o["n_clicks"]), float(o["duration"])]
            return base + ([float(o["slowdown"])] if include_cue else [])
        X_tr = [feats(o) for o in train]
        y_tr = [o["switch"] for o in train]
        X_te = [feats(o) for o in test]
        y_te = [o["switch"] for o in test]
        w = fit_logistic(X_tr, y_tr)
        preds = predict_logistic(X_te, w)
        d_sq = [(p - y) ** 2 for p, y in zip(preds, y_te)]
        d_ll = [-(y * math.log(max(1e-12, p)) + (1 - y) * math.log(max(1e-12, 1 - p)))
                for p, y in zip(preds, y_te)]
        sq_errs.extend(d_sq)
        log_losses.extend(d_ll)
        by_date[d] = (len(test), sum(d_sq) / len(d_sq), sum(d_ll) / len(d_ll))
    return sum(sq_errs) / len(sq_errs), sum(log_losses) / len(log_losses), by_date


def dedup_one_tag_per_date(opps):
    by_date_tag = defaultdict(list)
    for o in opps:
        by_date_tag[(o["date"], o["tag"])].append(o)
    best_tag = {}
    for (d, t), items in by_date_tag.items():
        if d not in best_tag or len(items) > best_tag[d][1]:
            best_tag[d] = (t, len(items))
    return [o for o in opps if best_tag[o["date"]][0] == o["tag"]]


def print_report(label, opps, counts):
    print(f"\n=== {label} ===")
    print("Counts:", dict(counts))
    n1, sw1, p1, n0, sw0, p0, delta = switch_stats(opps)
    print(f"Slowdown (R>=1.5): {sw1}/{n1} ({p1:.4f}) | No slowdown: {sw0}/{n0} ({p0:.4f}) | Delta: {delta:+.4f}")
    obs, m_null, sd_null, p_val = permutation_test(opps)
    print(f"Within-(REC,Whale) perm (2000): obs={obs:+.4f}, null={m_null:+.4f} +/- {sd_null:.4f}, two-sided p={p_val:.4f}")
    b_base, ll_base, d_base = lodo_cv(opps, include_cue=False)
    b_cue, ll_cue, d_cue = lodo_cv(opps, include_cue=True)
    print(f"LODO-CV Brier: base={b_base:.5f}, +cue={b_cue:.5f} (diff={b_cue - b_base:+.5f})")
    print(f"LODO-CV LogLoss: base={ll_base:.5f}, +cue={ll_cue:.5f} (diff={ll_cue - ll_base:+.5f})")
    print("By date:")
    for d in sorted({o["date"] for o in opps}):
        sub = [o for o in opps if o["date"] == d]
        dn1, dsw1, dp1, dn0, dsw0, dp0, ddel = switch_stats(sub)
        print(f"  {d}: n={len(sub):4d} | slow {dsw1:3d}/{dn1:3d} ({dp1:.3f}) vs no {dsw0:3d}/{dn0:3d} ({dp0:.3f}) | Delta={ddel:+.3f} | Brier diff={d_cue[d][1]-d_base[d][1]:+.5f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", type=Path, required=True)
    args = ap.parse_args()
    by_rec = load_rows(args.dominica)

    dev_opps, dev_counts = build_opportunities(by_rec, dev_only=True, horizon=10.0, ratio_thresh=1.5)
    print_report("PRIMARY: 7 development dates (all tags)", dev_opps, dev_counts)

    dedup_opps = dedup_one_tag_per_date(dev_opps)
    print_report("DEDUPLICATED: 7 development dates (one tag per date)", dedup_opps, {"eligible": len(dedup_opps)})

    later_opps, later_counts = build_opportunities(by_rec, dev_only=False, horizon=10.0, ratio_thresh=1.5)
    print_report("NON-UNSEEN CHECK: 6 later dates (already scored in F04)", later_opps, later_counts)

    print("\n=== SENSITIVITY (7 dev dates) ===")
    for r_th in (1.25, 1.5, 2.0):
        for hor in (5.0, 10.0, 20.0):
            s_opps, _ = build_opportunities(by_rec, dev_only=True, horizon=hor, ratio_thresh=r_th)
            n1, sw1, p1, n0, sw0, p0, delta = switch_stats(s_opps)
            _, _, _, p_val = permutation_test(s_opps, n_perm=500)
            print(f"  R>={r_th:.2f}, horizon={hor:4.1f}s: n={len(s_opps):4d} | slow {sw1}/{n1} ({p1:.3f}) vs no {sw0}/{n0} ({p0:.3f}) | Delta={delta:+.4f}, p={p_val:.4f}")

    print("\n=== COUNTEREXAMPLES (dev dates: strong slowdown R>=2.0, same whale continues) ===")
    ce = [o for o in dev_opps if o["ratio"] >= 2.0 and o["switch"] == 0]
    ce.sort(key=lambda o: -o["ratio"])
    for o in ce[:5]:
        print(f"  line {o['line']} | {o['date']} {o['rec']} | Whale {o['whale']}->{o['next_whale']} | nClicks={o['n_clicks']} | R={o['ratio']:.2f} | gap={o['gap']:.2f}s")


if __name__ == "__main__":
    main()
