"""Recheck the review extension through the separate census and eigensolver."""

import sys
from collections import defaultdict
from itertools import accumulate
from math import floor
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recount import census, choose, learn

TIMES = (0, -17, 17, -0.25, 0.25)


def votes(gap):
    return np.where(abs(gap) <= 1e-10, 0.5, gap > 0)


def footprint(trains):
    return {i for seq in trains for t in seq for i in range(floor(t * 10) - 3, floor(t * 10) + 5)}


def shifted(t, offsets):
    return [[v + q for v in t] for q in offsets]


def backward(t):
    return list(accumulate(np.diff(t)[::-1], initial=t[0]))


def readings(which):
    return " ".join(f"{z:.4f}" for z in which)


def main(root):
    _, marks, calls, _ = census(root)
    _, _, long = choose(root, marks)
    fitted, seen = {}, {}
    reg = defaultdict(list)
    counts = []
    for k, blocks in long.items():
        train = [t for n, t in enumerate(blocks, 1) if n % 5]
        held = blocks[4::5]
        selected = [
            t
            for t in train
            if all(t[-1] + 17.4 < u[0] - 17.4 or u[-1] + 17.4 < t[0] - 17.4 for u in held)
        ]
        x = loadmat(next((root / "S06").glob(f"sw??_{k}prh10.mat")), variable_names=["A"])[
            "A"
        ].astype(float)
        f = learn(x, selected, presplit=True)
        fitted[k] = f
        seen[k] = footprint(w for t in train for w in shifted(t, TIMES[:3]))
        hits = [not seen[k].isdisjoint(footprint((t, backward(t)))) for t in held]
        counts.append([len(selected), sum(hits)])
        scores = []
        for t in (held, [v[21:26] for v in held]):
            actual, rev = (f(np.array(p)) for p in (t, [backward(v) for v in t]))
            others = [f(np.array(t) + z) for z in TIMES[1:]]
            scores.append(votes(actual - np.stack([rev, *others])).mean(axis=1))
        reg[k[:3]].append(scores)
    print("retained and shared", *np.sum(counts, axis=0))
    for n, rates in zip(
        (48, 5), np.mean([np.mean(group, axis=0) for group in reg.values()], axis=0)
    ):
        print(n, "order then time vs shifts", readings(rates))
    totals = []
    balanced = []
    shared = 0
    for (a, b), events in sorted(calls.items()):
        group = [[], []]
        for x, y, side in events:
            if side is None:
                continue
            outputs = []
            touched = False
            for j, (k, t) in enumerate(((a, x), (b, y))):
                patterns = (
                    shifted(t, TIMES)
                    + [backward(t)]
                    + [p for m in (0, 1) for p in shifted(t, (-0.1, 0.1) if m == j else (0, 0))]
                )
                touched |= not seen[k].isdisjoint(footprint(patterns))
                outputs.append(fitted[k](np.array(patterns)))
            shared += touched
            p, q = outputs[side], outputs[1 - side]
            decision = votes(p - q)
            group[side].append(np.r_[decision, votes(p[0] - p[1:6]), votes(q[0] - q[1:6])])
            totals.append(decision)
        if min(map(len, group)) >= 3:
            balanced.append(np.mean([np.mean(g, axis=0) for g in group], axis=0))
    print("calls and shared", len(totals), shared, "pooled", *np.sum(totals, axis=0).astype(int))
    print("balanced, credited and other", readings(np.mean(balanced, axis=0)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
