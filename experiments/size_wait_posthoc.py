#!/usr/bin/env python3
"""After the scored run of size_wait.py: how wide is the null, and what could it have found?

Nothing here was in the plan. The frozen scorer and its reading are untouched.

1. The raw silences by class, pooled, as a description.
2. A 95% interval for each score, by inverting the date-level sign-flip test.
3. Planted effects on the real codas. The two silences of each coda are
   reassigned at random among the codas of the same role in the same
   recording, which removes any real relation to size and keeps the lengths,
   the dates and their imbalance. Then the other role is made to start
   sooner or later after long codas by a stated amount, and the frozen
   reading is taken. The share of runs that find the effect is its
   detection rate on this table.

    python3 -I experiments/size_wait_posthoc.py --dialogues "$D/S01/sperm-whale-dialogues.csv"
"""
from __future__ import annotations

import argparse
import os
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I drops the script folder
import size_wait as sw  # noqa: E402

RUNS = 300
EFFECTS = (0.0, 0.5, 1.0, 2.0, -0.5, -1.0, -2.0)   # seconds sooner after long codas


def interval(pairs):
    """Values of a common shift that the sign-flip test does not reject at 0.05."""
    pairs = [(x, w) for x, w in pairs if w > 0 and x == x]
    centre = sum(x * w for x, w in pairs) / sum(w for _, w in pairs)

    def kept(theta):
        return sw.sign_flip([(x - theta, w) for x, w in pairs])[1] >= sw.ALPHA

    ends = []
    for step in (-1, 1):
        lo, hi = centre, centre + step * 20.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if kept(mid) else (lo, mid)
        ends.append(lo)
    return centre, ends[0], ends[1]


def intervals(items):
    s = sw.score(items)
    f, b, o = s["fwd"], s["bwd"], s["onset"]
    both = [d for d in f if f[d][1] > 0 and b[d][1] > 0]
    rows = (("forward, from the end of p", [(v[0], v[1]) for v in f.values()]),
            ("forward, from the start of p", [(v[0], v[1]) for v in o.values()]),
            ("backward", [(v[0], v[1]) for v in b.values()]),
            ("D", [(f[d][0] - b[d][0], (f[d][1] + b[d][1]) / 2) for d in both]))
    print("95% intervals from the date-level sign-flip test, seconds")
    for name, pairs in rows:
        c, lo, hi = interval(pairs)
        print(f"  {name:<30}{c:>+7.3f}   {lo:>+7.3f} to {hi:>+7.3f}")


def planted(items, runs, seed):
    cells = defaultdict(list)
    for i, x in enumerate(items):
        cells[(x["rec"], x["role"])].append(i)
    print(f"\nplanted effects, {runs} runs each (seconds sooner after long codas; negative is later)")
    print(f"  {'effect':>7}  {'forward p < 0.05':>17}  {'reads: size predicts the next start':>36}")
    for k, effect in enumerate(EFFECTS):
        rng = random.Random(seed + k)
        sig, told = 0, Counter()
        for _ in range(runs):
            made = [dict(x) for x in items]
            for idx in cells.values():
                pairs = [(items[i]["gp"], items[i]["gm"]) for i in idx]
                rng.shuffle(pairs)
                for i, (gp, gm) in zip(idx, pairs):
                    made[i]["gp"], made[i]["gm"] = gp, gm
            for x in made:
                if x["long"]:
                    x["gp"] = max(0.0, x["gp"] - effect)
            s = sw.score(made)
            sig += s["pf"] < sw.ALPHA
            told[sw.reading(s)] += 1
        hit = told["size predicts the next start and not the previous one"]
        print(f"  {effect:>+7.1f}  {sig:>10} of {runs}  {hit:>29} of {runs}")


def describe(items):
    print("the silences themselves, seconds (mean, median)")
    for name, key in (("after p, G+", "gp"), ("before p, G-", "gm")):
        for label, flag in (("long", True), ("short", False)):
            v = sorted(x[key] for x in items if x["long"] == flag)
            print(f"  {name:<14}{label:<6}{len(v):>4} codas  {sum(v) / len(v):>6.2f}  {sw.median(v):>6.2f}")
    v = sorted(x["dur"] for x in items)
    print(f"  coda length          {len(v):>4} codas  {sum(v) / len(v):>6.2f}  {sw.median(v):>6.2f}\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--runs", type=int, default=RUNS)
    args = ap.parse_args()
    recs, _ = sw.one_view(sw.load(args.dialogues, sw.S01_SHA))
    items, _ = sw.events(recs)
    describe(items)
    intervals(items)
    planted(items, args.runs, sw.SEED + 500)


if __name__ == "__main__":
    main()
