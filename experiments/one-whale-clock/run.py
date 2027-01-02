"""Extrapolate the early lag of sw19_248a/b. All times use 10^-13 s ticks."""

import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from fractions import Fraction
from itertools import combinations, pairwise
from statistics import median

SHA = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
S = 10**13
MS = S // 1000
HOUR = 3600 * S


def read(path):
    tags = {b'"sw19_248a"': [], b'"sw19_248b"': []}
    digest = hashlib.sha256()
    with open(path, "rb") as source:
        for line in source:
            digest.update(line)
            if b'"sw19_248' in line:
                _, stamp, tag, _ = line.split()
                t = Decimal(stamp.decode()) * S
                if t != int(t):
                    raise ValueError("Unexpected precision")
                tags[tag].append(int(t))
    if digest.hexdigest() != SHA:
        raise ValueError("Expected the pinned S429C clall.txt")
    return [sorted(values) for values in tags.values()]


def starts(times, lo, hi, step):
    # Keep the original A phase even where a group crosses a boundary.
    first = bisect_left(times, lo)
    return range(first + (-first) % step, bisect_left(times, hi) - 12, step)


def windows(times, indices):
    for i in indices:
        gaps = tuple(y-x for x, y in pairwise(times[i:i+13]))
        if min(gaps) >= 3*S//10 and max(gaps) <= 2*S:
            yield i, gaps


def match(queries, targets, tol, reverse=False):
    ordered = sorted(targets, key=lambda item: item[1][0])
    first = [g[0] for _, g in ordered]
    links = []
    for i, gaps in queries:
        if reverse:
            gaps = gaps[::-1]
        lo = bisect_left(first, gaps[0]-tol)
        hi = bisect_right(first, gaps[0]+tol)
        for j, other in ordered[lo:hi]:
            if all(abs(a-b) <= tol for a, b in zip(gaps, other)):
                links.append((i, j))
    left = Counter(i for i, _ in links)
    right = Counter(j for _, j in links)
    unique = sorted((j, i) for i, j in links if left[i] == right[j] == 1)
    # Reject both windows of every overlap, even inside chains of overlaps.
    bad = set()
    for (j, _), (k, _) in pairwise(unique):
        if k-j < 13:
            bad.update((j, k))
    kept = [(i, j) for j, i in unique if j not in bad]
    return kept, (len(left), len(unique), len(kept))


def segment(a, b, offset, lo, hi, tol, verbose=True):
    ai = starts(a, lo, hi, 13)
    bi = starts(b, lo-offset, hi-offset, 1)
    query = list(windows(a, ai))
    target = list(windows(b, bi))
    links, counts = match(query, target, tol)
    if not verbose:
        return links, None
    decoys, control = match(query, target, tol, reverse=True)
    print("whole A, B", len(ai), len(bi), "eligible", len(query), len(target),
          "any/unique/kept", counts, "reverse", control)
    return links, len(decoys)


def center(values):
    return median(map(Fraction, values))


def anchors(train):
    result = {}
    for i in range(6):
        rows = [(x, y) for band, x, y in train if band == i]
        if len(rows) >= 5:
            result[i+1] = tuple(center(col) for col in zip(*rows))
    return result


def fit(points):
    rate = center((v-y)/(t-x) for (x, y), (t, v) in combinations(points.values(), 2))
    x0, y0 = points[max(points)]
    return rate, lambda x: y0 + rate*(x-x0), lambda x: y0


def score(points, test):
    rate, line, hold = fit(points)
    rows = [(band, rank, abs(line(x)-y), abs(hold(x)-y))
            for rank, (band, x, y) in enumerate(test, 1)]
    return rate, rows


def gain(rows):
    return center(r[3] for r in rows) - center(r[2] for r in rows)


def ms(x):
    return f"{float(x/MS):.3f}"


