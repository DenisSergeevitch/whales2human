"""All feasible orders of the old labels, then insertions in surviving gaps."""
from collections import defaultdict
from dataclasses import replace
from functools import lru_cache
from fractions import Fraction as Q
import numpy as np


def orders(block, delta):
    """Layer i records (ones already used, next old bit).

    Only the earliest unused mark of each old role need be considered.
    A later one of those two options must beat the other's upper endpoint.
    """
    if block.fixed and len(block) >= 2:
        mid = replace(block, times=block.times[1:-1], word=block.word[1:-1], fixed=False)
        x = block.word[0]
        body = tuple(tuple((j+x, v) for j, v in layer) for layer in orders(mid, delta))
        return (((0, x),),) + body + (((sum(block.word[:-1]), block.word[-1]),),)
    t = [[u for u, x in zip(block.times, block.word) if x == b] for b in (0, 1)]
    reachable = {0}
    out = []
    for i in range(len(block)):
        layer = []
        for j in sorted(reachable):
            k = i-j, j
            for b in (0, 1):
                if k[b] == len(t[b]):
                    continue
                other = 1-b
                if k[other] == len(t[other]) or t[b][k[b]]-delta < t[other][k[other]]:
                    layer.append((j, b))
        out.append(tuple(layer))
        reachable = {j+b for j, b in layer}
    assert reachable == {sum(block.word)}
    return tuple(out)


@lru_cache(maxsize=2048)
def kept(graph, limit):
    """At fixed counts and endpoints keep the fewest changes.

    A path is stored as pairs of bits (old, corrected) in one integer.
    """
    n = len(graph)
    active = {0: {(0, 0, -1, -1): (0, 0)}}
    for layer in graph:
        after = defaultdict(dict)
        for j, old in layer:
            target = after[j+old]
            for (e, b, first, last), (s, path) in active[j].items():
                for x in (0, 1):
                    cost = e+(old != x)
                    if cost > limit:
                        continue
                    k = cost, b+x, x if first == -1 else first, x
                    value = s+(last != -1 and last != x)
                    if k not in target or value < target[k][0]:
                        target[k] = value, 4*path+2*old+x
        active = after
    (last,) = active.values()
    candidates = {}
    for (e, b, left, right), (s, path) in last.items():
        # Complement the calculation (not the data) if ones are more frequent.
        minority = min(b, n-b)
        h = left+right if b <= n-b else 2-left-right
        k = e, minority, h
        if k not in candidates or s < candidates[k][0]:
            candidates[k] = s, path
    return tuple((e, b, h, s, path) for (e, b, h), (s, path) in sorted(candidates.items()))


