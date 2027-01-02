"""Timing bounds for sw19_241a/b. Store times in 10^-13 s ticks."""

import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, pairwise, product
from statistics import median
from typing import NamedTuple

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
S = 10**13
MS = S // 1000
HOUR = 3600 * S
OFFSET = 4230 * S
SPEED = 1500


class Pair(NamedTuple):
    x: int       # B start
    y: int       # A - B - 4230 s
    gap: Decimal  # absolute depth difference in metres


def read(path):
    tags = {b'"sw19_241a"': [], b'"sw19_241b"': []}
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA:
            raise ValueError("Expected the pinned S429C clall.txt")
        f.seek(0)
        for line in f:
            if b'"sw19_241' in line:
                _, t, tag, depth = line.split()
                tick = Decimal(t.decode()) * S
                if int(tick) != tick:
                    raise ValueError("Unexpected precision")
                tags[tag].append((int(tick), Decimal(depth.decode())))
    if [len(rows) for rows in tags.values()] != [168025, 91942]:
        raise ValueError("Unexpected tag counts")
    return [sorted(rows, key=lambda r: r[0]) for rows in tags.values()]


def windows(times, lo, hi, step):
    # Start the A partition at record zero, even after trimming the span.
    start = bisect_left(times, lo)
    whole = range(start + (-start) % step, bisect_left(times, hi)-12, step)
    keep = []
    for i in whole:
        gaps = tuple(y-x for x, y in pairwise(times[i:i+13]))
        if min(gaps) >= 300*MS and max(gaps) <= 2*S:
            keep.append((i, gaps))
    return len(whole), keep


