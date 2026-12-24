"""Necessary bounds and exact one-source witnesses for the #361 file 005 table."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import prod, sqrt

# Channels 1,3,4,5. @vezmenov #361, theories/failed/vertical-order.md at d98146a8.
READINGS = {72: ("44.4722", "0", "-15.1944", "15.9306"),
            288: ("44.4792", "0", "-15.1910", "15.9271")}
LAYOUTS = list(permutations(range(5), 4))
CORNERS = list(product((0, 1), repeat=4))
TERMS = [(p, (-1)**sum(i > j for i, j in combinations(p, 2)))
         for p in permutations(range(4))]


def lag(text, rate):
    # Printed values in ms, rate in samples per ms.
    raw = F(text)*rate
    half = F(rate, 2*10**len(text.partition(".")[2]))
    if text != "0" and not abs(raw-round(raw)) <= half < F(1, 2):
        raise ValueError("Ambiguous or impossible sample")
    return F(round(raw), rate)


def screens(t, x, u):
    order = sorted(range(4), key=x.__getitem__)
    q = max((abs(t[i]-t[j])-u)/abs(x[i]-x[j]) for i, j in combinations(order, 2))
    bad = any((t[j]-u)*(x[k]-x[i]) > t[k]*(x[j]-x[i])+t[i]*(x[k]-x[j])
              for i, j, k in combinations(order, 3))
    return max(0, q), bad


def det(rows):
    return sum(sign*prod(row[i] for row, i in zip(rows, p)) for p, sign in TERMS)


def witness(x, y):
    # Solve y² = A x²+B x+C+2 e y with A in squared samples per slot.
    rows = [[i*i, i, 1, t] for i, t in zip(x, y)]
    def coefficient(k):
        return F(det([r[:k]+[t*t]+r[k+1:] for r, t in zip(rows, y)]), det(rows))
    a, b, c, twice = map(coefficient, range(4))
    e, z = twice/2, -b/(2*a)
    r2 = (c+e**2)/a-z**2
    if a <= 0 or e > min(y) or r2 < 0 or any(
            (t-e)**2 != a*((p-z)**2+r2) for p, t in zip(x, y)):
        raise ValueError("No direct witness")
    return a


def certify(x, t, u, q2):
    # t in samples with minimum zero. True arrivals in [t-u,t], hence e <= 0.
    q, bad = screens(tuple(map(F, t)), x, u)
    if q*q >= q2:
        return "pair"
    if bad:
        return "chord"
    # D2 = 2 e D. Each squared interval is monotone, so checking endpoints
    # suffices to bound either determinant (linear in the final column).
    signs = []
    for k in (1, 2):
        vals = [det([[i*i, i, 1, (a-u*s)**k] for i, a, s in zip(x, t, bits)])
                for bits in CORNERS]
        signs.append(1 if min(vals) > 0 else -1 if max(vals) < 0 else 0)
    if signs[0] and signs[0] == signs[1]:
        return "sign"
    orientation = signs[0] or -signs[1]
    # Cramer's rule. Certify A >= q2 on the continuous error box.
    # Row coefficients in the degree-2 Bernstein basis, with positive scaling.
    n, d = q2.numerator, q2.denominator
    terms = []
    for i, h in zip(x, t):
        lo = h-u
        terms.append([(d*s-n*i*i, i, 1, z) for s, z in
                      ((lo*lo, 2*lo), (lo*h, lo+h), (h*h, 2*h))])
    if not orientation or any(orientation*det(m) < 0 for m in product(*terms)):
        raise ValueError("Unresolved layout")
    return "polynomial"


def check(rate, t):
    # Translate times so the earliest reported arrival is zero.
    t = tuple(a-min(t) for a in t)
    ticks = tuple(round(rate*a) for a in t)
    if (any(0 < z < rate for z in ticks) or
            any(tick != time*rate for tick, time in zip(ticks, t))):
        raise ValueError("Interval crosses zero")
    d = t[3] - (t[0]+t[2])/2
    if not 1 < d < 2 or not t[2] == 0 < t[1] < t[3] < t[0]:
        raise ValueError("Wrong arrival set")
    print("kHz", rate, "critical ms", d)
    # For any smaller allowance, the only layouts that could go faster
    # than this bound violate at least one chord by d or more.
    limit = t[0]-t[3]-d
    for x in LAYOUTS:
        q, _ = screens(t, x, d)
        if q < limit and not (x[3] == 2 and {x[0],x[2]} == {0,4}):
            raise ValueError("Missing layout")
    print("below threshold, speed at most", float(20000/limit))
    for speed in (1400, 1450, 1500, 1536):
        q = F(20000, speed)
        lower = min(max(abs(t[i]-t[j])-q*abs(x[i]-x[j])
                        for i, j in combinations(range(4), 2)) for x in LAYOUTS)
        residual = [v-(4-i)*q for v, i in zip(t, (0, 3, 4, 2))]
        if max(residual)-min(residual) != lower:
            raise ValueError("Unresolved minimum allowance")
        print("speed and minimum slack ms", speed, "%.6f" % lower)
    for u in (0, 1, d, 2):
        pairs = [screens(t, x, u) for x in LAYOUTS]
        q = min(a for a, _ in pairs)
        chord = min(a for a, bad in pairs if not bad)
        if u < d:
            if u not in (0, 1):
                raise ValueError("Unexpected allowance")
            # A rational witness, then a proof that no point fits faster.
            y = (ticks[0]-rate*u, ticks[1], ticks[2]-rate*u, ticks[3])
            a = witness((0, 4, 3, 1), y)
            print("certificate", dict(Counter(certify(x, ticks, rate*u, a) for x in LAYOUTS)))
            fastest = 20000*rate/sqrt(a)
        else:
            # Endfire: point on the line one slot beyond position four.
            err = [v-q*(4-i) for v, i in zip(t, (0, 3, 4, 2))]
            if max(err)-min(err) > u:
                raise ValueError("Endfire failure")
            fastest = float(20000/q)
        print("slack, pair, convex, direct", u, *("%.6f" % v for v in
              (20000/q, 20000/chord, fastest)))


def rival(t):
    # Alternative channel 4 peak, correlation .460. Sensitivity only.
    r = (t[0], t[1], lag("51.038", 288), t[3])
    # Weak alternative, slots 3,0,4,1. The chord is saturated at slot 3.
    slope = r[2]/4
    infimum = r[0]-3*slope
    x = (3, 0, 4, 1)
    residual = [z-j*slope for z, j in zip(r, x)]
    if min(residual) != 0 or max(residual) != infimum:
        raise ValueError("Plane wave witness")
    for speed in (1400, 1450, 1500, 1536):
        q = F(20000, speed)
        ok = [a for a in LAYOUTS if screens(r, a, infimum)[0] <= q
              and not screens(r, a, infimum)[1]]
        if q <= slope or set(ok) != {x, tuple(4-j for j in x)}:
            raise ValueError("Unexpected layout at infimum")
        print("alternative speed, strict lower bound (ms)", speed, infimum)
    for u in (1, 2):
        pairs = [screens(r, x, u) for x in LAYOUTS]
        for v in (1400, 1450, 1500, 1536):
            q = F(20000, v)
            print("rival: slack, speed, span OK, pair, convex", u, v,
                  max(r)-min(r) <= 4*q+u, sum(a <= q for a, _ in pairs),
                  sum(a <= q and not bad for a, bad in pairs))


def controls():
    q = F(20000, 1500)
    good = tuple(q*i for i in (0, 1, 3, 4))
    wrong = good[:-1]+(good[-1]+2,)
    if not any(a <= q and not b for a, b in (screens(good, x, 0) for x in LAYOUTS)):
        raise ValueError("Rejected a valid direct path")
    if any(screens(wrong, x, 1)[0] <= q for x in LAYOUTS):
        raise ValueError("Accepted excessive span")


if __name__ == "__main__":
    controls()
    for rate, values in READINGS.items():
        t = tuple(lag(s, rate) for s in values)
        check(rate, t)
        if rate == 288:
            rival(t)
