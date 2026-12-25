"""Post hoc checks after the independent review (written after the frozen result).

Imports the scorer unchanged. Earlier output is unchanged.

R1. Calf-range cue: S = 1 only if a heard coda in (t-10, t] has IPI 0.8-2.0 ms
    (absolute), replacing "signature - 0.6 ms". Same anchors and scoring.
R2. Within-date contrast: baseline fitted on the other dates, then mean
    residual (observed - predicted) for S=1 minus S=0 on each date, with a
    within-date label permutation (999) as a rough guide. Negative = rose more
    than forecast after small callers.
R3. Near-surface floor: depth(t) >= 0.5 m instead of 2 m.
R4. Anchor attrition: heard codas -> anchors after the 30 s gap -> eligible.
R5. S=1 anchors by tag and by distinct small-caller IPI (0.05 ms bins) on 061b.

    python3 -I experiments/small_caller_rise_review.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import small_caller_rise as sc  # noqa: E402


def tags_used(codas, folder):
    out = {}
    for tag in sorted(sc.DATE):
        c = codas.get(tag, [])
        if sum(x["f"] == 1 for x in c) < 10 or sum(x["f"] == 0 for x in c) < 1:
            continue
        rec = sc.load_prh(folder, tag)
        if rec is not None:
            out[tag] = rec
    return out


def report(label, pts):
    res = sc.score(pts)
    g, pn, n, mb = sc.summ(res)
    print(f"{label}: anchors {len(pts)} S1 {sum(p['S'] for p in pts)} scored dates {n} "
          f"gain {g:+.4f} ({pn}/{n})" + ("" if n == 0 else f" beta {sc.coef_all(pts):+.3f} m"))
    for d, v in sc.scored(res).items():
        print(f"   {d}: n={v['n']} S1={v['s1']} gain={v['mb'] - v['mc']:+.4f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    codas = sc.load(a.retag)
    recs = tags_used(codas, a.tags)
    pts = []
    for tag, rec in recs.items():
        pts += sc.build(tag, codas[tag], rec)[0]
    G = sc.summ(sc.score(pts))[0]
    print(f"guard: anchors {len(pts)} S1 {sum(p['S'] for p in pts)} G {G:+.4f}")

    print("\n## R1 calf-range cue (heard IPI 0.8-2.0 ms)")
    q = []
    for tag, rec in recs.items():
        c = codas[tag]
        p, sig = sc.build(tag, c, rec, thr=0.0)
        small_end = np.array(sorted(x["end"] for x in c if x["f"] == 0 and np.isfinite(x["ipi"])
                                    and 0.8 <= x["ipi"] <= 2.0))
        for r in p:
            r["S"] = int(sc.cnt(small_end, r["t"] - sc.CUE_WIN, r["t"]) > 0)
        q += p
    report("calf-range", q)

    print("\n## R2 within-date residual contrast (baseline from other dates)")
    X, y, s, d = sc.arrays(pts)
    rng = np.random.default_rng(sc.SEED + 7)
    for date in sorted(set(d)):
        te = d == date
        n1 = int(s[te].sum())
        if n1 < 3 or te.sum() - n1 < 3:
            continue
        r = y[te] - sc.pred(sc.ols(X[~te], y[~te]), X[te])
        st = s[te]
        diff = r[st == 1].mean() - r[st == 0].mean()
        null = []
        for _ in range(999):
            ps = rng.permutation(st)
            null.append(r[ps == 1].mean() - r[ps == 0].mean())
        p2 = (1 + sum(abs(x) >= abs(diff) for x in null)) / 1000
        print(f"{date}: S1={n1} S0={int(te.sum()) - n1} residual S1-S0 {diff:+.2f} m "
              f"(two-sided permutation p {p2:.3f}; anchors within a date are not independent)")

    print("\n## R3 near-surface floor depth(t) >= 0.5 m")
    old = sc.DLO
    sc.DLO = 0.5
    q = []
    for tag, rec in recs.items():
        q += sc.build(tag, codas[tag], rec)[0]
    sc.DLO = old
    report("floor 0.5 m", q)

    print("\n## R4 anchor attrition")
    nh = sum(sum(x["f"] == 0 for x in codas[t]) for t in recs)
    na = 0
    for tag in recs:
        last = -1e9
        for t in sorted(x["end"] for x in codas[tag] if x["f"] == 0):
            if t >= last + sc.GAP:
                na += 1
                last = t
    print(f"heard codas on used tags {nh}; candidate anchors after the 30 s rule {na}; eligible {len(pts)} "
          f"(dropped for depth outside 2-300 m, missing depth/pitch or prh end: {na - len(pts)})")

    print("\n## R5 S=1 anchors by tag; small-coda IPI clusters on 061b")
    print(dict(Counter(p["tag"] for p in pts if p["S"])))
    sig = float(np.median([x["ipi"] for x in codas["sw061b"] if x["f"] == 1]))
    ip = [round(x["ipi"] / 0.05) * 0.05 for x in codas["sw061b"]
          if x["f"] == 0 and np.isfinite(x["ipi"]) and 0.8 <= x["ipi"] <= sig - 0.6]
    print(f"061b signature {sig:.3f}; small heard codas {len(ip)}; IPI bins: "
          + " ".join(f"{k:.2f}:{v}" for k, v in sorted(Counter(ip).items())))


if __name__ == "__main__":
    main()
