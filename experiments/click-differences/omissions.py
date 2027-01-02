"""T-4098. Recenter after deleting any subset up to the first success."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import sha256
from itertools import accumulate, combinations
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registry

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TOL = Q(1, 2)


def dates(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Check S19A version")
    suffixes, guards = registry.rules()
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    def timed(label):
        for i, row in enumerate(rows):
            if row["TsTo"].strip() and row["Tag"].strip().endswith(label):
                t = Q(row["TsTo"])
                if label not in guards or not guards[label][0] <= t <= guards[label][1]:
                    yield i, t

    def vector(i):
        if Q(rows[i]["nClicks"]) != 5:
            return ()
        gaps = [Q(rows[i][f"ICI{j}"] or 0) * 1000 for j in range(1, 5)]
        return gaps if min(gaps) > 0 else ()

    for day in suffixes:
        left, right = day + "a", day + "b"
        batches = defaultdict(list)
        for i, t in timed(left):
            key = left in guards and t > guards[left][1]
            batches[key].append((i, t))
        linked = []
        b = list(timed(right))
        for a in batches.values():
            bins = defaultdict(list)
            for i, t in a:
                for j, s in b:
                    bins[round(s-t)].append(s-t)
            modal = sorted(bins.values(), key=len, reverse=True)
            if not modal or len(modal[0]) < 5:
                continue
            if len(modal) > 1 and len(modal[0]) == len(modal[1]):
                continue
            x = sorted(modal[0])
            k = len(x)//2
            center = (x[k] + x[-k-1])/2
            for i, t in a:
                linked.extend((i, j) for j, s in b if abs(t+center-s) <= Q(1, 4))
        degree = Counter(i for link in linked for i in link)
        out = []
        for i, j in linked:
            if degree[i] == degree[j] == 1:
                u, v = vector(i), vector(j)
                if u and v:
                    out.append(tuple(x-y for x, y in zip(u, v)))
        yield out


def offsets(d):
    x = list(accumulate(d, initial=Q(0)))
    return [abs(t-sorted(x)[2]) for t in x]


def tilt(d):
    # After removing a slope the range must be at most twice TOL.
    limits = [((d[j]-d[i]-2*TOL)/(j-i), (d[j]-d[i]+2*TOL)/(j-i))
              for i, j in combinations(range(4), 2)]
    return max(a for a, _ in limits) <= min(b for _, b in limits)


def one_click(d):
    # Shifting one click changes the adjacent gaps in opposite directions.
    for i in range(5):
        if any(abs(x) > TOL for j, x in enumerate(d) if j not in (i-1, i)):
            continue
        if i in (0, 4) or abs(d[i-1]+d[i]) <= 2*TOL:
            return True
    return False


def moments(d):
    a, b, c, e = d
    u, v = a-2*b+c, b-2*c+e
    return u, v, u*u, v*v, u*v


def interval(n, sums):
    x, y, xx, yy, xy = sums
    v = (xx-x*x/n)/(n-1)
    w = (yy-y*y/n)/(n-1)
    r = (x*y/n-xy)/(n-1)
    return max(0, (10*r-3*v-3*w)/36), min(r/9, (3*v-r)/18, (3*w-r)/18)


def removes(data):
    sums = [sum(col) for col in zip(*data)]
    for k in range(min(3, len(data)-2)+1):
        solutions = []
        for taken in combinations(range(len(data)), k):
            rest = [t-sum(data[i][j] for i in taken) for j, t in enumerate(sums)]
            lo, hi = interval(len(data)-k, rest)
            if lo <= 0 <= hi:
                solutions.append(taken)
        if solutions:
            return k, len(solutions), comb(len(data), k), solutions
    return None


def verify():
    from random import Random
    rng = Random(4098)
    for n in range(4, 10):
        for _ in range(12):
            data = [moments([Q(rng.randint(-6, 6), 7) for _ in range(4)]) for _ in range(n)]
            wanted = None
            for k in range(min(3, n-2)+1):
                count = 0
                for kept in combinations(data, n-k):
                    m = n-k
                    x, y = [[t[i] for t in kept] for i in (0, 1)]
                    def cov(a, b):
                        f, g = sum(a)/m, sum(b)/m
                        return sum((u-f)*(v-g) for u, v in zip(a, b))/(m-1)
                    v, w, r = cov(x, x), cov(y, y), -cov(x, y)
                    count += 0 <= r <= min(3*v, 3*w, 3*(v+w)/10)
                if count:
                    wanted = (k, count, comb(n, k))
                    break
            found = removes(data)
            assert wanted == (found[:3] if found else None)
    print("72 artificial deletion checks passed")


def main(path):
    verify()
    panels = list(dates(path))
    all_pairs = sum(panels, [])
    assert list(map(len, panels)) == [82, 152, 48]
    outliers = [[j for j, x in enumerate(offsets(d), 1) if x > TOL] for d in all_pairs]
    print("Offsets 0, 1, multiple", *(sum(min(2, len(z)) == k for z in outliers) for k in range(3)))
    print("Single positions", *(outliers.count([j]) for j in range(1, 6)))
    bad = [d for d in all_pairs if max(map(abs, d)) > TOL]
    adjusted = [d for d in bad if tilt(d)]
    print("Gap failures, rescued by tilt, <=1 offset, one-click repair",
          len(bad), len(adjusted),
          sum(sum(x > TOL for x in offsets(d)) <= 1 for d in adjusted),
          sum(map(one_click, adjusted)))
    for rank, rows in enumerate(panels, 1):
        clipped = [d for d in rows if offsets(d)[2] < 3]
        print("Date", rank, "removed", len(rows)-len(clipped))
        for label, x in (("all", rows), ("kept", clipped)):
            bounds = interval(len(x), map(sum, zip(*map(moments, x))))
            print(label, *(f"{float(b):.6f}" for b in bounds))
        n, count, choices, sets = removes(list(map(moments, rows)))
        print("Minimum deletions, successes, choices", n, count, choices)
        largest = sorted(range(len(rows)), key=lambda i: -offsets(rows[i])[2])
        assert tuple(sorted(largest[:n])) in sets
        print("Removing the n largest absolute third-click offsets works")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
