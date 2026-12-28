"""Shared omissions in simulated direct and lateral paths. Python 3.11+."""
from bisect import bisect_left
from collections import Counter
from itertools import combinations, product
from math import (asin, atan2, ceil, cos, degrees, dist, floor, hypot, radians,
                  remainder, sin)
from random import Random
from statistics import mean, median

SECOND = 1_000_000
END = 60 * SECOND
REGIMES = ("direct", "both", "exclusive", "two")
CELLS = list(product(REGIMES, (.05, .35), (0, 2)))


def xy(az, el):
    a, b = map(radians, (az, el))
    return (cos(a)*cos(b), sin(a)*cos(b), sin(b))


def angles(v):
    x, y, z = v
    return degrees(atan2(y, x)) % 360, degrees(atan2(z, hypot(x, y)))


def dot(u, v):
    return sum(a*b for a, b in zip(u, v))


def frame(tilt, heading):
    u = xy(heading, 90 - tilt)
    horizontal = (1 - u[0]**2, -u[0]*u[1], -u[0]*u[2])
    x = tuple(a / hypot(*horizontal) for a in horizontal)
    y = tuple(u[i-2]*x[i-1] - u[i-1]*x[i-2] for i in range(3))
    return x, y, u


OLD, NEW = frame(18.2, 170), frame(24.2, 178)
ROTATION = tuple(tuple(dot(v, w) for w in OLD) for v in NEW)


def change(a, b):
    v = xy(a, b)
    return angles([dot(row, v) for row in ROTATION])


def scene(seed, regime, miss, speed):
    rng = Random(seed)
    x, y = rng.uniform(650, 950), rng.uniform(1350, 1750)
    trains = [[], []]
    for train in trains:
        t = 0.
        while t < 59:
            train.append(t)
            t += rng.uniform(.36, .94)
    label, raw = [{}, {}], [[], []]
    for emitter in range(2 if regime == "two" else 1):
        for t in trains[emitter]:
            if regime == "both":
                paths = [0, 1]
            elif regime == "exclusive":
                paths = [int(rng.random() < .5)]
            else:
                paths = [emitter]
            for path in paths:
                point = (-x if path else x, y + speed*t, -500)
                for side, station in enumerate(((1000, 0, -850), (1200, 150, -850))):
                    if rng.random() < miss:
                        continue
                    arrival = (t + dist(point, station) / 1500) * SECOND
                    theta, h = angles([a-b for a, b in zip(point, station)])
                    for view in range(2):
                        at = round(arrival + rng.uniform(-750, 750))
                        direction = (theta + rng.uniform(-3, 3)) % 360, h + rng.uniform(-3, 3)
                        if 0 <= at < END:
                            if view:
                                raw[side].append((at, direction))
                            else:
                                label[side].setdefault(path, {}).setdefault(at, direction)
    return label, raw


def gap(a, b):
    return abs(remainder(a-b, 360))


def center(bearings):
    a = list(map(radians, bearings))
    x, y = sum(map(cos, a)), sum(map(sin, a))
    return degrees(atan2(y, x)) % 360, hypot(x, y) / len(a)


def active(groups):
    out = {}
    for k in sorted(groups):
        points = groups[k]
        if len(points) >= 12:
            mid, length = center(p[0] for p in points.values())
            if length >= .5:
                out[k] = (mid, points)
    return out


def regroup(raw):
    rows = list(raw)
    groups = {}
    for j in range(8):
        s = sorted(p[0] for t, p in rows)
        if len(s) < 12:
            break
        ext = s + [x + 360 for x in s]
        best = []
        end = 0
        for i, a in enumerate(s):
            while end < len(ext) and ext[end] <= a + 10:
                end += 1
            if end - i > len(best):
                best = ext[i:end]
        if len(best) < 12:
            break
        mid = center(best)[0]
        group, rest = {}, []
        for t, p in rows:
            if gap(p[0], mid) <= 7.5:
                group.setdefault(t, p)
            else:
                rest.append((t, p))
        groups[j], rows = group, rest
    return active(groups)


def match(x, y, lo, hi):
    i = j = 0
    result = []
    while i < len(x) and j < len(y):
        d = x[i] - y[j]
        if d < lo:
            i += 1
        elif d >= hi:
            j += 1
        else:
            result.append((x[i], y[j]))
            i += 1
            j += 1
    return result


def detect(x, y, n):
    delta = 2*SECOND
    ds = []
    for t in x:
        j = bisect_left(y, t-delta+1)
        k = bisect_left(y, t+delta)
        ds.extend(t-u for u in y[j:k])
    if len(ds) < n:
        return []
    ds.sort()
    counts = {}
    for i, d in enumerate(ds):
        if d not in counts:
            counts[d] = bisect_left(ds, d+30000, i) - i
    peak = max(counts, key=counts.get)
    rival = max((count for d, count in counts.items() if abs(d-peak) > 100000), default=0)
    if counts[peak] < max(n, 2*rival):
        return []
    hits = match(x, y, peak, peak+30000)
    return hits if len(hits) >= n else []


