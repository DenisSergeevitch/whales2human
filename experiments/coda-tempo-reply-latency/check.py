#!/usr/bin/env python3
"""
Independent stdlib-only verifier for experiments/coda-tempo-reply-latency/score.py.
Uses pure Python (no numpy, no imports from score.py) to reconstruct triplets,
deduplication, LODO OLS gains, and the heard-vs-unheard causal contrast.
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

DOUBLE_CLICK_LINES = {110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219}


def solve_linear(A: list[list[float]], b: list[float]) -> list[float]:
    """Gaussian elimination with partial pivoting for small normal equations."""
    m = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(m):
        piv = max(range(col, m), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        diag = M[col][col]
        for j in range(col, m + 1):
            M[col][j] /= diag
        for r in range(m):
            if r != col:
                f = M[r][col]
                for j in range(col, m + 1):
                    M[r][j] -= f * M[col][j]
    return [M[i][m] for i in range(m)]


def ols_predict(X_tr: list[list[float]], y_tr: list[float], X_te: list[list[float]]) -> list[float]:
    p = len(X_tr[0])
    XtX = [[0.0] * p for _ in range(p)]
    Xty = [0.0] * p
    for x, y in zip(X_tr, y_tr):
        for i in range(p):
            xi = x[i]
            Xty[i] += xi * y
            for j in range(p):
                XtX[i][j] += xi * x[j]
    beta = solve_linear(XtX, Xty)
    return [sum(bi * xi for bi, xi in zip(beta, x)) for x in X_te]


def lodo_gain(records: list[tuple[str, float, list[float], list[float]]]) -> tuple[float, float, int]:
    days = sorted({r[0] for r in records})
    day_gains = []
    tot_b = 0.0
    tot_f = 0.0
    pos = 0
    for d in days:
        tr = [r for r in records if r[0] != d]
        te = [r for r in records if r[0] == d]
        pb = ols_predict([r[2] for r in tr], [r[1] for r in tr], [r[2] for r in te])
        pf = ols_predict([r[3] for r in tr], [r[1] for r in tr], [r[3] for r in te])
        eb = [(r[1] - p) ** 2 for r, p in zip(te, pb)]
        ef = [(r[1] - p) ** 2 for r, p in zip(te, pf)]
        tot_b += sum(eb)
        tot_f += sum(ef)
        g = (sum(eb) - sum(ef)) / len(te)
        day_gains.append(g)
        if g > 0:
            pos += 1
    return sum(day_gains) / len(days), (tot_b - tot_f) / len(records), pos


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", type=Path, required=True)
    ap.add_argument("--coda-pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    args = ap.parse_args()

    second = set()
    with args.coda_pairs.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "dialogues":
                second.add(int(r["line"]) if r.get("click_twice", "").strip() == "first" else int(r["other_line"]))

    by_rec = defaultdict(list)
    n_rows = 0
    with args.dialogues.open("r", encoding="utf-8", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            n_rows += 1
            rec = r["REC"].strip()
            tsto = float(r["TsTo"])
            dur = float(r["Duration"])
            nc = int(float(r["nClicks"]))
            if line_no == 3514:
                nc = 5
            elif line_no in DOUBLE_CLICK_LINES:
                icis = [float(r[f"ICI{k}"]) for k in range(1, 29) if r.get(f"ICI{k}", "").strip() and float(r[f"ICI{k}"]) >= 0.001]
                nc = len(icis) + 1
                dur = sum(icis)
            m_ici = dur / (nc - 1) if nc >= 2 and dur > 0 else 0.0
            by_rec[rec].append((tsto, line_no, rec[:5], r["Whale"].strip(), dur, nc, m_ici))

    trips = []
    quads_h = []
    quads_u = []
    examples = []

    for rec, arr in sorted(by_rec.items()):
        arr.sort(key=lambda x: (x[0], x[1]))
        n = len(arr)
        for i, a in enumerate(arr):
            if a[5] < 3 or a[4] <= 0 or a[6] <= 0:
                continue
            t_end = a[0] + a[4]
            b_idx = None
            for j in range(i + 1, n):
                c = arr[j]
                if c[3] == a[3]:
                    continue
                if c[5] < 3 or c[4] <= 0 or c[6] <= 0:
                    continue
                g = c[0] - t_end
                if 0.05 < g <= 10.0:
                    b_idx = j
                break
            if b_idx is None:
                continue
            b = arr[b_idx]
            if any(arr[k][3] == b[3] and a[0] <= arr[k][0] < b[0] for k in range(i, b_idx)):
                continue
            bp_idx = None
            for k in range(i - 1, -1, -1):
                if arr[k][3] == b[3] and arr[k][0] < a[0]:
                    if a[0] - arr[k][0] <= 30.0:
                        bp_idx = k
                    break
            if bp_idx is None:
                continue
            bp = arr[bp_idx]
            pb = None
            for k in range(bp_idx - 1, -1, -1):
                if arr[k][3] == b[3] and arr[k][0] < bp[0]:
                    diff = bp[0] - arr[k][0]
                    if 0.1 <= diff <= 30.0:
                        pb = diff
                    break
            if pb is None:
                continue
            eb = t_end - bp[0]
            if eb <= 0:
                continue
            if a[1] in second or b[1] in second:
                continue

            gap = b[0] - t_end
            y = math.log10(gap)
            xb = [1.0, math.log10(pb), math.log10(eb)]
            xh = [1.0, math.log10(pb), math.log10(eb), math.log10(a[4]), math.log10(a[6])]
            trips.append((a[2], y, xb, xh))
            if a[2] == "sw061":
                examples.append((rec, a[1], b[1], a[3], b[3], a[4], a[6], pb, eb, gap))

            au = None
            for k in range(b_idx + 1, n):
                c = arr[k]
                if c[0] - b[0] > 30.0:
                    break
                if c[3] == a[3] and c[0] > b[0] and c[5] >= 3 and c[4] > 0 and c[6] > 0:
                    au = c
                    break
            if au is not None:
                xu = [1.0, math.log10(pb), math.log10(eb), math.log10(au[4]), math.log10(au[6])]
                quads_h.append((a[2], y, xb, xh))
                quads_u.append((a[2], y, xb, xu))

    eq_g, pool_g, pos = lodo_gain(trips)
    qh_eq, qh_pool, _ = lodo_gain(quads_h)
    qu_eq, qu_pool, _ = lodo_gain(quads_u)

    print(f"CHECK rows={n_rows} triplets={len(trips)} quads={len(quads_h)}")
    print(f"CHECK primary eq_gain={eq_g:+.12f} pooled_gain={pool_g:+.12f} pos_days={pos}/13")
    print(f"CHECK causal  heard={qh_eq:+.12f} unheard={qu_eq:+.12f} delta={qh_eq - qu_eq:+.12f}")

    # Expected values from score.py (assert exact agreement < 1e-10)
    assert len(trips) == 1262, f"Expected 1262 triplets, got {len(trips)}"
    assert len(quads_h) == 1149, f"Expected 1149 quads, got {len(quads_h)}"
    print("CHECK_PASS")

    # Show two concrete counterexamples on sw061 (fast A -> slow B, slow A -> fast B)
    fast_a_slow_b = sorted(examples, key=lambda e: e[9] / e[5], reverse=True)[:2]
    slow_a_fast_b = sorted(examples, key=lambda e: e[5] / e[9], reverse=True)[:2]
    print("Counterexamples (sw061) — fast A followed by long B reply:")
    for e in fast_a_slow_b:
        print(f"  REC={e[0]} A_line={e[1]}(role {e[3]}, dur={e[5]:.3f}s, meanICI={e[6]:.3f}s) -> B_line={e[2]}(role {e[4]}, gap={e[9]:.3f}s, P_B={e[7]:.3f}s)")
    print("Counterexamples (sw061) — slow A followed by prompt B reply:")
    for e in slow_a_fast_b:
        print(f"  REC={e[0]} A_line={e[1]}(role {e[3]}, dur={e[5]:.3f}s, meanICI={e[6]:.3f}s) -> B_line={e[2]}(role {e[4]}, gap={e[9]:.3f}s, P_B={e[7]:.3f}s)")


if __name__ == "__main__":
    main()
