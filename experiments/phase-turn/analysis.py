"""One phase per call. Standard library and NumPy. Argument: S02 v2 CSV."""
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, product
from math import isqrt
from pathlib import Path

import numpy as np

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MS = 10**6            # nanoseconds
Q = 10**15            # units per correlation, directed integer division


def panel(path):
    assert sha256(path.read_bytes()).hexdigest() == SHA
    source, dates = defaultdict(list), defaultdict(list)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if len(row["date"]) != 10:
                counts["date"] += 1
                continue
            n = int(row["nclicks"])
            if not 5 <= n <= 10:
                counts["length"] += 1
                continue
            values = [Decimal(row[f"ICI{j}"]) * 10**9 for j in range(1, n)]
            if any(not v.is_finite() or v <= 0 for v in values):
                counts["invalid"] += 1
                continue
            assert all(v == int(v) for v in values)
            key = tuple(row[k] for k in ("loc", "date", "clan_name", "coda_type", "nclicks"))
            source[key].append(tuple(map(int, values)))
    for key, group in source.items():
        m = len(group) // 2
        twice = [sorted(col)[m] + sorted(col)[-1-m] for col in zip(*group)]
        keep = [g for g in group if all(2*abs(2*x-t) <= t for x, t in zip(g, twice))]
        counts["median"] += len(group)-len(keep)
        if len(keep) < 8:
            counts["small"] += len(keep)
            continue
        totals = list(map(sum, zip(*keep)))
        if any(min(col) == max(col) for col in zip(*keep)):
            counts["constant"] += len(keep)
        elif len(totals) < 6 or 10*max(totals) >= 13*min(totals):
            counts["outside"] += len(keep)
        else:
            dates[key[1]].append(keep)
    print("excluded", sorted(counts.items()))
    return dates


