"""Minimum whole-track omissions for direct-path timing, without bearings."""
import csv
import gzip
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from typing import NamedTuple

SOURCE = Path(__file__).resolve().parents[1] / 'two-landers/table.csv.gz'
DIGEST = 'c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee'


class Point(NamedTuple):
    time: int  # 50 ms ticks
    lag: int   # microseconds, multiplied by sound speed for solving
    track: int
    line: int


def read():
    assert sha256(SOURCE.read_bytes()).hexdigest() == DIGEST
    files = defaultdict(list)
    with gzip.open(SOURCE, 'rt', newline='') as fp:
        for i, r in enumerate(csv.DictReader(fp), 2):
            t = Decimal(r['time']) * 20
            y = Decimal(r['later_at_384']) * 1_000_000
            assert int(t) == t and int(y) == y
            key = r['recording_384'], r['recording_705']
            files[key].append(Point(int(t), int(y), int(r['whale']), i))
    assert sum(map(len, files.values())) == 824 and len(files) == 98
    assert len({p.track for f in files.values() for p in f}) == 235
    assert sum(len({p.track for p in f}) for f in files.values()) == 235
    return files


def clock(points, r, constant=False):
    """Return an exact intercept and slope or None for an empty intersection."""
    if not points:
        return 0, 0
    for sign in (1, -1):
        low = Fraction(0)
        high = 0 if constant else None
        for i, j in product(points, repeat=2):
            # For slope sign*q, q >= 0, lower intercept i <= upper j iff u <= q*v.
            u = i.lag - j.lag - 2 * r
            v = sign * (i.time - j.time) + 2
            if v > 0 and u > 0:
                low = max(low, Fraction(u, v))
            elif v < 0:
                bound = Fraction(u, v)
                high = bound if high is None else min(high, bound)
            elif v == 0 and u > 0:
                break
            if high is not None and low > high:
                break
        else:
            b = sign * low
            a = max(p.lag - b * p.time for p in points) - r - abs(b)
            assert all(abs(p.lag - a - b * p.time) <= r + abs(b) for p in points)
            return a, b
    return None


def vertices(points, r, constant):
    """Independent check. A largest feasible set has a witness at a signed
    half-plane vertex, either zero slope or two simultaneous equalities.
    Work with integer multiples of each candidate's positive denominator.
    """
    tracks = {p.track for p in points}
    best = len(tracks)
    for sign in (1, -1):
        # a = h - q*x, one boundary of a strip, q >= 0
        edges = [(i.lag + s * r, sign * i.time - s)
                 for i in points for s in (-1, 1)]
        candidates = {(h, 0, 1) for h, x in edges}
        if not constant:
            for (h, x), (k, y) in combinations(edges, 2):
                if x == y or (h - k) * (x - y) <= 0:
                    continue
                den = abs(x - y)
                num = abs(h - k)
                candidates.add((h * den - num * x, sign * num, den))
        for a, b, d in candidates:
            lost = {p.track for p in points
                    if abs(a + b * p.time - p.lag * d) > r * d + abs(b)}
            best = min(best, len(lost))
            if best == 0:
                return 0
    return best


def omit(points, r, constant=False):
    tracks = sorted({p.track for p in points})
    for k in range(len(tracks) + 1):
        for bad in combinations(tracks, k):
            ok = clock([p for p in points if p.track not in bad], r, constant)
            if ok is not None:
                assert vertices(points, r, constant) == k
                return bad
    raise AssertionError('empty set must fit')


def tests():
    def toy(lags):
        return [Point(100 * i, lag, i, 2 + i) for i, lag in enumerate(lags)]
    assert omit(toy([500, 1500, 2500]), 5) == ()
    assert len(omit(toy([500, 1500, 2500]), 5, True)) == 2
    assert len(omit(toy([0, 100, 0]), 5)) == 1
    assert omit(toy([0, 10, 0]), 5) == ()
    assert omit(toy([7]), 0) == ()
    assert omit(toy([0, -300, -608]), 0) == ()
    assert len(omit(toy([0, -300, -620]), 0)) == 1
    print('Toy clocks OK')


