"""How does the timing error of a whale grow with the gap? See plan.md.

Usage: python3 -I experiments/weber/score.py S02.csv S01.csv --simulated | --real
Needs NumPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]
MARK = 2.8  # error of one click in ms


class Group:
    def __init__(self, sea, clan, date, x):
        self.sea, self.clan, self.date, self.n, self.m = sea, clan, date, len(x), x.shape[1]
        mean = x.mean(0)
        speed = (x / mean).mean(1)
        t = np.arange(self.m) - (self.m - 1) / 2
        z = x / mean
        rest = z - z.mean(1, keepdims=True) - np.outer(z @ t / (t @ t), t)
        free = (self.m - 2) * (1 - 1 / self.n)
        self.gap = mean.mean()
        self.calls = speed * self.gap
        self.square = (rest ** 2).sum(1) / free * self.gap ** 2  # squared error of each call in ms^2


def read(paths):
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, c = (pd.read_csv(p, low_memory=False) for p in paths)
    a = a[a.date.str.len() == 10].assign(sea="Pacific", place=a["loc"], clan=a.clan_name.fillna("none"), kind=a.coda_type.astype(str), n=a.nclicks, day=a.date)
    c = c.assign(sea="Dominica", place="DOM", clan=c.Clan.fillna("none").astype(str), kind=c.CodaType.astype(str), n=c.nClicks, day=c.Date.str.replace("-", "/"))
    c = c[~c.kind.str.contains("NOISE|i$")]
    out = []
    for d in (a, c):
        for (sea, place, day, clan, _kind, n), g in d[d.n.between(5, 10)].groupby(["sea", "place", "day", "clan", "kind", "n"]):
            x = 1000 * g[[f"ICI{k}" for k in range(1, int(n))]].to_numpy(float)
            x = x[np.isfinite(x).all(1) & (x > 0).all(1)]
            if len(x):
                x = x[(np.abs(x / np.median(x, 0) - 1) <= .5).all(1)]
            if len(x) >= 8 and x.mean(0).max() < 1.3 * x.mean(0).min():
                out.append(Group(sea, clan, (place, day), x))
    return out


def noise(m):
    """Squared error in a gap, after the line is removed, from marking every click with MARK ms."""
    d = np.eye(m, m + 1, 1) - np.eye(m, m + 1)
    t = np.arange(m) - (m - 1) / 2
    p = np.eye(m) - 1 / m - np.outer(t, t) / (t @ t)
    return np.trace(p @ d @ d.T @ p) / (m - 2) * MARK ** 2


def between(groups, clean, square=None):
    """Weighted slope of ln(error) on ln(gap) with a constant for each click count."""
    v = np.array([g.square.mean() for g in groups]) if square is None else square
    m = np.array([g.m for g in groups])
    if clean:
        v = np.maximum(v - np.array([noise(k) for k in m]), .05 * v)
    x, y, w = np.log([g.gap for g in groups]), np.log(v) / 2, np.array([g.n for g in groups], float)
    for k in np.unique(m):
        i = m == k
        x[i] -= np.average(x[i], weights=w[i])
        y[i] -= np.average(y[i], weights=w[i])
    return (w * x * y).sum() / (w * x * x).sum()


def within(groups):
    top = size = 0
    for g in groups:
        x, y = np.log(g.calls), np.log(np.maximum(g.square, 1e-3)) / 2
        x = x - x.mean()
        top += x @ y
        size += x @ x
    return top / size


def interval(groups, f, rng, k=1000):
    dates = {}
    for g in groups:
        dates.setdefault(g.date, []).append(g)
    dates = list(dates.values())
    v = [f([g for i in rng.integers(0, len(dates), len(dates)) for g in dates[i]]) for _ in range(k)]
    return np.quantile(v, [.025, .975])


def verdict(lo, hi):
    has = [lo <= b <= hi for b in (0, .5, 1)]
    return {(False, False, True): "timer", (False, True, False): "counter", (True, False, False): "motor"}.get(tuple(has), "open")


def simulated(groups):
    """Verdicts for known beta. Marking error is added to every gap and removed again, as in the real score."""
    rng = np.random.default_rng(1)
    for sea in ("Pacific", "Dominica"):
        use = [g for g in groups if g.sea == sea]
        x = np.log([g.gap for g in use])
        mark = np.array([noise(g.m) for g in use])
        own = np.array([np.log(max(g.square.mean() - noise(g.m), .05 * g.square.mean())) / 2 for g in use])
        spread_marks = np.array([1 / (g.n * (g.m - 2)) for g in use])
        spread = np.std(own - np.polyval(np.polyfit(rng.permutation(x), own, 1), x))
        for beta in (0, .5, 1):
            out = []
            for _ in range(200):
                e = np.exp(np.median(own) + beta * (x - x.mean()) + rng.normal(0, spread, len(x)))
                sq = {id(g): (e[i] ** 2 + mark[i]) * rng.chisquare(g.n * (g.m - 2)) * spread_marks[i] for i, g in enumerate(use)}
                lo, hi = interval(use, lambda gs: between(gs, True, np.array([sq[id(g)] for g in gs])), rng, 100)
                out.append(verdict(lo, hi))
            print(f"{sea}: beta {beta} verdicts", {k: out.count(k) for k in sorted(set(out))}, flush=True)


def real(groups):
    rng = np.random.default_rng(2)
    for sea in ("Pacific", "Dominica"):
        use = [g for g in groups if g.sea == sea]
        gaps = np.array([g.gap for g in use])
        error = np.sqrt([g.square.mean() for g in use])
        print(f"{sea}: groups {len(use)} dates {len({g.date for g in use})} calls {sum(g.n for g in use)}  gaps {gaps.min():.0f} to {gaps.max():.0f} ms  typical error {np.median(error):.1f} ms, {100 * np.median(error / gaps):.1f}% of the gap; marking would give {np.sqrt(noise(4)):.1f} ms")
        weight = np.array([g.n for g in use], float)
        floor = sum(g.square.mean() - noise(g.m) <= .05 * g.square.mean() for g in use)
        print(f"  call-weighted root mean square {100 * np.sqrt(np.average((error / gaps) ** 2, weights=weight)):.1f}% of the gap; groups at the 5% floor after removing the marking error {floor} of {len(use)}")
        size = {c: sum(g.n for g in use if g.clan == c) for c in {g.clan for g in use}}
        big = max(size, key=size.get)
        for label, gs in (("all", use), (f"without clan {big}", [g for g in use if g.clan != big]), ("gaps of 100 ms or more", [g for g in use if g.gap >= 100])):
            if len({g.date for g in gs}) < 5:
                continue
            for clean in (True, False):
                lo, hi = interval(gs, lambda q: between(q, clean), rng)
                print(f"  between groups, {label}, marking {'removed' if clean else 'kept'}: beta {between(gs, clean):+.2f} ({lo:+.2f} to {hi:+.2f})  {verdict(lo, hi)}")
        lo, hi = interval(use, within, rng)
        print(f"  within groups: beta {within(use):+.2f} ({lo:+.2f} to {hi:+.2f})  {verdict(lo, hi)}")
        q = np.quantile(gaps, [0, .25, .5, .75, 1])
        print("  error in ms by quarter of gap:", "; ".join(f"{a:.0f}-{b:.0f} ms: {np.sqrt(np.average(error[(gaps >= a) & (gaps <= b)] ** 2)):.1f}" for a, b in zip(q, q[1:])))


if __name__ == "__main__":
    found = read(sys.argv[1:3])
    simulated(found) if "--simulated" in sys.argv else real(found)
