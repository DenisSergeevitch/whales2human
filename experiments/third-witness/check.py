"""Independent alignment calculation and a second enumeration of the queries."""
from collections import Counter
from decimal import Decimal as D
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import witness as w


@lru_cache(maxsize=None)
def lcs(a, b, first):
    """Longest common subsequence by DP at every possible minimum lag."""
    if not a or not b:
        return False
    need = max(3, -(-3 * min(len(a), len(b)) // 5))
    for lo in sorted({x-y for x in a for y in b}):
        hi = lo + D('.005')
        if first and not lo <= 0 <= hi:
            continue
        p = [0] * (len(b)+1-int(first))
        for x in a[int(first):]:
            q = [0] * len(p)
            for k, y in enumerate(b[int(first):], 1):
                q[k] = max(p[k], q[k-1], p[k-1] + int(lo <= x-y <= hi))
            p = q
        if max(p) + int(first) >= need:
            return True
    return False


def close(left, right):
    delta = [y.start-x.start for x, y in zip(left, right)]
    return all(abs(a-b) <= D('.4') for a, b in combinations(delta, 2))


def recount(panel, first):
    views, days, edges = panel
    totals = Counter(days=len(days), groups=len({g for g, _ in days.values()}),
                     views=len(views))
    groups = {g: [Counter(), Counter()] for g, _ in days.values()}

    def pair(x, y):
        return lcs(x.clicks, y.clicks, first)

    def triple(t):
        return all(pair(x, y) for x, y in combinations(t, 2))

    for group, tags in days.values():
        for u, v in combinations(tags, 2):
            c = [views[t] for t in tags if t != u and t != v]
            a, b = views[u], views[v]
            raw = edges[u, v]
            totals.update(pairs=1, triples=int(bool(c)), links=len(raw))
            links = []
            for i, j, part in sorted(raw):
                if part or sum(x == i or y == j for x, y, _ in raw) != 1:
                    continue
                totals['unique'] += 1
                totals['usable'] += bool(a[i].clicks and b[j].clicks)
                if pair(a[i], b[j]):
                    links.append((i, j))
            totals['matched'] += len(links)
            for k, (i, j) in enumerate(links):
                for size in (2, 3):
                    if links[k:k+size] != [(i+z, j+z) for z in range(size)]:
                        continue
                    totals[f'consecutive{size-1}'] += 1
                    target = list(zip(a[i:i+size], b[j:j+size]))
                    l, r = target[0], target[-1]
                    if not close(l, r) or not all(
                        x.run == y.run and 0 < y.start - x.start <= 10
                        for x, y in zip(l, r)
                    ):
                        continue
                    count = groups[group][size-2]
                    count['questions'] += 1
                    if not c:
                        continue
                    count['third'] += 1
                    possibilities = []
                    usable = [x for x in c[0] if x.clicks]
                    for s, t in combinations(usable, 2):
                        low, high = (*l, s), (*r, t)
                        if (s.run != t.run or not close(low, high)
                                or not triple(low) or not triple(high)):
                            continue
                        points = []
                        for x in usable:
                            if s.start < x.start < t.start:
                                d = min(x.start - s.start, t.start - x.start)
                                matched = False
                                if size == 3:
                                    mid = (*target[1], x)
                                    matched = triple(mid) and close(low, mid) and close(mid, high)
                                points.append((d, matched))
                        possibilities.append(points)
                    if possibilities:
                        count.update(placed=1, placements=len(possibilities),
                                     unique=int(len(possibilities) == 1))
                        for root, cut in [('guard', D('.4')), ('open', 0)]:
                            tests = [[hit for d, hit in p if d > cut] for p in possibilities]
                            count[root + '_forced'] += all(tests)
                            count[root + '_possible'] += any(tests)
                            if size == 3:
                                count[root + '_recovered'] += all(map(any, tests))
                                count[root + '_maybe'] += any(map(any, tests))
    return totals, groups


def toy():
    def event(t, x, y):
        return w.Mark(D(t), 1, (D(0), D(x), D(y)))

    a = event('0', '.1', '.22')
    b = event('1', '.08', '.19')
    c = event('2', '.25', '.4')

    def call(third):
        return w.classify((a, a), (c, c), (b, b), third, True)

    # Blinding: no hidden middle or C link is passed to the interval detector.
    assert call([a, b, c])['guard_recovered'] == 1
    assert call([a, c])['placed'] == 1 and call([a, c])['open_possible'] == 0
    assert call([a, b])['placed'] == 0
    d = event('4', '.1', '.22')
    e = event('6', '.25', '.4')
    two = call([a, b, c, d, e])
    assert two['placements'] == 2 and two['guard_possible'] and not two['guard_forced']
    near = event('.4', '.08', '.19')
    assert call([a, near, c])['open_forced'] and not call([a, near, c])['guard_forced']
    for dx in ('.004999', '.005', '.005001'):
        shifted = event('0', '.1', D('.22')+D(dx))
        for test in (lcs, w.aligned):
            assert test(a.clicks, shifted.clicks, True) == (D(dx) <= D('.005'))
    print('Synthetic recovery, silence, missing endpoints, ambiguity and two boundaries OK')


if __name__ == '__main__':
    toy()
    tools = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / 'tools'
    panel = w.inputs(sys.argv[1], tools)
    for first in (True, False):
        assert w.census(panel, first) == recount(panel, first)
        assert w.census(panel, first) == w.census(panel, first, lcs)
        print('Recount and lag-band DP agree, first =', first)
