"""Check the two-gap score by reconstructing horizontal range circles."""
import csv
from fractions import Fraction as Q
from itertools import product
from math import hypot, sqrt
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent


def circles(g1, g2, horizontal, h1, h2, margin):
    """Find a depth where the two circles intersect, without a ratio bound."""
    # Choose the nearest permissible positive gaps. If the intervals meet,
    # choose the same positive gap for both. See the monotonicity argument.
    if min(g1, g2) + margin <= 0:
        return None
    x = max(g1 - margin, min(g1, g2) + margin)
    y = max(g2 - margin, min(g1, g2) + margin)
    p, q = (Q(t * 1500, 32000) for t in (x, y))
    b2 = horizontal**2
    # r1^2 = a*t + d, r2^2 = b*t + f where t = source depth squared.
    a, b = (h1/p)**2 - 1, (h2/q)**2 - 1
    d, f = p*p - h1*h1, q*q - h2*h2
    # 4*B^2 times the squared off-axis distance.
    c2 = -(a-b)**2
    c1 = 4*b2*a - 2*(a-b)*(d-f+b2)
    c0 = 4*b2*d - (d-f+b2)**2
    lo = max(p*p, q*q)
    if c2 == 0:
        t = max(lo, -c0/c1)
    else:
        t = max(lo, -c1 / (2*c2))
    if c2*t*t + c1*t + c0 < 0:
        return None
    # Reconstruct an actual direct and reflected path for each receiver.
    along = ((a-b)*t + d-f + b2)/(2*horizontal)
    off = sqrt(a*t+d-along**2)
    depth = sqrt(t)
    for station, h, expected in ((0, h1, x), (horizontal, h2, y)):
        r = hypot(along-station, off)
        gap = (hypot(r, h+depth) - hypot(r, h-depth))*16000/1500
        assert abs(gap - expected) < 1e-5
    return float(along), off, depth


def images(mod):
    n = 0
    for h1, h2, b, z, x, y in product([200, 868, 900], [200, 868, 900],
                                     [1, 89, 281], [4, 50, 80, 150],
                                     [0, 1, 400, 1000], [0, 1, 400, 1000]):
        gaps = []
        for h, at in ((h1, 0), (h2, b)):
            direct = hypot(x-at, y, z-h)
            mirror = hypot(x-at, y, z+h)
            gaps.append(round((mirror-direct)*16000/1500))
        assert not mod["reject"](gaps, (b, h1, h2, 1))
        n += 1
    print(n, "simulated images admitted after rounding")
    # Tangency at 4.5 m. One sample less margin would change a borderline case.
    for b, fail in ((Q(4499, 1000), True), (Q(9, 2), False), (5, False)):
        for x, y, e in ((10, 20, 0), (8, 22, 2), (-10, -20, 0)):
            assert mod["reject"]((x, y), (b, 3, 3, e)) == fail
            assert (circles(abs(x), abs(y), b, 3, 3, e) is None) == fail
    assert mod["reject"]((10, -10), (5, 3, 3, 1))
    # Three collinear stations 0, 100, 200 m along. Equal endpoint delays
    # force the source onto the perpendicular bisector. The middle station
    # is then closer, contrary to its smaller proposed delay.
    for gap1, gap2, b in ((1000, 1000, 200), (1000, 980, 100), (980, 1000, 100)):
        assert circles(gap1, gap2, b, 868, 868, 0)
        assert not mod["reject"]((gap1, gap2), (b, 868, 868, 0))
    print("tangencies, sign changes and the three-station counterexample checked")


def verify():
    mod = runpy.run_path(str(HERE / "score.py"))
    with (HERE.parent/"ble-missing-middle"/"echo-pairs.csv").open() as f:
        source = list(csv.reader(f))[1:]
    omit = {r[0] for r in source if "" in r[18:]}
    n = 0
    for row in source:
        for i in ([6] if row[0] in omit else [6, 18]):
            g1, g2 = int(row[i+4])-int(row[i+1]), int(row[i+10])-int(row[i+7])
            for name, settings in mod["TESTS"].items():
                found = circles(g1, g2, *settings) or circles(-g1, -g2, *settings)
                decision = mod["reject"]((g1, g2), settings)
                assert decision == (found is None), (row[:2], i, name)
                n += 1
                if i == 18 and name == "main" and row[0] in ("42", "43"):
                    print(row[0]+row[1], g1, g2,
                          tuple(round(v, 4) for v in found) if found else "excluded")
    print(n, "decisions agree with circle intersections")
    images(mod)


if __name__ == "__main__":
    verify()
