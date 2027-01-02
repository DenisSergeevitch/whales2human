"""Minimum repeated sources, hidden calls and label repairs. No data needed."""

from dataclasses import dataclass
from itertools import pairwise

FREE, A, B, BOTH = range(4)


@dataclass(frozen=True)
class Run:
    """One code per anchor. Each gap has two tuples of local interior claims."""
    anchors: tuple
    gaps: tuple


def choices(mark):
    # A true positive can only be retained or released. FREE is a fresh source.
    for source in (FREE, A, B):
        if source & mark == source:
            yield source, mark.bit_count()-source.bit_count()


def same(a, b):
    return int(a != FREE and a == b)


def deficit(first, last, a, b, m):
    """Minimum repeated adjacencies for arbitrary interior order."""
    return max(0, 2*a-m-1+(first == A)+(last == A),
               2*b-m-1+(first == B)+(last == B))


def local(first, last, gap):
    """Pareto options for interior edits with endpoints already selected."""
    left, right = gap
    a, b, m = left.count(A), right.count(B), len(left)+len(right)
    h = deficit(first, last, a, b, m)
    yield 0, h
    if h:
        for i in range(1, min(max(a, b), (h+1)//2)+1):
            yield i, max(0, h-2*i)


def prune(pairs):
    """Increasing error count, retaining strict improvements in hidden starts."""
    best = None
    curve = {}
    for e, h in sorted(pairs):
        if best is None or h < best:
            curve[e] = best = h
    return curve


def combine(left, right):
    return prune((a+b, x+y) for a, x in left.items() for b, y in right.items())


def total(curves):
    t = {0: 0}
    for c in curves:
        t = combine(t, c)
    return t


def frontier(run):
    """Return all undominated (Focal corrections, extra hidden calls) pairs."""
    assert len(run.anchors) == len(run.gaps)+1
    state = {src: {cost: 0} for src, cost in choices(run.anchors[0])}
    for mark, gap in zip(run.anchors[1:], run.gaps, strict=True):
        future = {}
        for last, cost in choices(mark):
            future[last] = prune((e+cost+d, h+extra)
                                 for first, table in state.items()
                                 for d, extra in local(first, last, gap)
                                 for e, h in table.items())
        state = future
    result = prune(pair for curve in state.values() for pair in curve.items())
    assert min(result) == run.anchors.count(BOTH) and result[max(result)] == 0
    return result


def ordered(first, last, gap):
    """Start order within each list, including every possible interleaving."""
    left, right = gap
    state = {(0, 0, first): 0}
    for _ in range(len(left)+len(right)):
        nxt = {}
        for (i, j, prior), h in state.items():
            for side, index, ni, nj in ((left, i, i+1, j), (right, j, i, j+1)):
                if index == len(side):
                    continue
                z = side[index]
                new = ni, nj, z
                value = h+same(prior, z)
                nxt[new] = min(nxt.get(new, value), value)
        state = nxt
    return min(h+same(prior, last) for (_, _, prior), h in state.items())


def two(first, last, gap):
    left, right = gap
    m = len(left)+len(right)
    a = left.count(A)+right.count(FREE)
    return deficit(first, last, a, m-a, m)


def control(run, mode):
    """Minimum errors at anchors only. Return global and separate local optima."""
    def options(mark):
        if mark == BOTH or (mark == FREE and mode == "two"):
            return (A, B)
        return (mark,)

    def cost(u, v, gap):
        if mode == "two":
            return two(u, v, gap)
        if mode == "ordered":
            return ordered(u, v, gap)
        return next(local(u, v, gap))[1]

    state = dict.fromkeys(options(run.anchors[0]), 0)
    independent = 0
    for (first, last), gap in zip(pairwise(run.anchors), run.gaps, strict=True):
        costs = {(u, v): cost(u, v, gap) for u in options(first) for v in options(last)}
        independent += min(costs.values())
        state = {v: min(h+costs[u, v] for u, h in state.items()) for v in options(last)}
    e = run.anchors.count(BOTH)
    if mode == "two":
        e += run.anchors.count(FREE)
    return e, min(state.values()), independent


def erase(run, index):
    """Delete an anchor and all incident intervals, without joining across it."""
    if index >= 2:
        yield Run(run.anchors[:index], run.gaps[:index-1])
    if index <= len(run.anchors)-3:
        yield Run(run.anchors[index+1:], run.gaps[index+1:])