def run(files, mm, speed=1500, ms=10, constant=False, show=False):
    r = mm * 1000 + speed * (ms * 1000 + 5)
    rows = {}
    example = None
    for key, raw in sorted(files.items()):
        pts = [Point(p.time - raw[0].time, p.lag * speed, p.track, p.line) for p in raw]
        bad = omit(pts, r, constant)
        rows[key] = (len(pts), len({p.track for p in pts}), int(bool(bad)),
                     len(bad), int(len(bad) > 1))
        if show and bad:
            print('omit', *key, *bad)
            if example is None:
                for n in range(1, len(pts) + 1):
                    example = next((s for s in combinations(pts, n)
                                    if clock(s, r, constant) is None), None)
                    if example is not None:
                        print('smallest conflicting subset in this file, line track time lag')
                        for p in example:
                            print(p.line, p.track, f'{(p.time + raw[0].time)/20:.1f}',
                                  f'{p.lag / speed / 1e6:.5f}')
                        break
    return rows


def date(k):
    return k[0].split('.')[1][:8]


def counts(rows, select=lambda day: True):
    data = [v for k, v in rows.items() if select(date(k))]
    return (len(data), *map(sum, zip(*data)))


def threshold(files, budget):
    """Post hoc. Smallest nonnegative integer separation in mm that works,
    allowing 'budget' total whole-track deletions across all file pairs.
    """
    def cost(mm):
        total = 0
        for raw in files.values():
            points = [p._replace(lag=p.lag * 1500) for p in raw]
            r = 10005 * 1500 + 1000 * mm
            if clock(points, r) is None:
                total += len(omit(points, r))
            if total > budget:
                return total
        return total
    lo, hi = -1, 281000
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if cost(mid) <= budget:
            hi = mid
        else:
            lo = mid
    # Check both sides by the full routine including the vertex search.
    assert counts(run(files, hi))[4] <= budget
    assert hi == 0 or counts(run(files, hi - 1))[4] > budget
    return hi


def main():
    tests()
    files = read()
    days = sorted(set(map(date, files)))
    assert len(days) == 12
    print('Columns: file pairs, windows, tracks, incompatible pairs, tracks to omit,',
          'pairs requiring at least two omissions')
    primary = []
    for mm in [100000, 281000]:
        print('Distance in mm', mm)
        rows = run(files, mm, show=True)
        primary.append(rows)
        print('all', *counts(rows))
        print('through 4 Nov', *counts(rows, lambda d: d <= '20191104'))
        for day in days:
            print(day, *counts(rows, lambda d: d == day),
                  'without', *counts(rows, lambda d: d != day))
    a, b = primary
    diff = [counts(a)[4] - counts(b)[4]]
    for day in days:
        diff.append(counts(a, lambda d: d != day)[4] - counts(b, lambda d: d != day)[4])
    early = counts(a, lambda d: d <= '20191104')[4] - counts(b, lambda d: d <= '20191104')[4]
    print('Extra omissions overall and leaving each date out', *diff)
    print('Extra through 4 Nov', early, 'passes', min(diff) >= 5 and early >= 1)
    print('Sensitivity: mm, m/s, slack ms, constant only, six count columns')
    for mm in [100000, 281000]:
        for c, slack, fixed in [(1500, 10, True), (1500, 0, False),
                                (1500, 20, False), (1400, 10, False)]:
            print(mm, c, slack, fixed, *counts(run(files, mm, c, slack, fixed)))
    for mm in [89037, 273000, 296000]:
        print(mm, 1500, 10, False, *counts(run(files, mm)))

    print('Post hoc minimum mm at deletion budgets 0, 1, 5',
          *(threshold(files, k) for k in [0, 1, 5]))


if __name__ == '__main__':
    main()
