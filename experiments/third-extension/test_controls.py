"""Independent small-instance checks of exact clique scores and perturbations."""
from itertools import combinations, permutations, product
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from controls import U, WIDTHS, score, draw, inject, runs, generator


def feasible(a, b, path):
    """Reachable interval of a lag curve, in thousandths of a tick."""
    lo = hi = previous = None
    for t, d in sorted((a[i]+b[j], 1000*(b[j]-a[i])) for i, j in path):
        if previous is None:
            lo, hi = d-1000*U, d+1000*U
        else:
            lo = max(d-1000*U, lo-3*(t-previous))
            hi = min(d+1000*U, hi+3*(t-previous))
        if lo > hi:
            return False
        previous = t
    return True


def paths(n, m, r):
    for left in combinations(range(n), r):
        for right in permutations(range(m), r):
            yield tuple(zip(left, right))


def brute(a, b, ar, br, c, planted=()):
    best = [[0, 0, 0, False] for w in WIDTHS]
    for r in range(1, min(len(a), len(b))+1):
        for path in paths(len(a), len(b), r):
            if not feasible(a, b, path):
                continue
            touched = len(set(planted) & set(path))
            out = max(abs(b[j]-a[i]-c) for i, j in path)
            multiple = (not planted and r == 3 and len({ar[i] for i, _ in path}) >= 2
                        and len({br[j] for _, j in path}) >= 2)
            for w, row in zip(WIDTHS, best):
                if w is not None and out > w*U:
                    continue
                row[3] |= multiple
                if r > row[0]:
                    row[:3] = [r, touched, touched]
                elif r == row[0]:
                    row[1] = min(row[1], touched)
                    row[2] = max(row[2], touched)
    return best


def verify():
    rng = random.Random(3373)
    checks = 0
    for a, b in product(combinations(range(5), 3), repeat=2):
        for c in (0, 10, 25, 100, 500):
            args = (tuple(x*U for x in a), tuple(x*U for x in b),
                    (0, 1, 1), (1, 0, 1), c*U)
            for truth in ((), ((0, 1), (1, 0))):
                assert score(*args, truth) == brute(*args, truth)
                checks += 1
    for _ in range(300):
        def side():
            return tuple(rng.choice((0, U//2, U, U, 3*U, 12*U, 500*U, 1000*U))
                         for k in range(4))
        args = side(), side(), (0, 0, 1, 1), (1, 1, 0, 0), rng.choice((0, 25, 100))*U
        for truth in ((), ((1, 1), (3, 2)), ((0, 0), (1, 2), (2, 1))):
            assert score(*args, truth) == brute(*args, truth)
            checks += 1
    print('exact residual scores checked', checks)

    # Unbracketed edges, a two-point run, singleton, and repeated gaps.
    sides = ((0, 2, 3, 4, 7, 9, 10), (2, 5, 7, 9, 11))
    left = list(runs(sides[0], (0, 2, 3, 6)))
    right = list(runs(sides[1], (2,)))
    assert left == [(1, 2, (1, 1, 3))] and right == [(0, 5, (2, 2))]
    brackets = [(0, *left[0]), (1, *right[0])]
    original = ((0, 3, 4, 10), (7,))
    arrangements = [draw(original, brackets, arrangement=p) for p in
                    product(permutations((1, 1, 3)), permutations((2, 2)))]
    assert len(set(arrangements)) == 3 and arrangements.count(original) == 4
    moved = [draw(original, brackets, rng, translate=True) for _ in range(500)]
    assert set(moved) == {((0, x, x+1, 10), (y,)) for x in range(2, 7)
                          for y in range(5, 10)}
    print('permutations 12 distinct 3 unchanged 4, translated arrangements 25')

    sides = tuple(tuple(i*U for i in range(8)) for _ in range(2))
    background = ((U, 4*U, 6*U), (2*U, 4*U, 5*U))
    for k in range(60):
        reason, controls = inject(background, sides, k % 2, 0,
                                  generator('synthetic', 'joint', 'plant', k))
        assert reason == 'ok' and controls[0][1] == controls[1][1][:2]
        for (a, b), truth in controls:
            assert feasible(a, b, truth) and all(abs(b[j]-a[i]) <= 25*U for i, j in truth)
            args = (a, b, (1, 2, 3), (2, 3, 1), 0, truth)
            assert score(*args) == brute(*args)
            assert (a, b)[k % 2] == background[k % 2]
    assert inject(background, sides, 1, 1000*U, rng)[0] == 'no_placement'
    assert inject(((), ()), sides, 0, 0, rng)[0] == 'too_few_marks'
    print('paired plant draws 60, checks 120, skip reasons 2')


if __name__ == '__main__':
    verify()
