"""T-4933. Paired null assignments and planted losses on the fixed direction roster."""
from fractions import Fraction as F
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pairs import panel
from score import UNIT, distribution, numerator, upper

N = 2000


def interval(x):
    # 95% Wilson interval for the Monte Carlo fraction conditional on these backgrounds.
    z = 1.96
    p, d = x/N, 1+z*z/N
    half = z*np.sqrt(p*(1-p)/N + z*z/(4*N*N))
    mid = p+z*z/(2*N)
    return f"[{max(0,(mid-half)/d):.5f}, {min(1,(mid+half)/d):.5f}]"


def decisions(delta, numer):
    pmf, scale = distribution(list(map(abs, delta)), numer)
    running, flags = 0, []
    for v in reversed(pmf):
        running += v
        flags.append(running*40 <= scale)
    return np.array(flags[::-1])


def convolution(kernels, delta, target):
    pmf = np.ones(1)
    for kernel, d in zip(kernels, delta, strict=True):
        if d:
            pmf = np.convolve(pmf, kernel[abs(d)])
    assert abs(pmf.sum()-1) < 1e-10
    return pmf[target:].sum()


def test(pairs):
    n = len(pairs)
    rates = np.array([d.n for d in pairs])
    total = int(rates.sum())
    start = np.cumsum(rates)-rates
    early = np.array([x for d in pairs for x in d.early.late])
    late = np.array([x for d in pairs for x in d.late.late])
    base = np.add.reduceat(early-late, start)
    trend = np.array([d.early.trend-d.late.trend for d in pairs])
    year = np.array([d.year for d in pairs])
    weeks, index = np.unique([d.week for d in pairs], return_inverse=True)
    assert total >= 300 and len(weeks) >= 12
    numer = [numerator(d.radius()) for d in pairs]
    lead_alarm = decisions(trend.tolist(), numer)
    null_alarm = decisions(base.tolist(), numer)
    tilt = np.array([float(F(3, 5)*m+F(41, 100)*s) for m, s in
                     (d.differences() for d in pairs)])
    kernels = []
    for i, p in enumerate(numer):
        options = {}
        for size in range(1, 6*rates[i]+1):
            a = np.zeros(size+1)
            a[0], a[-1] = 1-p/UNIT, p/UNIT
            options[size] = a
        kernels.append(options)
    trials = np.empty((N, n+total))
    for seed in range(N):
        trials[seed] = np.random.default_rng(seed).random(n+total)
    print("trials per cell", N, "dates", n, "directions", total)
    print("tilt chance ties no_earlier tail_only [95% MC] full [95% MC] exact_checks")
    for direction in (0, 1, -1):
        prob = 1/(1+np.exp(-direction*tilt))
        assigned = trials[:, :n] < prob
        signs = np.where(assigned, 1, -1)
        prev = np.maximum(-signs*trend, 0).sum(axis=1)
        lead_ok = ~lead_alarm[prev]
        counts = np.where(np.repeat(assigned, rates, axis=1), early, late)
        for share in (0, .1, .2):
            lost = np.add.reduceat(counts*(trials[:, n:] < share), start, axis=1)
            diff = signs*base-lost
            target = np.maximum(-diff, 0).sum(axis=1)
            overall = diff.sum(axis=1)
            season_ok = (diff[:, year == 2022].sum(axis=1) < 0) & (diff[:, year == 2024].sum(axis=1) < 0)
            earlier_ok = np.where(assigned, 0, diff).sum(axis=1) < 0
            checks = hits = whole = 0
            for seed, row in enumerate(diff):
                if share:
                    p = convolution(kernels, row, target[seed])
                    alarm = p <= .025
                else:
                    alarm = null_alarm[target[seed]]
                if seed in {0, 499, 1999} or (share and abs(p-.025) < 1e-10):
                    exact = upper(row.tolist(), numer)
                    if share:
                        assert abs(float(exact)-p) < 1e-10
                    else:
                        assert alarm == (exact <= F(1, 40))
                    alarm = exact <= F(1, 40)
                    checks += 1
                if not alarm:
                    continue
                hits += 1
                remains = overall[seed]-np.bincount(index, weights=row)
                if (np.all(remains < 0) and season_ok[seed] and earlier_ok[seed] and lead_ok[seed]):
                    whole += 1
            print(direction, share, np.sum(overall == 0), np.sum(assigned.all(axis=1)),
                  hits, interval(hits), whole, interval(whole), checks, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    test(panel([2022, 2024], sys.argv[1] if len(sys.argv) > 1 else None))
