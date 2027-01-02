"""T-3921. A conservative certificate even when selection is repeated."""
from collections import Counter
from functools import lru_cache


def gap_range(times, labels, sizes):
    """Relax the requirement to hit each group contained in this sector.

    Number the possible retained rows 0..m-1. Add sentinels -1 and m.
    A valid path from i to j cannot skip the entire span of a required
    group. Interleaved spans may admit extra paths. This widens bounds.
    """
    low, high = {-1: 0}, {-1: 0}
    seen, first, left = Counter(), {}, -1
    m = len(times)
    for j in range(m+1):
        low[j], high[j] = m+1, -1
        for i in range(left, j):
            hit = int(i >= 0 and j < m and 0.25 < times[j]-times[i] < 1.6)
            low[j] = min(low[j], low[i]+hit)
            high[j] = max(high[j], high[i]+hit)
        if j < m:
            g = labels[j]
            first.setdefault(g, j)
            seen[g] += 1
            if seen[g] == sizes[g]:
                left = max(left, first[g])
    return low[m], high[m]


def windows(edges):
    """Net sign of each physical interval. Partial overlaps may relax separately."""
    w = Counter()
    for row in edges.tolist():
        for i, pair in enumerate(zip(row, row[1:])):
            w[pair] += 1 if i >= 12 else -1
    return w


def activity(times, labels, sizes, w):
    """Cell must be on if it contains two entire groups. A singleton cannot turn on."""
    from bisect import bisect_left
    lo = hi = 0
    for (a, b), sign in w.items():
        i, j = bisect_left(times, a), bisect_left(times, b)
        if j-i < 2:
            continue
        here = Counter(labels[i:j])
        if sum(n == sizes[g] for g, n in here.items()) >= 2:
            lo += sign
            hi += sign
        else:
            lo += min(0, sign)
            hi += max(0, sign)
    return lo, hi


def enclose(f, ids, sizes, counts):
    """Bounds (min N, max N, min D, max D, min aligned D, max aligned D)."""
    cells = [windows(f.edges), windows(f.aligned)]
    cand = [i for i, n in enumerate(f.count) if n >= 30]
    rows, touched, whole = {}, {}, {}
    for i in cand:
        rows[i] = set(f.index[i].tolist())
        h = Counter(ids[j] for j in rows[i])
        touched[i] = set(h)
        whole[i] = {g for g, n in h.items() if n == sizes[g]}

    def blocked(i, j):
        # Largest possible count advantage of i over j. A tie goes to the left.
        return len(rows[i] - rows[j]) - len(whole[j] - touched[i]) < int(j < i)

    beats = {i: {j for j in cand if blocked(i, j)} for i in cand}
    close = {i: {j for j in cand if abs((j-i+180) % 360-180) < 13} for i in cand}
    forced = {i for i in cand if len(whole[i]) >= 30}
    zero = (0,)*6

    def hull(options):
        return tuple((max if j % 2 else min)(x) for j, x in enumerate(zip(*options)))

    @lru_cache(None)
    def winner(i):
        js = sorted(rows[i])
        times, labels = f.t[js].tolist(), [ids[j] for j in js]
        a, b = gap_range(times, labels, sizes)
        if b < 20:
            return zero
        keep = [len(f.starts)] * 2
        for w in cells:
            keep.extend(activity(times, labels, sizes, w))
        return hull([zero, keep]) if a < 20 else tuple(keep)

    @lru_cache(None)
    def suffix(available):
        # A stop is possible only if no remaining count is forced to be >= 30.
        options = [] if available & forced else [zero]
        for i in available:
            if available & beats[i]:
                continue
            rest = suffix(available - close[i])
            options.append(tuple(a+b for a, b in zip(winner(i), rest)))
        assert options
        return hull(options)

    result = suffix(frozenset(cand))
    counts["remaining sets"] += suffix.cache_info().currsize
    counts["possible winners"] += winner.cache_info().currsize
    return result
