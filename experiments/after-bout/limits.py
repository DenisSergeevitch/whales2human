"""T-4933. Exact planted-loss expectations on a repeated, fixed set of backgrounds."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import sqrt
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pairs import panel
from score import numerator, UNIT

GRID = 10**12
COLUMNS = ("U", "S", "B", "M", "V", "total", "2022", "2024", "earlier", "lead")


def orientation(log_odds):
    """Lower and upper limits for the chance of assigning the earlier slot."""
    x = abs(log_odds)
    term = a = F(1)
    for j in range(1, 18):
        term *= x/j
        a += term
    b = a+term*x/18/(1-x/19)
    lo, hi = (a/(1+a), b/(1+b)) if log_odds >= 0 else (1/(1+b), 1/(1+a))
    return F(lo*GRID//1, GRID), F(-(-hi*GRID//1), GRID)


@lru_cache(None)
def counts(activity):
    """Number of subsets of size k that erase s active bins."""
    poly = Counter({(0, 0): 1})
    for a in activity:
        poly += Counter({(k+1, s+a): n for (k, s), n in poly.items()})
    assert sum(poly.values()) == 2**len(activity)
    return poly


def values(d, early, bp):
    a, c = (d.early, d.late) if early else (d.late, d.early)
    u = sum(c.late)-sum(a.late)
    signal = F(bp*sum(a.late), 10000)
    weights = [bp**k*(10000-bp)**(d.n-k) for k in range(d.n+1)]
    mass = x = absolute = square = 0
    for (k, s), n in counts(a.late).items():
        w = n*weights[k]
        mass += w
        x += w*(u+s)
        absolute += w*abs(u+s)
        square += w*(u+s)**2
    assert mass == 10000**d.n and F(x, mass) == u+signal
    slope = F(2*numerator(d.radius())-UNIT, UNIT)
    assert 0 <= slope < 1
    b = slope*F(absolute, mass)
    v = (1-slope**2)*F(square, mass)
    total = u+signal
    lead = c.trend-a.trend
    return (u, signal, b, total-b, v, total, total*(d.year == 2022),
            total*(d.year == 2024), total*(not early), lead-slope*abs(lead))


def profile(data, tilt):
    probs = []
    for d in data:
        m, s = d.differences()
        probs.append(orientation(tilt*(F(3, 5)*m+F(41, 100)*s)))

    @lru_cache(None)
    def metrics(bp):
        lo = [F(0)]*len(COLUMNS)
        hi = lo.copy()
        for d, (a, b) in zip(data, probs):
            for j, (u, v) in enumerate(zip(values(d, True, bp), values(d, False, bp))):
                left, right = v+a*(u-v), v+b*(u-v)
                lo[j] += min(left, right)
                hi[j] += max(left, right)
        assert all(0 <= y-x < F(1, 100000) for x, y in zip(lo, hi))
        return dict(zip(COLUMNS, zip(lo, hi)))
    return metrics


def sign(pair):
    a, b = pair
    if a > 0:
        return 1
    if b < 0:
        return -1
    if a == b == 0:
        return 0
    raise ArithmeticError("Assignment enclosure does not determine the sign")


def gates(m):
    gate = sign(m["M"])
    full = min(gate, -sign(m["lead"]), *(sign(m[k]) for k in ("total", "2022", "2024", "earlier")))
    return gate, full


def first(m, which):
    lo, hi = -1, 10001
    while hi-lo > 1:
        mid = (lo+hi)//2
        if gates(m(mid))[which] > 0:
            hi = mid
        else:
            lo = mid
    if lo >= 0:
        assert gates(m(lo))[which] <= 0
    if hi <= 10000:
        assert gates(m(hi))[which] > 0
        return hi
    return None


def run(data):
    print("Positive counts favour a lull. Limits +1 pass, -1 fail, 0 boundary.")
    print("tilt bp U S B M rms_null_sd total 2022 2024 earlier_control lead_margin tail_limit full_limit")
    for t in (0, 1, -1):
        m = profile(data, t)
        for bp in (0, 1000, 2000):
            row = m(bp)
            def display(k):
                val = float(sum(row[k])/2)
                return f"{sqrt(val) if k == 'V' else val:+.6f}"
            print(t, bp, *(display(k) for k in COLUMNS), *gates(row))
        print("first passing basis point for tail and for full rule", t, first(m, 0), first(m, 1))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(panel([2022, 2024], sys.argv[1] if len(sys.argv) > 1 else None))
