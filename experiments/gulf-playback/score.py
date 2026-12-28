"""Diving duration as a linkage key, conditional on the assumptions in plan.md.

python3 -I experiments/gulf-playback/score.py /path/to/clall.txt
Only aggregate results are printed. Decimal time times integer speed
lets us compare closed intervals without rounding the crossing times.
"""
from collections import Counter
from decimal import Decimal, getcontext
from hashlib import sha256
from itertools import groupby
import sys

getcontext().prec = 64
SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# S174G, Year 1 Table 3.2.2. At least one complete deep dive recorded.
ROSTER = "235c 237a 238a 238b 239a 239b 240a 240c 248a 249a 253a 254a 254b 254c".split()
TAGS = tuple("sw02_" + code for code in ROSTER)
TARGETS = ((2400, 2400), (2370, 2430), (2100, 2700))
SETTINGS = ((10, 3), (10, 2), (10, 5), (5, 3), (20, 3))
INF = Decimal("Infinity")


def insert(points, t, z):
    if t in points:
        if points[t] != z:
            raise ValueError("conflicting depths at the same time")
        return False
    points[t] = z
    return True


def read(path):
    data = {tag: {} for tag in TAGS}
    clocks = {tag: [] for tag in TAGS}
    counts = {tag: Counter() for tag in TAGS}
    digest = sha256()
    with open(path, "rb") as stream:
        header = next(stream)
        digest.update(header)
        if header.split() != [b'"sss"', b'"tag"', b'"z"']:
            raise ValueError("unexpected columns")
        for raw in stream:
            digest.update(raw)
            if b'"sw02_' not in raw:
                continue
            _, stamp, code, depth = raw.decode("ascii").replace('"', '').split()
            tag = code
            if tag not in data:
                continue
            c = counts[tag]
            c["seen"] += 1
            if stamp != "NA" and Decimal(stamp).is_finite():
                clocks[tag].append(Decimal(stamp))
            if "NA" in (stamp, depth):
                c["missing"] += 1
                continue
            t, z = Decimal(stamp), Decimal(depth)
            if not t.is_finite() or not z.is_finite():
                c["nonfinite"] += 1
                continue
            if not insert(data[tag], t, z):
                c["duplicate"] += 1
    if digest.hexdigest() != SHA:
        raise ValueError("wrong S429C release")
    series = {}
    for tag, points in data.items():
        if not points:
            raise ValueError("no support on " + tag)
        c = counts[tag]
        print("input", tag, *(c[k] for k in ("seen", "missing", "nonfinite", "duplicate")), len(points))
        series[tag] = sorted(points.items()), (min(clocks[tag]), max(clocks[tag]))
    return series


def runs(points, h):
    """Half-open indices into the sorted finite time-depth pairs."""
    for below, members in groupby(range(len(points)), key=lambda i: points[i][1] > h):
        if below:
            k = list(members)
            if any(points[i][1] > 200 for i in k):
                yield k[0], k[-1] + 1


def crossings(points, i, j, h, v):
    """All crossing times, multiplied by v. First and last points of run included."""
    for k in range(i+1, j):
        t, z = points[k]
        u, y = points[k-1]
        if abs(z-y) > v*(t-u):
            return "interior"
    start_high = v*points[i][0] - (points[i][1]-h)
    end_low = v*points[j-1][0] + (points[j-1][1]-h)
    start_low = v*points[i-1][0] + (h-points[i-1][1]) if i > 0 else -INF
    end_high = v*points[j][0] - (h-points[j][1]) if j < len(points) else INF
    if start_low > start_high or end_low > end_high:
        return "edge"
    return start_low, start_high, end_low, end_high


def feasible(intervals, v, target, span=None):
    a, b, c, d = intervals
    if span is not None:
        a, d = max(a, v*span[0]), min(d, v*span[1])
    lo, hi = target
    return a <= b and c <= d and c-b <= v*hi and d-a >= v*lo


def score(series, h, v):
    status = Counter()
    matched = {target: {mode: Counter() for mode in ("all", "both", "span", "timestamps")}
               for target in TARGETS}
    for tag, (points, clock) in series.items():
        span = points[0][0], points[-1][0]
        for i, j in runs(points, h):
            status["runs"] += 1
            both = i > 0 and j < len(points)
            status["bracketed"] += int(both)
            intervals = crossings(points, i, j, h, v)
            if isinstance(intervals, str):
                status[intervals] += 1
                continue
            status["valid"] += 1
            for target, m in matched.items():
                if feasible(intervals, v, target):
                    m["all"][tag] += 1
                    if both:
                        m["both"][tag] += 1
                    if feasible(intervals, v, target, span):
                        m["span"][tag] += 1
                    if feasible(intervals, v, target, clock):
                        m["timestamps"][tag] += 1
    print("gate", h, v, *(status[k] for k in ("runs", "bracketed", "interior", "edge", "valid")))
    for target, m in matched.items():
        for mode, hits in m.items():
            dates = sorted({tag[:8] for tag in TAGS})
            outcomes = [size({tag: n for tag, n in hits.items() if tag[:8] != day}) for day in dates]
            limits = [f"{min(x)}-{max(x)}" for x in zip(*outcomes)]
            print("matches", h, v, *target, mode, *size(hits), *limits)
        if (h, v) == SETTINGS[0] and target == TARGETS[0]:
            print("primary by date code, all both span timestamps")
            for day in dates:
                print(day, *(sum(n for tag, n in hits.items() if tag[:8] == day) for hits in m.values()))
            print("primary at least two date codes:", size(m["all"])[2] >= 2)


def size(hits):
    return sum(hits.values()), len(hits), len({tag[:8] for tag in hits})


if __name__ == "__main__":
    print("input: tag rows NA other_nonfinite duplicates unique_pairs")
    streams = read(sys.argv[1])
    print("gate: threshold cap runs bracketed interior_fail edge_fail_after_interior valid")
    print("matches: threshold cap lower upper mode runs tags dates omit_ranges(runs tags dates)")
    for level, cap in SETTINGS:
        score(streams, level, cap)
