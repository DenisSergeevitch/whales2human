"""Integer lower enclosures for fixed binary64 grids and clock rates.

For each case keep the four starter probabilities and the delay CDF
conditional on each starting status, as in the T-3462 rank fit. No
assumption about how the two ranks are paired within a window.
"""

TICKS = 1 << 192
S = 10**15                 # units per probability for CDF intervals
SCORE = 10**10             # floor each contribution to this scale


def ticks(x):
    """No rounding. Reject any binary64 value off this integer grid."""
    a, b = float(x).as_integer_ratio()
    assert a >= 0 and TICKS % b == 0
    return a * (TICKS // b)


def cdf(h):
    """Enclose 1-exp(-h/TICKS**2) in units of 1/S using integers."""
    assert h >= 0
    if h == 0:
        return 0, 0
    # Halve to x <= 1/8. Successive terms x^j/j! decrease.
    denominator, shifts = TICKS**2, 0
    while 8*h > denominator:
        denominator *= 2
        shifts += 1
    # Degree 13 bounds exp(-x) below, degree 12 above.
    lower = upper = lo = hi = S
    for j in range(1, 14):
        d = j * denominator
        lo = lo*h // d
        hi = (hi*h + d-1) // d
        if j % 2:
            lower -= hi
            if j != 13:
                upper -= lo
        else:
            lower += lo
            upper += hi
    assert lower >= 0
    upper = min(upper, S)
    for _ in range(shifts):
        lower = lower**2 // S
        upper = (upper**2 + S-1) // S
    assert 0 <= lower <= upper <= S
    return S-upper, S-lower


def certificate(times, rates):
    """Return a lower bound on P(early C win | return) times SCORE."""
    t = list(map(ticks, times))
    assert t[0] == 0 and 3*TICKS in t and t[-1] == 15*TICKS
    assert len(rates) == 2 and all(len(r) == len(t)-1 for r in rates)
    fw = gc = 0
    edges = [(0, 0)]
    for a, b, rw, rc in zip(t, t[1:], *rates):
        assert a < b
        fw += (b-a) * ticks(rw)
        gc += (b-a) * ticks(rc)
        if b <= 3*TICKS:
            edges.append((cdf(fw)[1], cdf(gc)[0]))  # W upper, C lower
    w, W = cdf(fw)
    c, C = cdf(gc)
    # d=w+c-wc increases in each argument on the unit square.
    assert w+c > 0
    upper_d = S*(W+C) - W*C
    alone = (S-W)*edges[-1][1]
    joint = max(w*g - C*f for f, g in edges)
    assert 0 <= alone + joint <= upper_d
    return (alone + joint) * SCORE // upper_d
