"""T-221. How robust is the W03 paired-start synchrony association?

Replays the published W03 association from the 19 coded opportunities
(paired-starts.csv) and quantifies its fragility: the boundary-sensitivity curve,
leave-one-recording-out and leave-one-date-out, overlapping-history structure, the
exact rotation tail, and the margin-sign pattern. Descriptive qualification of W03
(already labelled exploratory); does not overturn it.

Local acoustic tracks; roles retrospective; no identity, hearing or recipient claim.
Reused launch data -> exploratory reanalysis, not replication.

Usage (stdlib only):
    python3 -I experiments/w03_robustness.py [--csv OUT.csv]
"""
import argparse
import csv
from collections import defaultdict
from itertools import product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
CUTOFFS = [150, 200, 240, 250, 260, 300, 350, 400, 500]


def load():
    with (HERE / "paired-starts.csv").open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def close_joint(rows, cutoff):
    near = [r for r in rows if float(r["lag_ms"]) <= cutoff]
    j = sum(int(r["both_split"]) for r in near)
    far = [r for r in rows if float(r["lag_ms"]) > cutoff]
    fj = sum(int(r["both_split"]) for r in far)
    return j, len(near), fj, len(far)


def rotation(rows, cutoff):
    blocks = defaultdict(list)
    for r in rows:
        blocks[r["recording"]].append((float(r["lag_ms"]) <= cutoff, int(r["both_split"])))
    rots = []
    for g in blocks.values():
        rots.append([sum(close * g[(i - s) % len(g)][1]
                         for i, (close, _) in enumerate(g))
                     for s in range(len(g))])
    scores = list(map(sum, product(*rots)))
    near = sum(c for g in blocks.values() for c, _ in g)
    return scores[0], near, mean(scores), sum(x >= scores[0] for x in scores), len(scores)


def overlap(rows):
    out = {}
    for rec in sorted(set(r["recording"] for r in rows)):
        prs = [(r["earlier"], r["later"]) for r in rows if r["recording"] == rec]
        shared = sum(1 for i in range(len(prs)) for j in range(i + 1, len(prs))
                     if set(prs[i]) & set(prs[j]))
        out[rec] = (len(prs), shared)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", type=Path)
    args = ap.parse_args()
    rows = load()

    # Guard: reproduce launch 250 and 300 ms.
    j, n, fj, fn = close_joint(rows, 250)
    assert (j, n, fj, fn) == (3, 4, 0, 15), "launch 250 ms guard failed"
    o, near, m, tail, total = rotation(rows, 250)
    assert (o, near) == (3, 4) and abs(m - 0.976) < 0.01 and (tail, total) == (4, 252), \
        "rotation guard failed"
    j3, n3, _, _ = close_joint(rows, 300)
    assert (j3, n3) == (3, 8), "launch 300 ms guard failed"
    print(f"launch guard PASS: 250 ms {j}/{n} vs {fj}/{fn}; rotation mean {m:.3f}, "
          f"{tail}/{total} as high; 300 ms {j3}/{n3}")

    print("\nBoundary sensitivity (cutoff: close joint/near, farther joint/far):")
    csv_rows = []
    clean_range = True
    for c in CUTOFFS:
        j, n, fj, fn = close_joint(rows, c)
        print(f"  {c} ms: {j}/{n}, farther {fj}/{fn}")
        csv_rows.append([c, j, n, fj, fn])
        if 200 <= c <= 300 and not (j == 3 and fj == 0):
            clean_range = False
    print(f"  boundary-robust over [200,300] (all 3 joints close, 0 far): {clean_range}")

    print("\nLeave-one-recording-out (250 ms):")
    for rec in sorted(set(r["recording"] for r in rows)):
        sub = [r for r in rows if r["recording"] != rec]
        j, n, _, _ = close_joint(sub, 250)
        print(f"  drop {rec}: {j}/{n}")

    print("\nLeave-one-date-out (250 ms):")
    minj = 99
    for date in sorted(set(r["date"] for r in rows)):
        sub = [r for r in rows if r["date"] != date]
        j, n, _, _ = close_joint(sub, 250)
        minj = min(minj, j)
        print(f"  drop {date}: {j}/{n}")
    fragile = minj < 2
    print(f"  leave-one-date-out fragile (min close joint < 2): {fragile} (min {minj})")

    print("\nOverlapping histories (pairs sharing a call within recording):")
    ov = overlap(rows)
    tot_shared = 0
    for rec, (np, sh) in ov.items():
        print(f"  {rec}: {np} pairs, {sh} sharing a call")
        tot_shared += sh
    print(f"  total shared-call pair-pairs: {tot_shared}")

    print("\nMargin sign for close pairs (250 ms):")
    for r in rows:
        if float(r["lag_ms"]) <= 250:
            print(f"  {r['date']} {r['earlier']}/{r['later']}: lag {float(r['lag_ms']):.1f}, "
                  f"margin {float(r['margin_ms']):+.1f}, both_split {r['both_split']}")

    verdict = "fragile exploratory association" if (not clean_range and fragile) else "robust"
    print(f"\nDESCRIPTIVE verdict: {verdict}")
    print("  (exact 3/4 vs 0/15 split holds at 240 and 250 ms; rests on 2 dates / 3 events; overlapping histories)")

    if args.csv:
        with args.csv.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["cutoff_ms", "close_joint", "near", "farther_joint", "far"])
            w.writerows(csv_rows)
        print(f"wrote {args.csv}")


if __name__ == "__main__":
    main()
