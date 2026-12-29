"""Cross-check by connected components and labeled colorings of the overlap graph."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import lcm

from assignments import Piece, bounded, decode, orders
from occupancy import matched
from unlimited import unrestricted


def parts(intervals):
    nodes = set(range(len(intervals)))
    while nodes:
        start = min(nodes)
        nodes.remove(start)
        queue = [start]
        for j in queue:
            t, e = intervals[j]
            neighbors = [i for i in nodes
                         if max(intervals[i][0], t) < min(intervals[i][1], e)]
            nodes.difference_update(neighbors)
            queue.extend(neighbors)
        assert sorted(queue) == list(range(start, start+len(queue)))
        yield start, start+len(queue)


def vectors(p, k, all_positions=False):
    """For each size vector, a bitset of switch totals, their sum and multiplicity."""
    fixed = not all_positions and 1 in p.labels
    positions = [i for i in range(p.n) if all_positions or not p.word[i]]
    intervals = [p.intervals[i] for i in positions]
    state = {((0,)*k, -1): (1, 0, 1)}
    for start, stop in parts(intervals):
        edges = [(i-start, j-start) for i in range(start, stop) for j in range(start, i)
                 if intervals[i][0] < intervals[j][1]]
        choices = []
        for v in product(range(k), repeat=stop-start):
            if fixed and any(a and (a == 1) != (j == 0)
                             for a, j in zip(p.labels[start:stop], v)):
                continue
            if any(v[i] == v[j] for i, j in edges):
                continue
            used = tuple(v.count(i) for i in range(k))
            extra = sum(positions[start+i] == positions[start+i-1]+1 and v[i] != v[i-1]
                        for i in range(1, len(v)))
            choices.append((used, v[0], v[-1], extra))
        new = {}
        adjacent = start > 0 and positions[start] == positions[start-1]+1
        for (total, last), (mask, s, w) in state.items():
            for used, first, final, extra in choices:
                counts = tuple(a+b for a, b in zip(total, used))
                delta = extra+int(adjacent and first != last)
                key = counts, final
                m, j, ways = new.get(key, (0, 0, 0))
                new[key] = (m | (mask << delta), j+s+delta*w, ways+w)
        state = new
    out = {}
    for (counts, _), (mask, s, w) in state.items():
        key = counts[:int(fixed)]+tuple(sorted(counts[int(fixed):], reverse=True))
        m, j, ways = out.get(key, (0, 0, 0))
        out[key] = m | mask, s+j, w+ways
    return out


def bounds(mask):
    return (mask & -mask).bit_length()-1, mask.bit_length()-1


def component_check(p, cap, with_null):
    k = min(cap, p.m)
    raw = vectors(p, k)
    saved = orders(p.adjacent, p.releases, p.labels, k)
    assert {v: bounds(mask) for v, (mask, _, _) in raw.items()} == {
        v: (lo, hi) for v, (lo, hi, _, _) in saved.items()}
    f = p.n-p.m
    if with_null:
        assert not any(p.labels)
        all_s = vectors(p, k+int(f != 0), True)
    switches = sum(a != b for a, b in zip(p.word, p.word[1:]))
    normal, timed = {}, {}
    for counts, (mask, _, _) in raw.items():
        h = sum(counts)-max(counts, default=0)
        lo, hi = bounds(mask)
        full = tuple(sorted(counts+((f,) if f else ()), reverse=True))
        ref = Q(sum(a*(p.n-a) for a in full), p.n)
        for out in ([normal, timed] if with_null else [normal]):
            if out is timed:
                _, s, w = all_s[full]
                ref = Q(s, w)
            candidate = (switches+lo-ref, ref-switches-hi)
            out[h] = min(out.get(h, candidate), candidate)
    for out, expected in ([(normal, bounded(p, k)), (timed, matched(p, k))] if with_null
                          else [(normal, bounded(p, k))]):
        assert {k: (v*p.n, -b*p.n) for k, (v, b) in out.items()} == expected
    return normal, timed


def crossing(fronts, result):
    """Independent check of all cheaper allocations and one explicit optimal allocation."""
    first = [min(f) for f in fronts]
    assert sum(first) == result.first
    assert sum(f[h][0] for h, f in zip(first, fronts)) == result.initial
    assert sum(min(f.values())[0] for f in fronts) == result.minimum
    if result.threshold is None:
        assert result.minimum > 0
        return None
    limit = result.threshold-result.first
    den = lcm(*(x.denominator for f in fronts for pair in f.values() for x in pair))
    best = [(0, 0)]+[None]*limit
    paths = []
    for h, f in reversed(list(zip(first, fronts))):
        new = [None]*(limit+1)
        path = [None]*(limit+1)
        for k, (x, y) in f.items():
            a = x.numerator*(den//x.denominator)
            b = y.numerator*(den//y.denominator)
            delta = k-h
            for i in range(delta, limit+1):
                prev = best[i-delta]
                if prev is None:
                    continue
                candidate = (prev[0]+a, prev[1]+b)
                if new[i] is None or candidate < new[i]:
                    new[i], path[i] = candidate, k
        best = new
        paths.append(path)
    if limit:
        assert Q(min(x for x in best[:-1] if x is not None)[0], den) == result.before > 0
    assert Q(best[-1][0], den) == result.low <= 0
    assert -Q(best[-1][1], den) == result.high
    picked = []
    for base, path, f in zip(first, reversed(paths), fronts):
        k = path[limit]
        a, b = f[k]
        picked.append((k, a, -b))
        limit -= k-base
    assert limit == 0 and sum(k for k, _, _ in picked) == result.threshold
    assert sum(a for _, a, _ in picked) == result.low
    assert sum(b for _, _, b in picked) == result.high
    return picked


def direct(p, k, occupy):
    """Short synthetic pieces only. Enumerate every labeled word."""
    fixed = 1 in p.labels
    options = {}
    for labels in product(range(k), repeat=p.m):
        if fixed and any(a and (a == 1) != (j == 0) for a, j in zip(p.labels, labels)):
            continue
        colors = iter(labels)
        word = [k if x else next(colors) for x in p.word]
        if occupy and any(word[i] == word[j] and p.intervals[j][1] > p.intervals[i][0]
                          for i in range(p.n) for j in range(i)):
            continue
        counts = tuple(labels.count(i) for i in range(k))
        h = p.m-max(counts, default=0)
        score = p.n*sum(a != b for a, b in zip(word, word[1:]))
        score -= sum(x*(p.n-x) for x in Counter(word).values())
        key = h, counts
        a, b = options.get(key, (score, score))
        options[key] = min(a, score), max(b, score)
    out = {}
    for (h, _), (a, b) in options.items():
        pair = (a, -b)
        out[h] = min(out.get(h, pair), pair)
    return {h: (a, -b) for h, (a, b) in out.items()}


def small():
    cases = free = checked = 0
    for n in range(1, 6):
        for bits in product(range(2), repeat=n):
            m = bits.count(0)
            for durations in ((1,)*n, (2,)*n, tuple(1 if i % 2 else 3 for i in range(n))):
                spans = tuple((i, i+d) for i, d in enumerate(durations))
                if any(bits[i] and bits[j] and spans[j][1] > i for i in range(n) for j in range(i)):
                    continue
                for tags in product((-1, 0, 1), repeat=m):
                    p = Piece(0, bits, spans, tags)
                    for occupy in (False, True):
                        for k in sorted({min(x, m) for x in (1, 2, 3)}):
                            assert direct(p, k, occupy) == bounded(p, k, occupy)
                            cases += 1
                        if any(tags):
                            continue
                        brute, kept = direct(p, m, occupy), unrestricted(p, occupy)
                        for limit in range(m+1):
                            def upto(f):
                                return min((a for h, (a, _) in f.items() if h <= limit), default=None)
                            assert upto(brute) == upto(kept)
                        free += 1
                    if not any(tags):
                        component_check(p, max(2, p.width), True)
                        checked += 1
    print('Short exhaustive tests | bounded', cases, '| unlimited', free, '| matched', checked)


def witness(p, cap, target, timed):
    """Recover one optimal pair. Compute both reference means on these counts."""
    k = min(cap, p.m)
    f = p.n-p.m
    h, a, b = target
    switches = sum(x != y for x, y in zip(p.word, p.word[1:]))
    all_s = vectors(p, k+int(f != 0), True)
    for counts, (lo, hi, left, right) in orders(p.adjacent, p.releases, p.labels, k).items():
        if h != sum(counts)-max(counts, default=0):
            continue
        full = tuple(sorted(counts+((f,) if f else ()), reverse=True))
        ordinary = Q(sum(x*(p.n-x) for x in full), p.n)
        _, s, w = all_s[full]
        feasible = Q(s, w)
        ref = feasible if timed else ordinary
        if (switches+lo-ref, switches+hi-ref) != (a, b):
            continue
        for code, extra in ((left, lo), (right, hi)):
            labels = decode(code, p.m, max(2, k))
            assert tuple(sorted((labels.count(i) for i in range(k)), reverse=True)) == counts
            assert p.verify(labels) == p.n*(switches+extra-ordinary)
        return switches+lo, switches+hi, ordinary, feasible
    raise AssertionError('No witness')