def match(queries, targets, tol, reverse=False):
    # Index two coordinates. Check all 12 gaps in the neighboring cells.
    cells = defaultdict(list)
    for j, g in targets:
        cells[g[0]//tol, g[1]//tol].append((j, g))
    edges = []
    for i, g in queries:
        if reverse:
            g = g[::-1]
        for u, v in product((-1, 0, 1), repeat=2):
            key = g[0]//tol + u, g[1]//tol + v
            for j, h in cells.get(key, ()):
                if all(abs(x-y) <= tol for x, y in zip(g, h)):
                    edges.append((i, j))
    a = Counter(i for i, _ in edges)
    b = Counter(j for _, j in edges)
    unique = sorted((j, i) for i, j in edges if a[i] == b[j] == 1)
    bad = set()
    for (j, _), (k, _) in pairwise(unique):
        if k-j < 13:
            bad.update((j, k))
    return [(i, j) for j, i in unique if j not in bad], len(a), len(unique)


def segment(a, b, lo, hi, tol):
    na, queries = windows(a, lo, hi, 13)
    nb, targets = windows(b, lo-OFFSET, hi-OFFSET, 1)
    links, hits, unique = match(queries, targets, tol)
    decoy, _, _ = match(queries, targets, tol, reverse=True)
    print("whole/eligible A B", na, len(queries), nb, len(targets),
          "hit/unique/kept/reversed", hits, unique, len(links), len(decoy))
    return links, len(decoy)


def center(values):
    return median(map(Fraction, values))


def forecast(early, late, start):
    bins = [[] for _ in range(6)]
    for p in early:
        bins[(p.x + OFFSET - start)//(HOUR//2)].append(p)
    anchors = [(center(p.x for p in group), center(p.y for p in group))
               for group in bins if len(group) >= 5]
    print("early counts", list(map(len, bins)), "anchors", len(anchors))
    if len(anchors) >= 2 and late:
        x0, y0 = anchors[-1]
        rate = center((v-y)/(t-x) for (x, y), (t, v) in combinations(anchors, 2))
        for name, slope in (("hold", 0), ("line", rate)):
            errors = [abs(p.y-y0-slope*(p.x-x0)) for p in late]
            print(name, "median ms", round(float(center(errors)/MS), 3),
                  "within 10/100 ms", *[sum(e <= k*MS for e in errors) for k in (10, 100)])
    return len(anchors)


def cover(values, width):
    """Best count under one or two closed intervals, without double votes."""
    best = [0] * (len(values)+1)
    two = 0
    for i in range(len(values)-1, -1, -1):
        end = bisect_right(values, values[i]+width)
        best[i] = max(best[i+1], end-i)
        two = max(two, end-i + best[end])
    return best[0], two


def rates(pairs, width, ppm):
    # A fixed subset fits until two residuals are one interval width apart.
    yield 0, 1
    if ppm is not None:
        yield -ppm, 10**6
        yield ppm, 10**6
    for p, q in combinations(pairs, 2):
        dx = SPEED*(q.x-p.x)
        dy = SPEED*(q.y-p.y)
        if dx:
            for num in (dy-width*S, dy+width*S):
                if ppm is None or abs(num)*10**6 <= ppm*abs(dx):
                    yield num, dx


def ceiling(pairs, width, ppm):
    """Width in metres. Clear denominators before testing interval endpoints."""
    one = two = 0
    for num, den in rates(pairs, width, ppm):
        values = sorted(SPEED*(p.y*den-p.x*num) for p in pairs)
        a, b = cover(values, width*S*abs(den))
        one, two = max(a, one), max(b, two)
    return one, two


def target(n):
    return (9*n+9)//10


def span(pairs, ppm):
    """First integer L where two intervals of width L+60 can cover 90%."""
    y = [p.y for p in pairs]
    lo, hi = -1, (SPEED*(max(y)-min(y))+S-1)//S
    while hi-lo > 1:
        mid = (lo+hi)//2
        if ceiling(pairs, mid+60, ppm)[1] >= target(len(pairs)):
            hi = mid
        else:
            lo = mid
    return hi


def bounds(label, pairs, ppm=50, detail=True):
    if not pairs:
        print(label, "no pairs")
        return
    free100 = ceiling(pairs, 300, None)
    capped20 = ceiling(pairs, 60, ppm)
    length = span(pairs, ppm)
    print(label, "n/need/one100/two20/L", len(pairs), target(len(pairs)),
          free100[0], capped20[1], length)
    if detail:
        if length:
            print("hits at L-1 and L", ceiling(pairs, length+59, ppm)[1],
                  ceiling(pairs, length+60, ppm)[1])
        for ms in (10, 20, 100):
            width = 3*ms  # twice the tolerance at 1500 m/s
            const = cover(sorted(SPEED*p.y for p in pairs), width*S)[0]
            capped = capped20 if ms == 20 else ceiling(pairs, width, ppm)
            free = free100 if ms == 100 else ceiling(pairs, width, None)
            print("ms", ms, "fixed, capped one/two, free one/two", const, capped, free)
        print("depth beyond 45/180 m", *[sum(p.gap > z for p in pairs) for z in (45, 180)])


def supported(n, hours, reverse):
    return n >= 10 and hours >= 3 and n >= 10*max(1, reverse)


def run(left, right, tolerance):
    a = [t for t, _ in left]
    b = [t for t, _ in right]
    start = max(a[0], b[0]+OFFSET) + 60*S
    cutoff = start + 3*HOUR
    end = min(a[-1], b[-1]+OFFSET) - 60*S
    tol = tolerance*MS
    print("gap ms", tolerance, "overlap h", round((end-start+120*S)/HOUR, 4))
    first, rev1 = segment(a, b, start, cutoff, tol)
    _, query = windows(a[:bisect_left(a, cutoff)], start, cutoff, 13)
    _, other = windows(b[:bisect_left(b, cutoff-OFFSET)], start-OFFSET, cutoff-OFFSET, 1)
    if match(query, other, tol)[0] != first:
        raise ValueError("Later marks changed early matches")
    print("training cutoff OK")
    last, rev2 = segment(a, b, cutoff+60*S, end, tol)

    def points(links):
        return [Pair(b[j], a[i]-b[j]-OFFSET, abs(left[i][1]-right[j][1])) for i, j in links]

    early, late = points(first), points(last)
    anchors = forecast(early, late, start)
    hours = [1+(p.x+OFFSET-cutoff)//HOUR for p in late]
    counts = Counter(hours)
    print("late bands", sorted(counts.items()))
    enough = anchors >= 4 and sum(n >= 10 for n in counts.values()) >= 4
    print("forecast gate", enough and len(first) >= 10*max(1, rev1)
          and len(last) >= 10*max(1, rev2))
    print("hindsight support", supported(len(late), len(counts), rev2))
    bounds("late", late)
    if tolerance == 5:
        for h in sorted(counts):
            bounds(f"omit {h}", [p for i, p in zip(hours, late) if i != h], detail=False)
        bounds("within 5 s", [p for p in late if abs(p.y) <= 5*S])
        bounds("100 ppm", late, 100)


if __name__ == "__main__":
    a, b = read(sys.argv[1])
    for tol in (5, 2):
        run(a, b, tol)
