"""After the score of 2024 (plan.md): attempts to break it. Nothing here has a vote.

    python3 after.py TABLE.csv.gz

Every line gives the score as in together.py, the interval from drawing runs of dates again, how often turned whales reach the score, pairs and runs of dates."""
import sys

import numpy as np

import runs_needed as R
import together as T
from together import far

REPS = 10000


def value(g):
    m = sum(abs(q[0]).sum() for q in g)
    return sum(q[0].sum() for q in g) / m if m else np.nan


def line(what, files, linked=True):
    g = R.pairs(files, linked)
    if len(g) < 3:
        print(f"{what:46s} {len(g)} runs of dates, too few")
        return
    R.rng = np.random.default_rng(3)
    y = sum(q[0].sum() for q in g)
    chance = (sum(R.turned(q, REPS) for q in g) >= y - 1e-9).mean()
    N, M = np.array([q[0].sum() for q in g]), np.array([abs(q[0]).sum() for q in g])
    b = np.random.default_rng(5).integers(len(g), size=(REPS, len(g)))
    lo, hi = np.percentile(N[b].sum(1) / M[b].sum(1), [2.5, 97.5])
    print(f"{what:46s} {value(g):+.2f} ({lo:+.2f} to {hi:+.2f})   {chance:7.2%}   {sum(len(q[0]) for q in g):4d} pairs {len(g):3d} runs")


def apart(lo, hi):
    """the score of pairs lo to hi degrees apart: far.pairs with another least and a largest angle"""
    old = far.pairs

    def only(files):
        d, x = old(files)
        k = np.array([lo <= abs(float(far.turn(r[3] - r[4]))) < hi for r in x], bool)
        return d[k], x[k]
    return old, only


def quick(least):
    """far.pairs, but only pairs in which both whales drift by at least so many degrees a minute while they are heard together"""
    old = far.pairs

    def only(files):
        d, x = old(files)
        if not len(x):
            return d, x
        ((_, whales),) = files.items()                                       # runs_needed.py asks for one pair at a time
        a, b = whales
        lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
        ok = all(abs(far.drift(w[(w[:, 0] >= lo) & (w[:, 0] <= hi)])[1]) >= least for w in (a, b))
        return (d, x) if ok else (d[:0], x[:0])
    return only


def main(path):
    files = T.read(path)
    line("all", files)
    print("\nAngle between the two whales")
    for lo, hi in ((12, 20), (20, 30), (30, 45), (45, 60), (60, 90), (90, 180.1), (12, 45), (20, 180.1), (30, 180.1), (45, 180.1)):
        old, far.pairs = apart(lo, hi)
        line(f"  {lo} to {hi:.0f} degrees", files)
        far.pairs = old
    print("\nLeft out")
    places = sorted({r.split(".")[0] for r, _ in files})
    for p in places:
        line(f"  without {p}", {k: v for k, v in files.items() if not k[0].startswith(p + ".")})
    g = R.pairs(files)
    one = [value(g[:n] + g[n + 1:]) for n in range(len(g))]
    print(f"  without one run of dates, any of {len(g)}: {min(one):+.2f} to {max(one):+.2f}")
    heavy = sorted(g, key=lambda q: -abs(q[0]).sum())
    print("  without the 1, 2, 3, 5 heaviest runs:     " + "  ".join(f"{value(heavy[n:]):+.2f}" for n in (1, 2, 3, 5)))
    whales = []
    for n, q in enumerate(g):
        for w in range(q[3]):
            k = (q[1] != w) & (q[2] != w)
            whales.append(value(g[:n] + [(q[0][k], q[1][k], q[2][k], q[3])] + g[n + 1:]))
    print(f"  without one whale, any of {len(whales)}: {min(whales):+.2f} to {max(whales):+.2f}")
    line("  only recordings with exactly two whales", {k: v for k, v in files.items() if len(v) == 2})
    print("\nParts of the year")
    for lab, months in (("January to June", range(1, 7)), ("July to December", range(7, 13))):
        line("  " + lab, {k: v for k, v in files.items() if int(k[1][-4:-2]) in months})
    print("\nOther weights")
    one = np.array([np.sign(q[0].sum()) for q in g])
    print(f"  every run of dates alike: {np.mean([q[0].sum() / abs(q[0]).sum() for q in g]):+.2f}, {(one > 0).sum()} of {len(one)} above 0")
    _, x = far.pairs(files)
    y = x[:, 0] * x[:, 1] * x[:, 2]
    print(f"  every pair alike: {np.mean(np.sign(y)):+.2f} ({(y > 0).sum()} of {len(y)} the same way)")
    s = (abs(x[:, 1]) >= 2) & (abs(x[:, 2]) >= 2)
    print(f"  only pairs where both drifts are above 2 errors: {(y[s] > 0).sum()} of {s.sum()} the same way, {np.mean(np.sign(y[s])):+.2f}")
    print("\nOnly pairs in which both whales drift faster than this. A current would have to run at the speed given to carry a whale 3 km away so fast")
    for least in (0.1, 0.2, 0.3):
        old = far.pairs
        far.pairs = quick(least)
        line(f"  {least} degrees a minute ({np.radians(least) * 3000 / 60:.2f} m/s)", files)
        far.pairs = old
    print("\nOne whale of each pair replaced by one of another day at the same place, within 20 degrees of its bearing")
    old = far.strangers
    q = strangers(files)
    print(f"  {q.mean():+.2f}, middle 95% of 2,000 draws {np.percentile(q, 2.5):+.2f} to {np.percentile(q, 97.5):+.2f}")
    assert old


def strangers(files, reps=2000, seed=0):
    """as far.strangers, but a place is the recorder and another day is more than one day away"""
    day, x = far.pairs(files)
    num = lambda d: np.datetime64(f"{d[-8:-4]}-{d[-4:-2]}-{d[-2:]}").astype(int)                      # noqa: E731
    pool = [(num(d), d[:-8], w[:, 1].mean(), far.drift(w)[0]) for (_, d), v in files.items() for w in v]
    pd, ps, pb, pz = (np.array([p[k] for p in pool]) for k in range(4))
    rng, choice = np.random.default_rng(seed), []
    for d, (c, a, b, x1, x2) in zip(day, x):
        near = [pz[(abs(pd - num(d)) > 1) & (ps == d[:-8]) & (abs(far.turn(pb - y)) < 20)] for y in (x1, x2)]
        choice.append([(c * keep, z) for keep, z in ((b, near[0]), (a, near[1])) if len(z)])
    out = np.zeros(reps)
    for r in range(reps):
        y = np.array([k * rng.choice(z) for k, z in (o[rng.integers(len(o))] for o in choice if o)])
        out[r] = y.sum() / abs(y).sum()
    return out


if __name__ == "__main__":
    main(sys.argv[1])
