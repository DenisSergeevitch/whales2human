"""Coupled clock envelopes in exact integer time units, no latency grid."""
from collections import defaultdict
from heapq import heappop, heappush
from itertools import pairwise
from panel import MS

LOW, REF, HIGH = (i*MS for i in (30, 100, 150))
ALLOWANCES = ((0, 0), (36, 0), (36, 5), (36, 72))


def gap_cost(u, v, marks, g, s, w, d):
    """First three counts remove active marks. Last counts failing gaps."""
    forced = [x for x in marks if x+g > u and x+s+w <= v]
    if not forced:
        return 0, 0, 0, 0
    peak = forced[0]
    a = last = 0
    for j, x in enumerate(forced):
        peak = max(peak, x-j*d)
        a += int(peak+s+(j+1)*d <= v)
        last += int(x+s+d <= v)
    onset = int(marks[0] == forced[0] and marks[0]+s+d > v)
    return len(forced)-a, len(forced)-last, onset, int(a < len(forced))


def cost(entry, g, s, w, d):
    ans = [0]*4
    for u, v in pairwise(entry.own):
        c = gap_cost(u, v, entry.external, g, s, w, d)
        for k, x in enumerate(c):
            ans[k] += x
    assert ans[0] >= ans[1] >= ans[2]
    return tuple(ans)


def blocks(cuts, lo, hi):
    """Singleton at the lower end. All other blocks are open-left, closed-right."""
    yield lo, lo
    pts = sorted({lo, hi} | {t for t in cuts if lo < t < hi})
    yield from pairwise(pts)


def rectangles(entry, m, w, d):
    """Project constant-cost clock rectangles onto r = s - g."""
    assert 0 <= w <= 2*m
    horizontal, vertical = set(), set()
    for u, v in pairwise(entry.own):
        possible = [x for x in entry.external if x+m > u and x-m+LOW <= v]
        for j, x in enumerate(possible):
            horizontal.add(u-x)
            vertical.add(v-x-w)
            for k in range(1, len(possible)-j+1):
                vertical.add(v-x-k*d)
    for a, b in blocks(horizontal, -m, m-w):
        for c, e in blocks(vertical, LOW-m, HIGH+m-w):
            left, right = c-b, e-a
            lc = c == e or left < LOW
            rc = a == b or right > HIGH
            left, right = max(LOW, left), min(HIGH, right)
            if left < right or (left == right and lc and rc):
                # Use a legal point, since impossible marks supply no cuts.
                g, s = min(b, e-LOW), min(e, b+HIGH)
                assert a <= g <= b and c <= s <= e and LOW <= s-g <= HIGH
                assert (a == b or a < g) and (c == e or c < s)
                yield left, right, lc, rc, cost(entry, g, s, w, d)


def atoms(all_cells):
    ends = {LOW, REF, HIGH}
    for cells in all_cells:
        for lo, hi, *_ in cells:
            ends.update((lo, hi))
    # Index 2i represents the exact endpoint, 2i+1 the next open interval.
    return {t: 2*i for i, t in enumerate(sorted(ends))}


def envelope(cells, where):
    """Componentwise lower envelope after first optimizing the local clock."""
    events = defaultdict(list)
    for lo, hi, lc, rc, charges in cells:
        i, j = where[lo]+int(not lc), where[hi]-int(not rc)
        assert i <= j
        events[i].append((charges, j))
    heaps = [[] for _ in range(4)]
    for i in range(2*len(where)-1):
        for charges, end in events.get(i, ()):
            for heap, charge in zip(heaps, charges):
                heappush(heap, (charge, end))
        for heap in heaps:
            while heap[0][1] < i:
                heappop(heap)
        yield tuple(heap[0][0] for heap in heaps)


def profiles(roster, m, w, d):
    cells = [list(rectangles(z, m*MS, w*MS, d*MS)) for z in roster]
    where = atoms(cells)
    return where, [list(envelope(c, where)) for c in cells]


def hidden_bound(entry, d, r):
    # All clock corrections zero. Subdivide only failing gaps.
    total = 0
    for u, v in pairwise(entry.own):
        if gap_cost(u, v, entry.external, 0, r, 0, d)[0]:
            pieces = (v-u+r-1)//r
            assert 15*MS*pieces <= v-u <= r*pieces
            total += pieces-1
    return total
