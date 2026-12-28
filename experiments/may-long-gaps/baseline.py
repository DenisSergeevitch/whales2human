"""T-2992 review: retain A durations under the original circular shift."""
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise
from operator import attrgetter
from pathlib import Path
import sys

sys.path.insert(0, str(Path("experiments/may-long-gaps").resolve()))
from check import early, may, flag_views, edges, group, union
from check_all import band, completed


def arcs(rows, length):
    """An arc starts at the A onset and lasts min(1 second, marked duration).
    Missing ends give no confirmed span. Arc endpoints have zero measure.
    """
    windows = [(t, min(1, d)) for t, d in rows if d is not None]
    cuts = sorted({0, length} | {x % length for t, w in windows for x in (t, t+w)})
    return sum((hi-lo for lo, hi in pairwise(cuts)
                if any(((lo+hi)/2-t) % length < w for t, w in windows)), Q())/length


def data(root, late, screen):
    calls = list(may(root, 'may') if late else early(root))
    flag_views(calls)
    all_rows, focus = [], []
    for unit in group(calls, attrgetter('unit')).values():
        unit.sort(key=attrgetter('begin'))
        pairs = list(edges(unit, late))  # also sets cluster IDs
        b = sorted(t for c in unit if c.role == 1 for t in c.times)
        a = [c for c in unit if c.role == 0]
        if screen:
            tol = Q(1, 1000)
            a = [c for c in a if all(bisect_left(b, t-tol) == bisect_right(b, t+tol)
                                      for t in c.times)]
        starts = [c.begin for c in a]
        values = {}
        for x, y in completed(unit, late):
            n = y.begin-x.end
            if n < 1:
                continue
            rows = [(c.begin-x.end, c.end-c.begin if c.complete else None)
                    for c in a[bisect_right(starts, x.end):bisect_right(starts, y.begin)]]
            h = any(t > n-1 for t, d in rows)
            o = any(t > n-1 and d is not None and t+d >= n for t, d in rows)
            c = union([t for t, d in rows], n, 1)
            p = arcs(rows, n)
            assert 0 <= p <= c <= 1 and o <= h
            values[x] = h, o, c, p
            all_rows.append((h, o))
        for (x, y, z), _, _ in pairs:
            l, r = y.begin-x.end, z.begin-y.end
            s, n = sorted((l, r))
            if n >= 1 and n > 2*s-1:
                focus.append(((band(s), band(n), l < r), values[y if l < r else x]))
    counts = len(all_rows), sum(h for h, _ in all_rows), sum(o for _, o in all_rows)
    if not screen:
        assert counts == ((240, 52, 45) if late else (956, 260, 237))
    print('all', 'May' if late else 'early', 'N hits ongoing', *counts)
    return focus


def compare(a, b):
    def rates(label, rows, other):
        own = Counter(k for k, _ in rows)
        w = [Q(other[k], other[k]+own[k]) for k, _ in rows]
        means = [sum(v*i for v, i in zip(column, w))/sum(w)
                 for column in zip(*(row for _, row in rows))]
        h, o, c, p = means
        n = sum(i > 0 for i in w)
        assert n == (238 if label == 'early' else 84)
        print(label, n, *(f'{float(x):.8f}' for x in (*means, o/h, p/c)))
        return h, o, c, p
    h, o, c, p = rates('early', a, Counter(k for k, _ in b))
    j, u, v, w = rates('May', b, Counter(k for k, _ in a))
    # Three different ratios. No expectation of a random ratio is taken.
    print('shares', *(f'{float(x):.8f}' for x in
                     ((o-u)/(h-j), (p-w)/(c-v), (h*p/c-j*w/v)/(h-j))))


if __name__ == '__main__':
    assert arcs([(Q(4), Q(1, 2)), (Q(1, 4), Q(1)), (Q(2), None)], Q(4)) == Q(5, 16)
    print('matched: N H ongoing C rotated_ongoing ongoing/H rotated_ongoing/C')
    print('shares: observed_gap rotated_gap observed_H_with_rotated_fractions')
    for screened in [False, True]:
        print('screen', screened)
        compare(data(Path(sys.argv[1]), False, screened), data(Path(sys.argv[1]), True, screened))
