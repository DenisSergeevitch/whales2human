"""What if the whales read as two sat in the pairs that count most? Asked for by @DenisSergeevitch in the review of #3834. After the scores, no vote.

    python3 errors.py > errors.txt

The plan had said that 5 to 7% of pairs of one whale could add 0.07 at most. That holds only if they weigh and vary like all others. Here a share of the pairs is taken out and the
likeness is counted anew, every later whale again once: at random (middle of 2,000 draws and the lowest 2.5%), the smallest differences of size, the pairs ahead of the earlier whale and
nearest to it, and the pairs that speak loudest for the result by their weight in the score.

None of these is a worst case. Weights and the sum below the line change when pairs go, so another choice can do more, above all to the interval. @DenisSergeevitch found one in his second
review: keep every pair of one date and take the loudest from the others. So this is tried with every date, for the share that the plan expects."""
import csv

import numpy as np

import sizes as Z
from both_ends import ENDS

wrap = lambda a: np.angle(np.exp(1j * a))
for what, bad in (("depth", .05), ("sideways", .07), ("pace", .05)):
    W = Z.Whales(what, "ranged.csv")
    z = W.plain()
    r = [q for q in csv.DictReader(open("ranged.csv")) if q[what] and q["clear"] == "1"]
    g = {k: np.array([float(ENDS[int(q["row"])][k]) for q in r]) for k in ("x0", "y0", "x1", "y1")}
    side = np.array([float(q["sideways"] or "nan") for q in r])
    i, j = W.pairs(1, 45)
    turn = np.degrees(wrap(np.arctan2(g["y0"], g["x0"])[j] - np.arctan2(g["y1"], g["x1"])[i])) * np.sign(side[i])
    c = np.cos(W.a[i] - W.a[j]) if what == "sideways" else np.ones(len(i))
    top, low = c * z[i] * z[j], c * c * (z[i] ** 2 + z[j] ** 2) / 2
    w = 1 / np.bincount(j, minlength=len(z))[j]

    def value(keep):
        v = 1 / np.maximum(np.bincount(j[keep], minlength=len(z)), 1)[j[keep]]
        return (v * top[keep]).sum() / (v * low[keep]).sum()

    def loudest(n):
        """the pairs that add most to the sum above the line, weights as in the score"""
        return np.argsort(-w * top, kind="stable")[:n]

    def interval(keep, reps, rng):
        """likeness and 95% by drawing dates, every later whale once"""
        v = 1 / np.maximum(np.bincount(j[keep], minlength=len(z)), 1)[j[keep]]
        _, day = np.unique(W.date[j[keep]], return_inverse=True)
        a, b = np.bincount(day, v * top[keep]), np.bincount(day, v * low[keep])
        d = np.concatenate([a[q].sum(1) / b[q].sum(1) for q in (rng.integers(len(a), size=(1000, len(a))) for _ in range(reps // 1000))])
        return a.sum() / b.sum(), *np.percentile(d, [2.5, 97.5])

    full, names = value(np.ones(len(i), bool)), np.unique(W.date[j])
    print(f"{what}: {full:+.2f} on {len(i)} pairs, {len(set(j))} later whales")
    k = max(int(np.ceil(bad * len(i))), 1)
    print(f"  the {k} loudest pairs, {k / len(i):.0%}, bring {(w * top)[loudest(k)].sum() / (w * low).sum():+.3f} of it")
    rng = np.random.default_rng(7)
    near = np.where((turn > 0) & (turn < 90), turn, 1e3)
    for share in (.02, bad, .10, .17):
        n = int(np.ceil(share * len(i)))
        out = lambda o: value(~np.isin(np.arange(len(i)), o))
        draws = [out(rng.choice(len(i), n, replace=False)) for _ in range(2000)]
        cut = loudest(n)
        keep = ~np.isin(np.arange(len(i)), cut)
        b = Z.likeness(W, z, i[keep], j[keep], rng)
        print(f"  without {share:.0%}, {n} pairs: at random {np.median(draws):+.2f} (lowest 2.5% {np.percentile(draws, 2.5):+.2f}), smallest difference of size {out(np.argsort(abs(W.size[i] - W.size[j]))[:n]):+.2f}, "
              f"ahead and nearest {out(np.argsort(near)[:n]):+.2f}, loudest {b[0]:+.2f} ({b[1]:+.2f} to {b[2]:+.2f})")
    order = np.argsort(-w * top, kind="stable")
    for n in range(len(i)):
        keep = np.ones(len(i), bool)
        keep[order[:n]] = False
        if value(keep) <= 0:
            break
    tried, n0 = [], int(np.ceil(bad * len(i)))
    for d in names:                                                          # one date keeps all its pairs, the loudest go from the others
        keep = np.ones(len(i), bool)
        keep[[p for p in order if W.date[j[p]] != d][:n0]] = False
        tried.append((interval(keep, 4000, np.random.default_rng(7))[1], str(d), keep))
    low_end, d, keep = min(tried, key=lambda q: q[:2])
    print(f"  the {n0} loudest taken from all dates but one, each of {len(names)} dates kept once: lower end of the interval from {low_end:+.3f} to {max(q[0] for q in tried):+.3f}")
    print("    lowest when all pairs of %s stay: %+.3f (%+.3f to %+.3f), 100,000 draws" % (d, *interval(keep, 100000, np.random.default_rng(42))))
    print(f"  nothing is left when the {n} loudest pairs, {n / len(i):.0%}, are taken out")
