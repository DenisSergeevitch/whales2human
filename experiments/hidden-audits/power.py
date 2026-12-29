"""Anytime false-alarm guarantee. Prospective power indexed by paid verifications."""
from fractions import Fraction as Q
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import budget


B = 10**30
LIMIT = 8


def events(positive):
    """Integer weights of win, neutral verified pair, loss. Ignore other nonmoves."""
    a, d, h, b = budget.laws(Q(1, 2))
    masses = (b[0], b[1], sum(h)) if positive else (a[1], a[0], sum(d))
    raw = [v*140160 for v in masses]
    assert all(v.denominator == 1 for v in raw)
    g = gcd(*map(int, raw))
    return tuple(int(v)//g for v in raw), masses[0]+masses[1]


def power(weights, n):
    """Round down at every cell. Each recursion path has at most 3n divisions."""
    win, plain, loss = weights
    denom = sum(weights)
    old = []
    for k in range(1, n+1):
        row = []
        # State i is score LIMIT - 2*k + i. Lower scores cannot reach the limit.
        for i in range(2*k):
            hit = old[i] if i < len(old) else B
            same = old[i-2] if i >= 2 else 0
            down = row[i-1] if i else 0
            row.append((win*hit + plain*same + loss*down)//denom)
        old = row
        lo = row[2*k-LIMIT] if 2*k >= LIMIT else 0
        yield Q(lo, B), min(Q(1), Q(lo+3*k, B))


def forward(weights, n):
    """Small exact check. Propagate probability rather than cost-to-go."""
    win, plain, loss = [Q(t, sum(weights)) for t in weights]
    pending, success = {(0, 0): Q(1)}, Q(0)
    while pending:
        future = {}
        for (used, score), p in pending.items():
            for new_cost, val, prob in ((used+1, score+2, win),
                                        (used+1, score, plain), (used, score-1, loss)):
                if val >= LIMIT:
                    success += p*prob
                elif val+2*(n-new_cost) >= LIMIT:
                    key = new_cost, val
                    future[key] = future.get(key, Q(0)) + p*prob
        pending = future
    return success


def report(positive):
    weights, charge = events(positive)
    print('double positive' if positive else 'double negative',
          'win, neutral verification, loss weights', *weights, 'charge', charge)
    powers = list(power(weights, 1000))
    threshold = Q(4, 5)
    assert all(not (x < threshold <= y) for x, y in powers)
    k = next((i for i, (x, y) in enumerate(powers, 1) if x >= threshold), None)
    print('first budget >=80%', k if k else '>1000')
    show = {100, 250, 500, 1000}
    if k:
        show.update([k-1, k])
    for n in sorted(show):
        x, y = powers[n-1]
        assert round(x, 8) == round(y, 8)
        print(f'  paid {n} power={float(x):.8f} questions without early stop={float(n/charge):.3f}')
    for n in (1, 4, 7, 16, 23):
        x, y = powers[n-1]
        assert x <= forward(weights, n) <= y
    print('exact forward checks passed')


if __name__ == '__main__':
    assert Q(3, 2)**(LIMIT-1) < 20 <= Q(3, 2)**LIMIT
    print('anytime bound per test', Q(2, 3)**LIMIT, float(Q(2, 3)**LIMIT))
    report(False)
    report(True)