def bins(h):
    return {a // (10*SECOND) for a, _ in h}


def first(a, b, early=False):
    end, minimum = (END//2, 6) if early else (END, 12)
    links = {}
    for i, j in product(a, b):
        h = detect(sorted(t for t in a[i][1] if t < end),
                   sorted(t for t in b[j][1] if t < end), minimum)
        if h:
            links[i, j] = h
    ca, cb = Counter(i for i, j in links), Counter(j for i, j in links)
    unique = [(i, j) for i, j in links if ca[i] == cb[j] == 1]
    for (i, j), (k, l) in combinations(unique, 2):
        if gap(a[i][0], a[k][0]) < 15 or gap(b[j][0], b[l][0]) < 15:
            continue
        p, q = links[i, j], links[k, l]
        if len(bins(p) & bins(q)) >= (1 if early else 3):
            return ((i, j), (k, l)), (p, q)
    return None


def lag(h):
    return median(x-y for x, y in h)


def width(el):
    return 180 if abs(el) >= 80 else degrees(asin(sin(radians(10)) / cos(radians(el))))


def distinct(u, v):
    return gap(u[0], v[0]) > width(u[1]) + width(v[1])


def passes(full, a, b):
    key, hits = full
    if abs(lag(hits[0])-lag(hits[1])) > 383333 + 1/3:
        return False
    early = first(a, b, True)
    if not early or early[0] != key:
        return False
    late = []
    for (i, j), old in zip(key, early[1]):
        x, y = (sorted(t for t in p if t >= END//2) for p in (a[i][1], b[j][1]))
        late.append(match(x, y, ceil(lag(old)-15000), floor(lag(old)+15000)+1))
    if min(map(len, late)) < 6 or not bins(late[0]) & bins(late[1]):
        return False
    contrasts = []
    cones = 0
    (i, j), (k, l) = key
    for segment in range(6):
        u, v = [[p for p in h if p[0] // (10*SECOND) == segment] for h in hits]
        if min(len(u), len(v)) >= 2:
            contrasts.append(lag(u)-lag(v))
        if u and v:
            (x, y), (xx, yy) = min(product(u, v),
                key=lambda p: (abs(p[0][0]-p[1][0]), p[0][0], p[1][0]))
            if (abs(x-xx) <= 250000 and distinct(a[i][1][x], a[k][1][xx])
                    and distinct(b[j][1][y], b[l][1][yy])):
                cones += 1
    if cones < 3 or len(contrasts) < 3:
        return False
    m = median(contrasts)
    return (abs(m) >= 5000 and sum(d*m > 0 for d in contrasts) >= 3
            and median(abs(d-m) for d in contrasts) <= 3000)


def hits(p, q):
    i = j = 0
    found = set()
    while i < len(p) and j < len(q):
        x, y = p[i][0]-q[j][0], p[i][1]-q[j][1]
        if abs(x) <= 2000 and abs(y) <= 2000:
            found.add(i)
            i += 1
            j += 1
        elif (x if abs(x) > 2000 else y) < 0:
            i += 1
        else:
            j += 1
    return found


def stable(ref, views, rotate=False):
    recovered = []
    for observed in views:
        choices = []
        for perm in [observed, observed[::-1]]:
            if any(abs(lag(p)-lag(q)) > 15000 for p, q in zip(ref, perm)):
                continue
            if rotate:
                perm = [sorted(((x+10*SECOND) % END, (y+10*SECOND) % END)
                               for x, y in q) for q in perm]
            pairs = [hits(p, q) for p, q in zip(ref, perm)]
            if min(map(len, pairs)) >= 12:
                choices.append(pairs)
        if len(choices) != 1:
            return False
        recovered.append(choices[0])
    left, right = [[p[i] for i in u & v] for p, u, v in zip(ref, *recovered)]
    return min(len(left), len(right)) >= 12 and len(bins(left) & bins(right)) >= 3


def run(seed, cell):
    label, raw = scene(seed, *cell)
    a, b = map(active, label)
    x = first(a, b)
    c, d = map(regroup, raw)
    y = first(c, d)
    shifted = {k: (mid, {(t+20*SECOND) % END: z for t, z in marks.items()})
               for k, (mid, marks) in b.items()}
    wrong = first(a, shifted)
    ok = control = False
    if x and y and passes(x, a, b):
        alt = first(regroup([(t, change(*p)) for t, p in raw[0]]), d)
        if alt:
            ok = stable(x[1], (y[1], alt[1]))
            control = stable(x[1], (y[1], alt[1]), True)
    return tuple(map(int, [bool(x), bool(y), bool(x and y), ok, control, bool(wrong)]))


def excess(values):
    n = len(values)
    x, y, both = (sum(v[k] for v in values) for k in range(3))
    return both/n - x*y/(n*n)


def batch(start):
    cases = {cell: [run(start+i, cell) for i in range(64)] for cell in CELLS}
    print(f"seeds {start}-{start+63}, 64 minutes per cell")
    print("regime miss speed X Y XY stable roll10 shift20 excess")
    for cell, values in cases.items():
        print(*cell, *map(sum, zip(*values)), "%.6f" % excess(values))
    null = [v for k, v in cases.items() if k[0] != "two"]
    loo = [mean(excess(v[:i]+v[i+1:]) for v in null) for i in range(64)]
    control = [[(r[0], s[1], r[0]*s[1]) for r, s in zip(v, v[1:]+v[:1])] for v in null]
    print("mean excess %.6f, omit one %.6f to %.6f, next seed %.6f" %
          (mean(map(excess, null)), min(loo), max(loo), mean(map(excess, control))))
    for group in ("one", "two"):
        rows = [row for cell, values in cases.items() if (cell[0] == "two") == (group == "two")
                for row in values]
        print(group, len(rows), "minutes, X Y XY stable roll10 shift20:", *map(sum, zip(*rows)))


if __name__ == "__main__":
    for start in (102000, 102064):
        batch(start)
