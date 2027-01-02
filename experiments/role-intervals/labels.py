"""Exact distributions and minimum costs for binary interval labels."""

from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import pairwise


def changes(word):
    return sum(a != b for a, b in pairwise(word))


def unrestricted(word):
    a, n = sum(word), len(word)
    return Q(2*a*(n-a), n) if n else Q(0)


def layers(geometry, word, protected=(1,), tolerance=0, local=0):
    """Emit the graph of partial assignments, one layer per start.

    State = (ones so far, previous label, earliest free index of 0, of 1).
    An index of 0 means the role is available. The overlap comparison is
    strict. All releases are relative to the original, unshuffled onsets.
    """
    n = len(word)
    start = [t for t, _ in geometry]
    assert len(start) == n and all(x < y for x, y in pairwise(start))
    size = local or n
    states = {(0, -1, 0, 0)}
    for i, (_, end) in enumerate(geometry):
        if i % size == 0:
            stop = min(i+size, n)
            target = sum(word[:stop])
        release = bisect_left(start, end-tolerance, i+1)
        graph, following = {}, set()
        for state in states:
            k, _, r0, r1 = state
            edges = []
            for b in (0, 1):
                if (r0, r1)[b] or not (k+b <= target <= k+b+stop-i-1):
                    continue
                r = [r0, r1]
                if b in protected:
                    r[b] = release
                dest = (k+b, b, *(j if j > i+1 else 0 for j in r))
                edges.append(dest)
                following.add(dest)
            graph[state] = edges
        yield graph
        states = following


def step(u, v):
    return int(u[1] >= 0 and u[1] != v[1])


def mean(geometry, word, protected=(1,), tolerance=0, local=0):
    """Sum labels' multiplicities and first moments without histograms."""
    ways = {(0, -1, 0, 0): (1, 0)}
    for graph in layers(geometry, word, protected, tolerance, local):
        after = {}
        for u, edges in graph.items():
            n, s = ways[u]
            for v in edges:
                a, b = after.get(v, (0, 0))
                after[v] = a+n, b+s+n*step(u, v)
        ways = after
    return Q(sum(s for n, s in ways.values()), sum(n for n, s in ways.values()))


@dataclass
class Law:
    histogram: Counter
    marginal: list

    @property
    def average(self):
        return sum(self.marginal, Q(0))


def law(geometry, word, protected=(1,), tolerance=0, local=0):
    """Count complete labelings and each adjacent change on complete paths."""
    graph = list(layers(geometry, word, protected, tolerance, local))
    forward = [{(0, -1, 0, 0): 1}]
    # Use one integer to hold counts by total changes, with digits in
    # base 2^(n+1). Every coefficient counts a subset of 2^n words.
    width = len(word)+1
    packed = forward[0]
    for g in graph:
        ways, after = Counter(), Counter()
        for u, edges in g.items():
            for v in edges:
                ways[v] += forward[-1][u]
                after[v] += packed[u] << (width*step(u, v))
        forward.append(ways)
        packed = after
    total = sum(forward[-1].values())
    if not total:
        raise ValueError('No feasible labeling')
    poly = sum(packed.values())
    hist = Counter()
    for i in range(width):
        poly, count = divmod(poly, 1 << width)
        if count:
            hist[i] = count
    assert not poly and hist.total() == total

    suffix = Counter({s: 1 for s in forward[-1]})
    probs = []
    for i in reversed(range(len(word))):
        count = 0
        earlier = Counter()
        for u, edges in graph[i].items():
            for v in edges:
                earlier[u] += suffix[v]
                count += forward[i][u]*suffix[v]*step(u, v)
        suffix = earlier
        if i:
            probs.append(Q(count, total))
    assert sum(suffix.values()) == total
    result = Law(hist, list(reversed(probs)))
    assert result.average*total == sum(k*v for k, v in hist.items())
    return result


def convolve(parts):
    hist = Counter({0: 1})
    for part in parts:
        new = Counter()
        for a, na in hist.items():
            for b, nb in part.items():
                new[a+b] += na*nb
        hist = new
    return hist


def frontier(entries):
    """Retain the lowest switch count for each useful correction cost."""
    best = None
    for cost in sorted(entries):
        s, witness = entries[cost]
        if best is None or s < best:
            yield cost, (s, witness)
            best = s


def minimize(geometry, word, protected):
    # A corrected 0 -> 1 costs one pair. Restoring equal totals supplies
    # the partner 1 -> 0. Keep one minimizing binary word for each cost.
    ways = {(0, -1, 0, 0): {0: (0, 0)}}
    for actual, graph in zip(word, layers(geometry, word, protected), strict=True):
        after = defaultdict(dict)
        for u, edges in graph.items():
            for v in edges:
                b = v[1]
                a = after[v]
                for cost, (s, bits) in frontier(ways[u]):
                    k = cost+(b > actual)
                    z = s+step(u, v), 2*bits+b
                    a[k] = min(a[k], z) if k in a else z
        ways = after
    out = {}
    for w in ways.values():
        for k, z in w.items():
            out[k] = min(out[k], z) if k in out else z
    return dict(frontier(out))


def combine(frontiers):
    total = {0: (0, ())}
    for part in frontiers:
        out = {}
        for k, (s, sol) in total.items():
            for j, (v, bits) in part.items():
                if k+j not in out or s+v < out[k+j][0]:
                    out[k+j] = s+v, sol+(bits,)
        total = dict(frontier(out))
    return total


def witness(geometry, original, protected, bits):
    """Validate a reconstructed correction without using release states."""
    word = tuple(map(int, format(bits, f'0{len(original)}b')))
    assert len(word) == len(original) and sum(word) == sum(original)
    for i, b in enumerate(word):
        for j in range(i):
            if word[j] == b and b in protected:
                assert geometry[j][1] <= geometry[i][0]
    cost = sum(a != b for a, b in zip(original, word))
    assert cost % 2 == 0
    return cost//2, changes(word)


def failure(pieces, protected, benchmark):
    total = combine(minimize(p.geometry(), p.roles, protected) for p in pieces)
    prev = None
    for cost, (s, sol) in total.items():
        if s <= benchmark:
            check = [witness(p.geometry(), p.roles, protected, bits)
                     for p, bits in zip(pieces, sol, strict=True)]
            assert sum(k for k, _ in check) == cost
            assert sum(v for _, v in check) == s
            assert cost == 0 or prev > benchmark
            return cost, prev, s, sum(k > 0 for k, v in check)
        prev = s
    raise AssertionError('The minimum on the same support cannot exceed its mean')