def summary(rows, col):
    values = sorted(r[col] for r in rows)
    p90 = values[(9*len(values)-1)//10]
    hits = [bisect_right(values, limit*MS) for limit in (10, 100)]
    return " ".join([ms(center(values)), ms(p90), ms(values[-1]), *map(str, hits)])


def report(label, rows):
    if not rows:
        print(label, 0)
        return
    wins = sum(r[2] < r[3] for r in rows)
    ties = sum(r[2] == r[3] for r in rows)
    print(label, len(rows), summary(rows, 2), "|", summary(rows, 3),
          "|", ms(gain(rows)), wins, ties)


def accuracy(rows, col, limit):
    if len(rows) < 10:
        return "?"
    hits = sum(r[col] <= limit*MS for r in rows)
    return "Y" if 10*hits >= 9*len(rows) else "N"


def assess(train, test, bands, distinct):
    points = anchors(train)
    print("early counts", [sum(r[0] == i for r in train) for i in range(6)])
    print("anchors (bin, median lag ms)", [(i, ms(y)) for i, (_, y) in points.items()])
    if len(points) < 4 or not test:
        print("Inconclusive: insufficient anchors or test pairs")
        return
    rate, rows = score(points, test)
    print("rate ms/h", ms(rate*HOUR), "latest anchor", max(points))
    print("band n line median p90 max (ms) hits10 hits100 | hold same | gain (ms) wins ties")
    report("all", rows)
    parts = []
    for i in range(1, bands+1):
        part = [r for r in rows if r[0] == i]
        report(i, part)
        parts.append(part)
    hourly = [gain(part) for part in parts if len(part) >= 10]
    for col, name in ((2, "line"), (3, "hold")):
        band, rank, *_ = max(rows, key=lambda r: r[col])
        print(name, "worst band and overall rank", band, rank)
        for limit in (10, 100):
            print(name, "90% within", limit, "ms by band",
                  "".join(accuracy(part, col, limit) for part in parts))
    early = []
    for remove in points:
        subset = {k: v for k, v in points.items() if k != remove}
        slope, cut = score(subset, test)
        early.append(gain(cut))
        print("omit early", remove, "ms/h", ms(slope*HOUR), "gain ms", ms(early[-1]))
    if len(hourly) < 4 or not distinct:
        print("Inconclusive: too few late bands or weak reverse control")
        return
    for remove in sorted({r[0] for r in rows}):
        cut = [r for r in rows if r[0] != remove]
        print("omit late", remove, "gain ms", ms(gain(cut)))
    passed = min([gain(rows), *hourly]) >= 10*MS and min(early) > 0
    print("Gain rule", "pass" if passed else "fail")


def run(a, b, seconds, tolerance):
    offset, tol = seconds*S, tolerance*MS
    start = max(a[0], b[0]+offset) + 60*S
    end = min(a[-1], b[-1]+offset) - 60*S
    cutoff = start + 3*HOUR
    print("offset s, gap tolerance ms", seconds, tolerance,
          "overlap h", round((end-start+120*S)/HOUR, 6),
          "end after cutoff h", round((end-cutoff)/HOUR, 6))
    if end <= cutoff + 60*S:
        print("Inconclusive: no test interval")
        return
    first, rev1 = segment(a, b, offset, start, cutoff, tol)
    trimmed, _ = segment(a[:bisect_left(a, cutoff)], b[:bisect_left(b, cutoff-offset)],
                         offset, start, cutoff, tol, verbose=False)
    if first != trimmed:
        raise ValueError("Later marks changed the training matches")
    print("training cutoff OK")
    train = [((b[j]+offset-start)//(HOUR//2), b[j], a[i]-b[j]) for i, j in first]
    last, rev2 = segment(a, b, offset, cutoff+60*S, end, tol)
    test = [(1+(b[j]+offset-cutoff)//HOUR, b[j], a[i]-b[j]) for i, j in last]
    if test:
        print("first and last test starts h after cutoff",
              [round((r[1]+offset-cutoff)/HOUR, 6) for r in (test[0], test[-1])])
    distinct = len(first) >= 10*max(1, rev1) and len(last) >= 10*max(1, rev2)
    assess(train, test, (end-cutoff+HOUR-1)//HOUR, distinct)


if __name__ == "__main__":
    a, b = read(sys.argv[1])
    for tag, values in (("A", a), ("B", b)):
        print(tag, "marks, span h", len(values), round((values[-1]-values[0])/HOUR, 6))
    for config in ((6587, 5), (6587, 2), (6586, 5)):
        run(a, b, *config)
