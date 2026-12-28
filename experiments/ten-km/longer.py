"""Is the likeness of pace greater at one place than 10 km apart for whales heard hours apart too? Asked by @crimeacs in review, after the score, no vote

    python3 longer.py

Couples as in after.py: weights, whales heard at both recorders left out. Ranges: whole runs of dates drawn again. First with both whales on the 47 days of the planned test, then on all days."""
import numpy as np

from after import between
from tenkm import DAY, HOUR, PAIRS, Two, same

WAITS = ((0, 1), (1, 3), (3, 6), (6, 12))
REPS = 4000


def inside(a, b, lo, hi):
    """couples of one recorder, lo to hi seconds between the end of the one and the start of the other"""
    gap = np.maximum(np.maximum(a[:, None] - b[None], a[None] - b[:, None]), 0)
    return np.nonzero(np.triu((gap >= lo) & (gap < hi), 1))


def main():
    (dep, sites), but = next(iter(PAIRS.values())), same()
    z = Two(dep, sites)
    dx, dy = (z.t // DAY).astype(int), (z.a // DAY).astype(int)
    test = np.unique(z.couples(HOUR, 0, but)[2])
    rng = np.random.default_rng(1)
    for title, days in (("both whales on the days of the planned test", test), ("all days", None)):
        print(title)
        for lo, hi in WAITS:
            i, j, _ = between(z, lo * HOUR, hi * HOUR, but)
            # a file of S6 lasts a minute, as in after.py
            s, c = inside(z.t, z.t + 60, lo * HOUR, hi * HOUR), inside(z.a, z.b, lo * HOUR, hi * HOUR)
            sets = [(i, j, z.x, z.y, dx[i], dy[j]), (*s, z.x, z.x, dx[s[0]], dx[s[1]]), (*c, z.y, z.y, dy[c[0]], dy[c[1]])]
            if days is not None:
                sets = [(p[m], q[m], x, y, d[m], e[m]) for p, q, x, y, d, e in sets for m in [np.isin(d, days) & np.isin(e, days)]]
            own = days if days is not None else np.unique(np.concatenate([v[4] for v in sets]))
            run = np.cumsum(np.r_[0, np.diff(own) > 2])
            top = []                                                    # per kind and run: product, square, square
            for p, q, x, y, d, _ in sets:
                w = 1 / np.sqrt(np.bincount(p, minlength=len(x))[p] * np.bincount(q, minlength=len(y))[q])
                r = run[np.searchsorted(own, d)]
                top.append([np.bincount(r, v, run.max() + 1) for v in (w * x[p] * y[q], w * x[p] ** 2, w * y[q] ** 2)])
            top = np.array(top)

            def value(k):
                n, a, b = top[:, :, k].sum(-1).swapaxes(0, 1)
                v = n / np.sqrt(a * b)
                return np.array([*v, v[0] - v[1:].mean()])

            full = value(np.arange(run.max() + 1))
            with np.errstate(invalid="ignore", divide="ignore"):
                B = np.array([value(rng.integers(run.max() + 1, size=run.max() + 1)) for _ in range(REPS)])
            print(f"  {lo} to {hi} h, {run.max() + 1} runs of dates: " + ", ".join(f"{n} {full[k]:+.2f} ({np.nanpercentile(B[:, k], 2.5):+.2f} to {np.nanpercentile(B[:, k], 97.5):+.2f}){f' {len(sets[k][0])} couples' if k < 3 else ''}"
                                                                                       for k, n in enumerate(("10 km", "S6", "canyon", "gap"))))


if __name__ == "__main__":
    main()
