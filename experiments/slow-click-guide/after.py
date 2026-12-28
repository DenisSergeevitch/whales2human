"""Checks chosen AFTER the score (post hoc), trying to break the planned result.

    python3 -I experiments/slow-click-guide/after.py

1. Share of active 5-s bins (2 clicks or more, T-2038's rule) and clicks per active bin, same windows.
2. After windows that lie inside the bout against windows wholly after its last slow click.
3. Already started? The 20 s before the first slow click against the 20 s before that.
Same cases and random-time comparison as rate.py; 200 draws per case."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rate  # noqa: E402

BIN = 5


def build(year, rng, shift=0, pre=False):
    sec, bouts, lis = rate.load(year)
    out = []
    for name, bl in bouts.items():
        last = -1e9
        for t0, end, gap in sorted(bl):
            ok = t0 - last > rate.QUIET and rate.WINDOW <= t0 <= sec[name] - rate.WINDOW
            last = t0
            if not ok:
                continue

            def win(t):
                a = math.ceil((t + gap + rate.LAG) / BIN) + shift
                b = math.floor(t / BIN) - 1
                if pre:
                    return b - 3, b - 7          # "after" = last 20 s before t0, "before" = the 20 s before that
                return a, b - 3

            for n in lis.get(name, []):
                a, b = win(t0)
                if b < 0 or a + 3 >= len(n):
                    continue
                A, B = n[a:a + 4], n[b:b + 4]
                ra = np.zeros(4)
                k = 0
                while k < 200:
                    u = rng.uniform(rate.WINDOW, sec[name] - rate.WINDOW)
                    x, y = win(u)
                    if y < 0 or x + 3 >= len(n):
                        continue
                    X, Y = n[x:x + 4], n[y:y + 4]
                    ra += [X.sum(), Y.sum(), (X >= 2).sum(), (Y >= 2).sum()]
                    k += 1
                inside = 5 * a + 20 <= end
                beyond = 5 * a >= end + 2.5
                out.append((rate.week(name), A.sum(), B.sum(), *(ra[:2] / k), (A >= 2).sum(), (B >= 2).sum(), *(ra[2:] / k), inside, beyond))
    return np.array(out, float).reshape(-1, 11)


def ratio(x, cols, reps=4000):
    wk = x[:, 0]
    a, b, ca, cb = (x[:, c] for c in cols)
    E = (a.sum() / b.sum()) / (ca.sum() / cb.sum()) - 1
    u, i = np.unique(wk, return_inverse=True)
    S = np.stack([np.bincount(i, v, minlength=len(u)) for v in (a, b, ca, cb)])
    k = np.random.default_rng(0).integers(0, len(u), (reps, len(u)))
    s = S[:, k].sum(2)
    lo, hi = np.percentile((s[0] / s[1]) / (s[2] / s[3]) - 1, [2.5, 97.5])
    return f"E {E:+.3f} [{lo:+.3f}, {hi:+.3f}]  {len(x)} cases, {len(u)} weeks"


def per_active(x):
    """clicks per active bin, after over before, real over random"""
    r = (x[:, 1].sum() / x[:, 5].sum()) / (x[:, 2].sum() / x[:, 6].sum())
    c = (x[:, 3].sum() / x[:, 7].sum()) / (x[:, 4].sum() / x[:, 8].sum())
    return f"{r / c - 1:+.3f}"


def main():
    rng = np.random.default_rng(20261227)
    x = np.vstack([build(y, rng) for y in (2022, 2024)])
    print("Test years 2022 and 2024-25, post hoc")
    print("1. clicks (as planned)                       ", ratio(x, (1, 2, 3, 4)))
    print("   active bins (>=2 clicks)                  ", ratio(x, (5, 6, 7, 8)))
    print("   clicks per active bin                      ", per_active(x))
    print("2. by where the after window lies, windows 0, 20, 40, 60 s later")
    for s in (0, 4, 8, 12):
        y = x if s == 0 else np.vstack([build(yr, rng, shift=s) for yr in (2022, 2024)])
        for label, m in (("inside the bout", y[:, 9] == 1), ("after its last slow click", y[:, 10] == 1)):
            z = y[m]
            if len(z) < 20:
                print(f"   +{5 * s:>2d} s, {label:28s} {len(z)} cases, too few")
                continue
            print(f"   +{5 * s:>2d} s, {label:28s} clicks {ratio(z, (1, 2, 3, 4))};  active bins {ratio(z, (5, 6, 7, 8))[:24]}")
    p = np.vstack([build(y, rng, pre=True) for y in (2022, 2024)])
    print("3. already started? last 20 s before the first slow click against the 20 s before that")
    print("   clicks                                     ", ratio(p, (1, 2, 3, 4)))
    print("   active bins                                ", ratio(p, (5, 6, 7, 8)))


if __name__ == "__main__":
    main()
