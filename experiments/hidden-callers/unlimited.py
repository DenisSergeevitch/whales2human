"""An unlimited number of other speakers. No identity anchors."""
from collections import Counter

from assignments import decode, remember


def unrestricted(p, occupy=True):
    """Preserve the minimum up to each cost, which suffices for the first crossing."""
    assert not any(p.labels)
    release = p.releases if occupy else tuple(range(1, p.m+1))
    # Nominate a reusable speaker. Each other speaker has only one run.
    # State gives count and release of the nominee, then current other run.
    active = {(0, 0, 0): (0, 0)}
    for i, adj in enumerate(p.adjacent):
        new = {}

        def add(key, cost, code):
            if key not in new or new[key][0] > cost:
                new[key] = cost, code

        for (used, busy, run), (value, path) in active.items():
            free = busy if busy > i+1 else 0
            if busy <= i:
                until = release[i] if release[i] > i+1 else 0
                add((used+1, until, 0), value+2*used+1+p.n*(adj and run > 0), 3*path)
            add((used, free, 1), value+1+p.n*adj, 3*path+1)
            if adj and run and release[i-1] <= i:
                add((used, free, run+1), value+2*run+1, 3*path+2)
        active = new
    out = {}
    for (used, _, _), (value, path) in active.items():
        labels = []
        fresh = 0
        for x in decode(path, p.m, 3):
            fresh += int(x == 1)
            labels.append(fresh if x else 0)
        assert labels.count(0) == used
        h = p.m-max(Counter(labels).values(), default=0)
        num = p.binary+value-p.m**2
        if h not in out or num < out[h][0]:
            assert p.verify(labels, occupy) == num and h <= p.m-used
            # No paired maximum claimed in this variant.
            remember(out, h, num, num)
    assert min(a for a, _ in out.values()) == minimum(p, occupy)
    assert min(out) == first(p, occupy)
    return out


def first(p, occupy):
    if not occupy:
        return 0
    intervals = [span for bit, span in zip(p.word, p.intervals) if not bit]
    taken = []
    for t, e in sorted(intervals, key=lambda x: x[1]):
        if not taken or taken[-1] <= t:
            taken.append(e)
    return p.m-len(taken)


def minimum(p, occupy):
    """Sum balanced partitions of stretches with no compulsory change."""
    lengths = []
    forced = 0
    for i, bit in enumerate(p.word):
        if bit:
            continue
        if not i or p.word[i-1]:
            lengths.append(1)
        elif occupy and p.intervals[i-1][1] > p.intervals[i][0]:
            forced += 1
            lengths.append(1)
        else:
            lengths[-1] += 1

    def cost(length, parts):
        d, r = divmod(length, parts)
        return p.n*(parts-1)+(parts-r)*d*d+r*(d+1)**2

    extra = p.n*forced+sum(min(cost(k, q) for q in range(1, k+1)) for k in lengths)
    return p.binary+extra-p.m**2
