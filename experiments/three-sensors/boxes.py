"""Integer outer boxes for all delay choices. Include both sides of a tilted plane."""
from fractions import Fraction as F
from functools import cache
import math
import numpy as np

S = 10**8
HALF = 180000  # millidegrees


def allowed(v, pad, all_peaks=False):
    """Three unions at each pair, intersected across readings. Units of 1/16 sample."""
    views = v["all"] if all_peaks else [[[k] for k in row] for row in v["best"]]
    out = []
    for choices in zip(*views, strict=True):
        blocks = [[(k-pad, k+pad) for k in row] for row in choices]
        endpoints = sorted({a for b in blocks for interval in b for a in interval})
        spans = []
        for j, a in enumerate(endpoints):
            for b in endpoints[j:j+2]:
                if all(any(lo <= a and b <= hi for lo, hi in ranges) for ranges in blocks):
                    if spans and spans[-1][1] == a:
                        spans[-1] = (spans[-1][0], b)
                    else:
                        spans.append((a, b))
        out.append(spans)
    return out


def split(blocks):
    for a, b in blocks:
        if a == b:
            yield a, a
        yield from ((k, k+1) for k in range(a, b))


def boxes(mm, spans):
    # One grid step -> 1450*1000 / (16000*16*length_mm) = 725 / (128*length_mm).
    d, e = (128 * int(k) for k in mm)
    def lower_square(a, b):
        return 725**2 * max(0, a, -b)**2

    def axis(a, b, k):
        return 725*S*a//k, -((-725*S*b)//k)
    for a, b in split(spans[0]):
        for c, f in split(spans[2]):
            if not any(a+c <= hi and b+f >= lo for lo, hi in spans[1]):
                continue
            n = (d*e)**2 - lower_square(a, b)*e**2 - lower_square(c, f)*d**2
            if n < 0:
                continue
            bound = math.isqrt(n*S*S//(d*e)**2)+1
            yield axis(-b, -a, d), axis(c, f, e), (-bound, bound)


# Exact outward interval operations for the verified device basis.
def neg(a):
    return -a[1], -a[0]


def product(a, b):
    x = [u*v for u in a for v in b]
    return min(x), max(x)


@cache
def sn(k):
    from verify import sine  # pinned T-4535 in panel.prepare

    k %= 2*HALF
    if k > HALF:
        return neg(sn(k-HALF))
    return sine(min(k, HALF-k))


def cs(k):
    return sn(90000-k)


@cache
def basis(lean, toward):
    # w = up in local coordinates, e = local x projected to horizontal, f = w cross e.
    x = product(sn(lean), cs(toward))
    y = product(sn(lean), sn(toward))
    z = cs(lean)
    squares = product(x, x)
    def root(a):
        return F(math.isqrt(math.floor(a*S*S)), S)
    d = root(1-squares[1]), root(1-squares[0])+F(1,S)
    assert d[0] > 0
    inv = 1/d[1], 1/d[0]
    e = [d, neg(product(product(x, y), inv)), neg(product(product(x, z), inv))]
    f = [(F(0), F(0)), product(z, inv), neg(product(y, inv))]
    return e, f


def direction(site, theta):
    # Device coordinates of a horizontal vector at world bearing theta before yaw uncertainty.
    if site["device"] == 705:
        lean, toward = 1700, 125000
    else:
        lean, toward = (18200, 170000) if site["stamp"] < "20191105" else (24200, 178000)
    e, f = basis(lean, toward)
    k = theta + round(1000*site["cal"]["angle"])
    ans = []
    for x, y in zip(e, f, strict=True):
        u, v = product(x, cs(k)), product(y, sn(k))
        ans.append([math.floor((u[0]+v[0])*S), math.ceil((u[1]+v[1])*S)])
    return np.array(ans, dtype=np.int64)


def support(cells, site, theta):
    coef = direction(site, theta)
    assert np.max(abs(coef)) < 2*S and np.max(np.abs(cells)) < 2*S
    # Every product < 4e16. A sum of three fits in signed 64-bit.
    t = cells[:, :, :, None] * coef[None, :, None, :]
    return F(int(t.min(axis=(2, 3)).sum(axis=1).min()), S*S)


def cone(site, spans):
    rows = list(boxes(site["mm"], spans))
    if not rows:
        return None
    cells = np.array(rows, dtype=np.int64)
    args = np.indices((2, 2, 2)).reshape(3, 8)
    pts = cells[:, np.arange(3)[:, None], args].transpose(0, 2, 1).reshape(-1, 3)
    # Floating point proposes the arc. Exact containment below decides whether to use it.
    x, y = np.asarray(site["matrix"])[:2] @ (pts.T / S)
    a = np.unique(np.degrees(np.arctan2(y, x)) % 360)
    gap = np.diff(np.r_[a, a[0]+360])
    k = int(gap.argmax())
    width = 360 - gap[k]
    mid = round(1000*((a[(k+1) % len(a)]+width/2) % 360))
    radius = math.ceil(500*width + abs(1000*((a[(k+1) % len(a)]+width/2) % 360)-mid)) + 2
    projection = support(cells, site, mid)
    if projection <= 0 or radius >= 90000:
        return (0, HALF, F(0), len(rows))
    for end in (mid-radius+90000, mid+radius-90000):
        if support(cells, site, end) < 0:
            raise ArithmeticError("Half-space check failed")
    return int(mid), radius, projection, len(rows)


def distance(x, y):
    return HALF - abs(abs((int(x)-int(y)) % (2*HALF)) - HALF)


def lower_ranges(target, baseline, yaw):
    if any(not x[2] for x in target):
        return [F(0), F(0)]
    angles = []
    for i, (mid, w, _, _) in enumerate(target):
        a = distance(mid, i*HALF)
        angles.append((max(0, a-w-yaw), min(HALF, a+w+yaw)))
    lower, upper = [sum(pair) for pair in zip(*angles)]
    if lower > HALF:
        return None
    # Truncate each marginal at the other angle's minimum.
    den = sn(max(lower, min(90000, upper)))[1]
    if den <= 0:
        return [F(0), F(0)]
    return [baseline*sn(min(angles[1-i][0], max(angles[i][0], HALF-angles[1-i][1])))[0]/den
            for i in range(2)]


def bounds(cc, measured, yaw=10, baseline=250, extra=25):
    if any(s is None for row in cc for s in row):
        return None
    out = []
    for target in (1, 0):
        ranges = lower_ranges([row[target] for row in cc], baseline, 1000*yaw)
        if ranges is None:
            return None
        row = []
        for i, (p, q) in enumerate(cc):
            phi = max(0, distance(p[0], q[0])-p[1]-q[1])
            # Round half a millidegree down where needed.
            k = 2 * sn(phi//2)[0]**2
            Q = cc[i][1-target][2]
            g = max(F((2*target-1)*t, 16) for t in measured[i]["gaps"])
            term = F(29, 31)**2 * k * Q * ranges[i]
            h = (1000*term-1450*(g+4+extra)-20000)/1470
            row.append(dict(phi=phi, Q=Q, R=ranges[i], gap=g, term=term, h=h))
        out.append(row)
    return out


def minimum(rows):
    return min(max(x["h"] for x in row) for row in rows)
