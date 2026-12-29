"""Follow-up stamp thresholds and a constructive upper bound. See scope.md."""
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rate as r


def events(pairs, k, shift):
    """All changes of feasibility in [0,2]. Shift is 0 or 4."""
    yield Q(0)
    yield Q(2)
    for p in pairs:
        yield (p.d-2*p.D)/6
        yield (p.d-2*p.D+r.LIMIT)/6
        yield (p.D-r.LIMIT)/2
        yield p.D/2
        yield (p.d-p.D)/8
    for p in pairs:
        diff = [p.D-2*z.D+z.d for z in pairs]  # c_p - a_z at e = 0
        for j, q in enumerate(pairs):
            yield diff[j]/8
            for sign in (-1, 1):
                for w in {0, shift}:
                    yield (diff[j]-sign*k*(p.d-q.d))/(8+sign*k*w)
        for i, j in combinations(range(len(pairs)), 2):
            yield (diff[i]+diff[j]-k*abs(pairs[i].d-pairs[j].d))/16


def stamp(pairs, k, shift):
    blocks = r.group(pairs, 'view')
    assert all(p.clearance > 4 for p in pairs)
    # Once harmless at e = 0, always harmless.
    active = [[p for p in block if r.rows([p], Q(0))] for block in blocks]
    cuts = sorted({t for block in active for t in events(block, k, shift) if 0 <= t <= 2})
    def fits(e):
        return all(r.allocation(r.rows(block, e), k, shift*e) is not None
                   for block in active)
    tests = sorted(set(cuts) | {(a+b)/2 for a, b in zip(cuts, cuts[1:])})
    states = [fits(e) for e in tests]
    assert not states[0] and states[-1] and states == sorted(states)
    i = states.index(True)
    edge = tests[i] if tests[i] in cuts else tests[i-1]
    return edge, fits(edge)


def indispensable(pairs, k, shift):
    def fails(block):
        return r.allocation(r.rows(block, 1), k, Q(shift)) is None
    lists = [block for block in r.group(pairs, 'view') if fails(block)]
    assert len(lists) == 1
    block = [p for p in lists[0] if r.rows([p], 1)]
    for size in range(1, len(block)+1):
        examples = [idx for idx in combinations(range(len(block)), size)
                    if fails([block[i] for i in idx])]
        if examples:
            break
    essential = [i for i in range(len(block)) if not fails(block[:i]+block[i+1:])]
    assert all(i in case for case in examples for i in essential)
    return (size, len(examples), len(essential),
            sum(not fails(r.reverse(block, i, 1)) for i in essential))


def at_edge(row, lows, rate, width):
    """Choose one high position that works at every rate strictly above rate."""
    start, stop = row.x, row.x + width
    cuts = {start, stop}
    for low in lows:
        if row.c >= low.a:
            delta = (row.c-low.a)/rate
            for x in (low.x-delta, low.x+delta):
                if start <= x <= stop:
                    cuts.add(x)
    order = sorted(cuts)
    for x in order + [(a+b)/2 for a, b in zip(order, order[1:])]:
        if all(row.c < t.a or (x != t.x and row.c-t.a <= rate*abs(x-t.x))
               for t in lows):
            return x
    return None


def construct(rr, rate, width):
    assert 0 < rate < r.inf
    if r.left_bound(rr, width)[0] < rate:
        return 0
    assert r.edge_bound(rr, width)[0] <= rate
    options = [i for i, u in enumerate(rr) if u.a > 0]
    for count in range(len(options)+1):
        for chosen in combinations(options, count):
            shifts = [min(width, u.a) if i in chosen else 0 for i, u in enumerate(rr)]
            fixed = [r.Row(u.x+z, u.a-z, u.c) for u, z in zip(rr, shifts)]
            low = {i for i, u in enumerate(rr) if u.c >= r.LIMIT}
            while all(fixed[i].a >= 0 for i in low):
                guides = [fixed[i] for i in low]
                high = {i: at_edge(u, guides, rate, width)
                        for i, u in enumerate(rr) if i not in low}
                add = {i for i, x in high.items() if x is None}
                if not add:
                    # Each low moved by exactly its chosen z, highs still free.
                    test = [fixed[i] if i in low else u for i, u in enumerate(rr)]
                    r.witness(test, high, rate+Q(1, 10**8), width)
                    return len(set(chosen) & low)
                low.update(add)
    return None


def main():
    all_pairs, eligible = r.read()
    pairs = eligible(all_pairs, True, 1)
    assert len(pairs) == 97
    assert pairs == eligible(all_pairs, True, 0) == eligible(all_pairs, True, 2)
    for k in (Q(0), r.TEST):
        for shift in (0, 4):
            edge, passed = stamp(pairs, k, shift)
            print('L', k, 'uncertain', int(bool(shift)), 'stamp_ms', edge,
                  'fits_at_edge', int(passed))
            print('size cases essential switch',
                  *indispensable(pairs, k, shift))
    wider = eligible(all_pairs, False, 1)
    for key in ('view', 'day', None):
        rr = [r.rows(block, 1) for block in r.group(wider, key)]
        lower = max(r.edge_bound(u, Q(4))[0] for u in rr)
        needed = [construct(u, lower, Q(4)) for u in rr]
        print('wider', key or 'all', 'lower', lower,
              'limit certified', int(None not in needed),
              'max_low_changes', max(needed) if None not in needed else 'open')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