def options(row):
    times = list(accumulate(row, initial=0))
    phases = sorted({0, *((MS//2 - t) % MS for t in times)})
    choices = []
    for p in phases:
        ticks = [(t+p+MS//2)//MS for t in times]
        choices.append(tuple((b-a)*MS for a, b in zip(ticks, ticks[1:])))
    # Recheck at the midpoint of every constant interval, with doubled clocks.
    for i, (p, q) in enumerate(zip(phases, phases[1:]+[MS])):
        clocks = [(2*t+p+q+MS)//(2*MS) for t in times]
        assert choices[i] == tuple((b-a)*MS for a, b in zip(clocks, clocks[1:]))
    # The wraparound intervals may give identical differences.
    unique = list(dict.fromkeys(choices))
    return unique, unique.index(choices[phases.index(MS//2)])


def pairs(width, lag):
    for h, sign in ((1, 1), (lag, -1)):
        for j in range(width-h):
            yield j, j+h, sign, width-h


def moments(a, b):
    return len(a)*sum(x*y for x, y in zip(a, b)) - sum(a)*sum(b)


def score(rows, lag):
    """Integer raw moments. Enclose the total by rounding each term outwards."""
    cols = list(zip(*rows))
    lo = hi = 0
    for j, k, sign, weight in pairs(len(cols), lag):
        x, y = cols[j], cols[k]
        num = sign*moments(x, y)*Q
        root = isqrt(moments(x, x)*moments(y, y))
        assert root > 0
        lo += num // ((root+(num >= 0))*weight)
        hi -= (-num) // ((root+(num < 0))*weight)
    return lo, hi


def column(j, rows, choices):
    """Store n times deviations from the original mean, rescaled per column."""
    n = len(rows)
    total = sum(row[j] for row in rows)
    raw = [n*row[j]-total for row in rows]
    scale = 10**24 // isqrt(sum(x*x for x in raw))
    assert scale > 0
    old = [x*scale for x in raw]
    values = [[(n*r[j]-total)*scale for r in opts] for opts in choices]
    radius = max(abs(sum(map(min, values))), abs(sum(map(max, values))))
    lower = sum(min(v*v for v in vs) for vs in values) - (radius*radius+n-1)//n
    upper = sum(max(v*v for v in vs) for vs in values)
    if lower <= 0:
        raise ValueError("positive variance not certified")
    return old, values, sum(x*x for x in old), lower, upper


def lower_bound(cols, lag):
    cost = [[0]*len(opts) for opts in cols[0][1]]
    floor = 0
    n = len(cost)
    for j, k, s, w in pairs(len(cols), lag):
        x, xx, a, ax, bx = cols[j]
        y, yy, b, ay, by = cols[k]
        # k in the identity of the plan equals K/H, |K| <= H.
        K = 2*sum(u*v for u, v in zip(x, y))
        H = a+b
        assert abs(K) <= H
        floor += s*K*Q // (H*w)
        low = 2*H*w*isqrt(ax*ay)
        high = 2*H*w*(isqrt(bx*by)+1)
        mn = mx = 0
        for i, (left, right) in enumerate(zip(xx, yy)):
            old = 2*H*x[i]*y[i] - K*(x[i]**2+y[i]**2)
            sums = [u+s*v for u, v in zip(left, right)]
            mn += min(sums)
            mx += max(sums)
            for p, (u, v) in enumerate(zip(left, right)):
                delta = s*(2*H*u*v - K*(u*u+v*v) - old)
                cost[i][p] += delta*Q // (low if delta < 0 else high)
        # Signed mean correction: only (s*K-H)*(sum X + s*sum Y)^2
        # can hurt. The other squared term has coefficient s*K+H >= 0.
        floor += (s*K-H)*max(mn*mn, mx*mx)*Q // (2*n*low)
        gap = max(isqrt(bx)+1-isqrt(ay), isqrt(by)+1-isqrt(ax))
        floor += min(0, s*K)*gap*gap*Q // low
    return floor + sum(map(min, cost))


def search(choices, half, lag):
    """Two feasible starts. Floats only choose a witness, never certify it."""
    options_ms = [np.array(r, dtype=float)/MS for r in choices]
    n = len(choices)
    best = None
    for start in (0, 1):
        inds = list(half) if start else [0]*n
        arr = np.array([opts[i] for i, opts in zip(inds, options_ms)])
        total, gram = arr.sum(0), arr.T @ arr
        for _ in range(5):
            changed = False
            for i, opts in enumerate(options_ms):
                if len(opts) == 1:
                    continue
                old = arr[i]
                sums = total-old+opts
                g = gram-np.outer(old, old)+opts[:, :, None]*opts[:, None, :]
                cov = n*g-sums[:, :, None]*sums[:, None, :]
                var = np.diagonal(cov, axis1=1, axis2=2)
                r = cov/np.sqrt(var[:, :, None]*var[:, None, :])
                v = np.diagonal(r, 1, 1, 2).mean(1)-np.diagonal(r, lag, 1, 2).mean(1)
                p = int(np.argmin(v))
                if p != inds[i]:
                    changed = True
                    inds[i], arr[i], total, gram = p, opts[p], sums[p], g[p]
            if not changed:
                break
        witness = [opts[i] for opts, i in zip(choices, inds)]
        interval = score(witness, lag)
        direct = np.corrcoef(arr.T)
        check = np.diag(direct, 1).mean()-np.diag(direct, lag).mean()
        assert interval[0]/Q - 1e-11 <= check <= interval[1]/Q + 1e-11
        if best is None or interval < best:
            best = interval
    return best


def check():
    for offset in (0, 4):
        rows = [tuple(MS*(70+5*i+offset*j*(-1)**i) + 250000*((i+j)%3)
                      for j in range(6)) for i in range(4)]
        choices, half = zip(*(options(r) for r in rows))
        columns = [column(j, rows, choices) for j in range(6)]
        for lag in (5, 2):
            low = lower_bound(columns, lag)
            vals = [score(item, lag) for item in product(*choices)]
            assert low <= min(vals)[0] and search(choices, half, lag) in vals


def main():
    check()
    dates = panel(Path(sys.argv[1]))
    groups = sum(map(len, dates.values()))
    calls = sum(len(g) for day in dates.values() for g in day)
    print("days groups calls", len(dates), groups, calls)
    assert (len(dates), groups, calls) == (32, 75, 1629)
    daily = dict()
    for lag, expected in ((5, .03400264), (2, .00231736)):
        for day, cells in dates.items():
            count = sum(map(len, cells))
            base = sum(score(g, lag)[0]*len(g) for g in cells)//count
            daily[day, lag] = (count, base)
        avg = sum(daily[d, lag][1] for d in dates)/Q/len(dates)
        print(f"lag1-lag{lag} original {avg:+.8f}")
        assert abs(avg-expected) < 1e-7

    sizes = Counter()
    for day, cells in dates.items():
        total = {lag: [0, 0, 0] for lag in (5, 2)}
        for rows in cells:
            choices, half = zip(*(options(row) for row in rows))
            sizes.update(map(len, choices))
            columns = [column(j, rows, choices) for j in range(len(rows[0]))]
            for lag in (5, 2):
                lower = lower_bound(columns, lag)
                a, b = search(choices, half, lag)
                assert lower <= a
                for i, value in enumerate((lower, a, b)):
                    total[lag][i] += value*len(rows)
        for lag in (5, 2):
            n, base = daily[day, lag]
            lo, a, b = total[lag]
            daily[day, lag] = (n, base, lo//n, a//n, -(-b//n))
    print("distinct options per call", sorted(sizes.items()))
    for lag in (5, 2):
        print("lag1-lag%d: date calls stored lower witness" % lag)
        days = sorted(dates)
        for d in days:
            n, orig, lo, a, b = daily[d, lag]
            print(d, n, f"{orig/Q:+.8f} {lo/Q:+.8f} {b/Q:+.8f}")
        lo, a, b = [sum(daily[d, lag][j] for d in days) for j in (2, 3, 4)]
        m = len(days)
        assert b-a < m*Q//10**9
        print(f"all lower {lo/(m*Q):+.10f} witness {b/(m*Q):+.10f}")
        for j, total, label in [(2, lo, "lower"), (4, b, "witness")]:
            drops = [(total-daily[d, lag][j])/((m-1)*Q) for d in days]
            print(f"omit one date {label} {min(drops):+.8f} to {max(drops):+.8f}")
        print("positive throughout" if lo > 0 else "reversal" if b <= 0 else "open")


if __name__ == "__main__":
    main()
