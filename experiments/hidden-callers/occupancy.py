"""An alternative shuffle that prohibits overlap in every speaker."""
from bisect import bisect_left
from fractions import Fraction as Q
from functools import lru_cache

from assignments import changes, orders, remember


@lru_cache(maxsize=1024)
def expectations(release, k):
    """Sum number of orders and total switches over proper labeled colorings."""
    zero = (0,)*k
    active = {(zero, zero, -1): (1, 0)}
    for i, stop in enumerate(release):
        after = {}
        for (counts, busy, prev), (ways, switches) in active.items():
            for j in range(k):
                if busy[j] > i:
                    continue
                new = counts[:j]+(counts[j]+1,)+counts[j+1:]
                locks = busy[:j]+(stop,)+busy[j+1:]
                free = tuple(z if z > i+1 else 0 for z in locks)
                state = (new, free, j)
                t, s = after.get(state, (0, 0))
                after[state] = (t+ways, s+switches+ways*(i > 0 and prev != j))
        active = after
    totals = {}
    for (counts, _, _), (ways, switches) in active.items():
        key = tuple(sorted(counts))
        t, s = totals.get(key, (0, 0))
        totals[key] = t+ways, s+switches
    # Sorting is valid only because every permutation of the names has
    # the same number of orders and the same expected switch count.
    return {key: Q(s, t) for key, (t, s) in totals.items()}


def matched(p, cap):
    assert not any(p.labels)
    cap = min(cap, p.m)
    starts = [t for t, _ in p.intervals]
    release = tuple(bisect_left(starts, e) for _, e in p.intervals)
    means = None
    if any(stop > i+1 for i, stop in enumerate(release)):
        means = expectations(release, cap+int(p.n > p.m))
    out = {}
    for counts, (lo, hi, _, _) in orders(p.adjacent, p.releases, p.labels, cap).items():
        h = p.m-max(counts, default=0)
        if means is None:
            low, high = p.value(counts, lo), p.value(counts, hi)
        else:
            all_counts = counts+((p.n-p.m,) if p.n > p.m else ())
            key = tuple(sorted(all_counts))
            baseline = p.n*(changes(p.word)-means[key])
            low, high = baseline+p.n*lo, baseline+p.n*hi
        remember(out, h, low, high)
    return out


def spanning(roster):
    """Indices of all pieces intersecting another piece on this recording."""
    spans = [(p.rows[0].tag, p.rows[0].rec, p.rows[0].t, max(x.end for x in p.rows))
             for p in roster.kept]
    out = set()
    for i, (tag, rec, x, y) in enumerate(spans):
        for j, (other, recording, a, b) in enumerate(spans[:i]):
            if (other, recording) == (tag, rec) and max(x, a) < min(y, b):
                out.update((i, j))
    return out
