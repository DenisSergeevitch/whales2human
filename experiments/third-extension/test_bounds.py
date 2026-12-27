"""Enumerate tiny instances, allowing crossings, omissions and recoloring."""
from itertools import combinations, product
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import U, WIDTHS, envelope, screen
from controls import score
from marks import compatible, omissions
from test_controls import feasible


def all_paths(a, b):
    def visit(path, first, available):
        yield frozenset(path)
        for i in range(first, len(a)):
            for j in available:
                candidate = path+[(i, j)]
                if feasible(a, b, candidate):
                    yield from visit(candidate, i+1, available-{j})
    return list(visit([], 0, set(range(len(b)))))


def union(left, right, n):
    # Index masks speed up the Cartesian product. Keep distinct pairings.
    def packed(items):
        for p in items:
            mask = sum((1 << i)+(1 << (j+n)) for i, j in p)
            yield mask, p

    table = list(packed(right))
    for used, p in packed(left):
        for other, q in table:
            if not used & other:
                yield p | q


def depth(a, b, pairs):
    # Independent recoloring rule by height in the conflict order.
    levels = {}
    for p in sorted(pairs, key=lambda e: b[e[1]]-a[e[0]]):
        levels[p] = 1+max((v for q, v in levels.items() if not compatible(a, b, p, q)),
                          default=0)
    return max(levels.values(), default=0)


def exercise(a, b, c, rng):
    single = all_paths(a, b)
    two = set(union(single, single, len(a)))
    f = max(map(len, two))
    optima = {p for p in two if len(p) == f}
    assert all(depth(a, b, p) <= 2 for p in two)
    m3, largest = 0, set()
    for p in union(two, single, len(a)):
        if len(p) > m3:
            m3, largest = len(p), set()
        if len(p) == m3:
            largest.add(p)

    used = set.union(*(set(p) for p in optima))
    residual = set()
    for p in optima:
        ia, ib = omissions(a, b, [p])
        free = [q for q in single if all(i in ia and j in ib for i, j in q)]
        truth = [max(len(q) for q in free if all(
            w is None or abs(b[j]-a[i]-c) <= w*U for i, j in q)) for w in WIDTHS]
        result = score([a[i] for i in ia], [b[j] for j in ib], ia, ib, c)
        assert [row[0] for row in result] == truth
        residual.add(truth[-1])
    # Inclusion test compared with recoloring a full pair set by depth.
    contains = any(p <= q for p in optima for q in largest)
    recolor = any(depth(a, b, p) <= 2 for q in largest for p in combinations(q, f))
    assert contains == recolor and max(residual) <= m3-f
    assert max(residual) < m3-f or contains

    cells = list(product(range(len(a)), range(len(b))))
    for scale in (1, 7):
        proof = [scale, [rng.randrange(scale+1) for _ in a], [rng.randrange(scale+1) for _ in b],
                 [[*e, rng.randint(-scale, scale)] for e in rng.sample(cells, 3)]]
        for k in range(3):
            cells = screen(a, b, cells, f, proof, k > 0)
            assert used.issubset(cells)
    return f, min(residual), max(residual), m3-f, contains


def main():
    rng = Random(3373)
    ticks = [0, 0, U//2, U, 2*U, 3*U, 10*U, 25*U, 100*U, 500*U]
    for _ in range(120):
        a, b = (sorted(rng.choices(ticks, k=rng.randint(3, 4))) for _ in range(2))
        exercise(a, b, rng.choice(ticks), rng)
    print('tiny cases 120, price screens 720')

    # If all marks are matched, the empty omission envelope is safe.
    a = [0, U, 3*U]
    tight = list(product(range(3), repeat=2))
    cert = [[[], []], [], [2, [0]*6, 1, []]]
    assert envelope(a, a, tight, 3, cert)[-1] == 1
    try:
        envelope(a, a, tight, 2, cert)
    except AssertionError:
        print('false omission envelope rejected')
    else:
        raise AssertionError('unexpected acceptance')

    for x, y, expected in [
        ([6, 13, 15, 75, 77, 86], [7, 49, 58, 69, 96, 106], (4, 1, 2, 2, True)),
        ([5, 37, 71, 72, 101, 106, 127, 141, 146],
         [30, 60, 87, 93, 102, 127, 136, 143, 181], (7, 1, 1, 2, False)),
    ]:
        answer = exercise([t*U for t in x], [t*U for t in y], 0, rng)
        assert answer == expected
        print('marks per side', len(x), 'F L H D contains', *answer)


if __name__ == '__main__':
    main()