def additions(n, costs, cap, length):
    """Numerator of the best U-S for each terminal state and #insertions m."""
    m = np.arange(length+1, dtype=np.int64)[None, :]
    total = n+m
    b, h, s = np.array([z[1:4] for z in costs], dtype=np.int64).T[:, :, None]
    # Number of ones bringing the smaller count as close to balance as possible.
    y = np.minimum(m, total//2-b)

    def gain(j):
        # At most cap starts per gap. Every paid same-zero gap adds two turns.
        a = b+j
        switches = np.maximum(s, 2*((j+cap-1)//cap)-2*b+h)
        return 2*a*(total-a) - switches*total

    # Last free slot, or the balanced target if that comes first.
    free = b+(s-h)//2
    best = gain(np.minimum(y, cap*free))
    if cap == 1:
        return best
    # In a paid gap, fill to its end or the balancing target.
    # Among fully filled gaps, the objective is a concave quadratic.
    best = np.maximum(best, gain(y))
    vertex = ((cap-1)*total-2*cap*b)//(2*cap**2)
    for k in (vertex, vertex+1):
        j = np.minimum(y, cap*np.maximum(free, k))
        best = np.maximum(best, gain(j))
    return best


@lru_cache(maxsize=4096)
def profile(graph, budget, cap, length):
    # Every row is for an exact flip count. Entries within a column all
    # have a common denominator n+m, so compare the integer numerators.
    states = kept(graph, budget)
    costs = np.array([z[0] for z in states])
    idx = np.flatnonzero(np.r_[True, costs[1:] != costs[:-1]])
    assert np.array_equal(costs[idx], np.arange(budget+1))
    return np.maximum.reduceat(additions(len(graph), states, cap, length), idx, axis=0)


def packed(block, delta, budget, cap, maximum, trim=True):
    n = len(block)
    length = min(cap*(n-1), maximum, n if trim else maximum)
    graph = orders(block, delta)
    # Complementing the corrected labels and all insertions leaves the
    # score unchanged and costs n-e instead of e flips.
    return profile(graph, min(budget, n//2), cap, length)


def turns(w):
    return sum(a != b for a, b in zip(w, w[1:]))


def place(word, count, ones, cap):
    """Fill the same-label slots first, mixed ones next, then spill."""
    n = len(word)
    slots = [[0, 0] for _ in range(n-1)]
    left = [count-ones, ones]

    def fill(b, indices):
        for i in indices:
            if not left[b]:
                return
            number = min(cap-sum(slots[i]), left[b])
            slots[i][b] += number
            left[b] -= number

    for b in (0, 1):
        fill(b, (i for i in range(n-1) if word[i] == word[i+1] == b))
    for b in (0, 1):
        fill(b, (i for i in range(n-1) if word[i] != word[i+1]))
    for b in (0, 1):
        fill(b, (i for i in reversed(range(n-1)) if word[i] == word[i+1] == 1-b))
    assert left == [0, 0]
    return [[x]*a[x]+[1-x]*a[1-x] for x, a in zip(word, slots)]


def schedule(block, old, delta):
    """Exhibit strictly increasing corrected times using a positive slack."""
    stream = [iter(t for t, x in zip(block.times, block.word) if x == 0),
              iter(t for t, x in zip(block.times, block.word) if x == 1)]
    times = [next(stream[x]) for x in old]
    assert sorted(times) == list(block.times)
    gap = Q(1)
    for i, t in enumerate(times):
        for v in times[i+1:]:
            gap = min(gap, v-t if block.fixed and i == 0 else v-(t-delta))
    assert gap > 0
    epsilon = gap/len(times)
    adjusted = [times[0] if block.fixed else times[0]-delta]
    for v in times[1:]:
        adjusted.append(max(v-delta, adjusted[-1]+epsilon))
    if block.fixed:
        adjusted[-1] = times[-1]
        assert adjusted[0] == block.times[0] and adjusted[-1] == block.times[-1]
    assert all(t-delta <= v <= t for t, v in zip(times, adjusted))
    return adjusted


def witness(block, delta, errors, count, cap, numerator):
    """Check time, edit costs and score without the capacity formula."""
    n, total = len(block), len(block)+count
    states = [z for z in kept(orders(block, delta), errors) if z[0] == errors]
    for idx, (_, _, _, _, path) in enumerate(states):
        if additions(n, [states[idx]], cap, count)[0, count] != numerator:
            continue
        bits = tuple(map(int, format(path, f'0{2*n}b')))
        old, word = bits[::2], bits[1::2]
        assert sum(u != v for u, v in zip(old, word)) == errors
        times = schedule(block, old, delta)
        for ones in range(count+1):
            slots = place(word, count, ones, cap)
            final, shifted = [word[0]], [times[0]]
            for i, sub in enumerate(slots):
                assert len(sub) <= cap
                for j, x in enumerate(sub, 1):
                    final.append(x)
                    shifted.append(times[i]+j*(times[i+1]-times[i])/(1+len(sub)))
                final.append(word[i+1])
                shifted.append(times[i+1])
            assert len(final) == len(shifted) == total
            assert all(x < y for x, y in zip(shifted, shifted[1:]))
            b = sum(final)
            s = turns(final)
            if 2*b*(total-b)-s*total == numerator:
                return s, Q(2*b*(total-b), total)
    raise AssertionError('No valid attainment')
