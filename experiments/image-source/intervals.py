"""Replay: python3 -IB intervals.py /path/to/data. All H tested by 2-SAT."""
import sys
from decimal import Decimal
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marks import raw, sample, S

# Times in half-ticks. Subtracting the same clock offset affects no differences.
U = 2*S
LO, HI = 60*U, 300*U


def feasible(data, gap):
    """Return maximal closed intervals, including isolated points."""
    rows = [(2*i, a+b, 2*(b-a)) for i, pairs in enumerate(data.values())
            for a, b in pairs]
    g = gap*U
    fixed, forbidden, cuts = set(), set(), {LO, HI}
    for (i, t, l), (j, u, h) in combinations(rows, 2):
        d = t-u
        if abs(d) < g or 500*abs(l-h) > 3*abs(d):
            if i == j:
                return []
            fixed.update(((i, j), (i+1, j+1)))
        if i == j:
            continue
        for a, b, center in ((i+1, j, d), (i, j+1, -d)):
            x, y = center-g, center+g
            if x < HI and y > LO:
                forbidden.add((a, b, x, y))
                cuts.update(z for z in (x, y) if LO <= z <= HI)

    # Bit 2*i represents cut i. Bit 2*i+1 represents the open cell after it.
    # Literal 2*j+x means series j has path x. Its negation flips bit zero.
    values = sorted(cuts)
    pos = {x: 2*i for i, x in enumerate(values)}
    width = 2*len(values)-1
    n, all_h = 2*len(data), (1 << width)-1
    reach = [[all_h if i == j else 0 for j in range(n)] for i in range(n)]
    for a, b in fixed:
        reach[a][b ^ 1] = reach[b][a ^ 1] = all_h
    for a, b, x, y in forbidden:
        first = 0 if x < LO else pos[x]+1
        stop = width if y > HI else pos[y]
        mask = (1 << stop) - (1 << first)
        reach[a][b ^ 1] |= mask
        reach[b][a ^ 1] |= mask

    # Bitwise Floyd-Warshall on all implication graphs at once.
    for k, out in enumerate(reach):
        active = [(j, mask) for j, mask in enumerate(out) if mask]
        for row in reach:
            via = row[k]
            if via:
                for j, mask in active:
                    row[j] |= via & mask
    good = all_h
    for i in range(0, n, 2):
        good &= ~(reach[i][i+1] & reach[i+1][i])

    runs = []
    while good:
        left = (good & -good).bit_length()-1
        after = (good | (good-1)) + 1
        stop = (after & -after).bit_length()-1
        assert left % 2 == 0 and stop % 2 == 1  # finite union of closed sets
        runs.append((values[left//2], values[(stop-1)//2]))
        good &= -(1 << stop)
    return runs


def show(name, data):
    cache = {}

    def ask(g):
        if g not in cache:
            cache[g] = feasible(data, g)
        return cache[g]

    lo, hi = 0, 201
    while hi-lo > 1:
        m = (lo+hi)//2
        if ask(m):
            lo = m
        else:
            hi = m
    print(name, 'maximum whole g', lo or 'none', *(['capped'] if lo == 200 else []))
    for g in sorted({1, 10, 25, 50, 75, 100, lo} - {0}):
        text = ' '.join(f'[{Decimal(a)/U:f},{Decimal(b)/U:f}]' for a, b in ask(g))
        print('g', g, text or 'empty')


if __name__ == '__main__':
    (_, first), (_, second) = sample(raw(sys.argv[1]))
    assert not first.keys() & second.keys()
    assert [(len(d), sum(map(len, d.values()))) for d in (first, second)] == [(34, 156), (42, 226)]
    for label, data in (('first', first), ('second', second), ('joint', first | second)):
        show(label, data)
