"""Two questions that came up after the score of 2024: is the likeness larger for whales up to 45 degrees apart, and is it larger from January to June?

    python3 split.py TABLE.csv.gz

The score of each half, how often turned whales reach it, and the difference with 95% from drawing whole runs of dates again. A run can hold pairs of both halves.
Then the same place by place, because the halves can come from different places."""
import sys

import numpy as np

import runs_needed as R
import together as T
from together import far

REPS = 10000
every = far.pairs


def half(files, keep):
    """runs of dates in which the pairs outside this half weigh nothing"""
    def only(one):
        d, x = every(one)
        x = np.array(x, float)
        ((_, day),) = one
        for r in x:
            if not keep(day, abs(float(far.turn(r[3] - r[4])))):
                r[0] = 0
        return d, x
    far.pairs = only
    try:
        return R.pairs(files)
    finally:
        far.pairs = every


def main(path):
    every_file = T.read(path)
    ask(every_file)
    for place in sorted({k[1][:-8] for k in every_file}):
        print(f"\n{place} alone")
        ask({k: v for k, v in every_file.items() if k[1][:-8] == place})


def ask(files):
    for what, first, second in (("up to 45 degrees apart, farther", lambda day, a: a < 45, lambda day, a: a >= 45),
                                ("January to June, July to December", lambda day, a: int(day[-4:-2]) < 7, lambda day, a: int(day[-4:-2]) >= 7)):
        S = []
        for name, keep in zip(what.split(", "), (first, second)):
            g = half(files, keep)
            N, M = np.array([q[0].sum() for q in g]), np.array([abs(q[0]).sum() for q in g])
            if (M > 0).sum() < 3:
                print(f"{name}: {(M > 0).sum()} runs of dates, too few")
                continue
            R.rng = np.random.default_rng(3)
            chance = (sum(R.turned(q, REPS) for q in g) >= N.sum() - 1e-9).mean()
            print(f"{name}: {N.sum() / M.sum():+.2f}, turned whales reach it in {chance:.2%}. {sum((q[0] != 0).sum() for q in g)} pairs, {(M > 0).sum()} runs of dates")
            S.append((N, M))
        if len(S) < 2:
            continue
        b = np.random.default_rng(5).integers(len(S[0][0]), size=(REPS, len(S[0][0])))
        with np.errstate(invalid="ignore"):
            d = [N[b].sum(1) / M[b].sum(1) for N, M in S]
        lo, hi = np.nanpercentile(d[0] - d[1], [2.5, 97.5])
        print(f"  the first minus the second: {S[0][0].sum() / S[0][1].sum() - S[1][0].sum() / S[1][1].sum():+.2f} ({lo:+.2f} to {hi:+.2f}), above 0 in {np.nanmean(d[0] > d[1]):.1%} of the draws")


if __name__ == "__main__":
    main(sys.argv[1])
