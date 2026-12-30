"""Agreement costs and their independent integer certificates. Run without -O."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import ceil, floor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import align, load, value
from independent import brute, joint, matches, triples
from recover import minimum, show, summaries


def feasible(t, r, strict=False, first=(1, 2, 4)):
    """Closed or open tolerance. Return the integer band, None if empty."""
    a, b, ab, c, ac, bc, abc = t
    total = {1: a+ab+ac+abc, 2: b+ab+bc+abc, 4: c+ac+bc+abc}
    overlap = {3: ab+abc, 5: ac+abc, 6: bc+abc}
    lo, hi = max(sum(t), 1+max(total.values())), None
    for j in first:
        n = total[j]
        for k in total.keys() - {j}:
            h = overlap[j | k]
            p, m = F(h, n), total[k]-h
            # p-r <= m/(N-n) <= p+r. Never divide by zero.
            if not m:
                if p > r or (p == r and strict):
                    return None
                continue
            if not p+r:
                return None
            x = m/(p+r)
            lo = max(lo, n+(floor(x)+1 if strict else ceil(x)))
            if p > r:
                x = m/(p-r)
                u = n+(ceil(x)-1 if strict else floor(x))
                hi = u if hi is None else min(u, hi)
    return None if hi is not None and lo > hi else (lo, hi)


@lru_cache(None)
def score(t):
    """Certify the optimum and its first witness against the interval test."""
    d, n = minimum(*summaries(t))
    assert feasible(t, d, strict=True) is None
    band = feasible(t, d)
    assert (band is None and d == 0 and n is None) or (band and band[0] == n)
    return d, n


def pool(panels, lower):
    out = {(0,)*7}
    for panel in panels:
        options = [t for t in panel if min(t[2], t[4], t[5])+t[6] >= lower]
        out = {tuple(map(sum, zip(a,b))) for a,b in product(out, options)}
    return out


def relaxed(train, sigma):
    """All tables consistent with marginals and pair caps alone."""
    n, m, k = map(len, train)
    caps = [max(map(len, matches(x, y, sigma))) for x,y in combinations(train, 2)]
    for ab, ac, bc in product(*(range(v+1) for v in caps)):
        for g in range(min(ab, ac, bc)+1):
            t = (n-ab-ac+g, m-ab-bc+g, ab-g, k-ac-bc+g, ac-g, bc-g, g)
            if min(t) >= 0:
                yield t


def profile(ts, maximum, full):
    """For every allowed score loss, improve only at the printed steps."""
    assert max(map(value, ts)) == maximum
    visible = [t for t in ts if sum(t) >= summaries(t)[0]]
    print('tables', len(ts), 'eligible', len(visible), 'max score', maximum)
    winners = {}
    for t in sorted(visible):
        cost = maximum-value(t)
        if cost not in winners or score(t)[0] < score(winners[cost])[0]:
            winners[cost] = t
    if full:
        best = None
        for cost in range(maximum+1):
            if cost not in winners:
                continue
            t = winners[cost]
            if best is None or score(t)[0] < best:
                best, n = score(t)
                assert brute(t) == (best, n)
                print('loss', cost, 'discrepancy', best, 'cells', *t,
                      'invisible', n-sum(t) if n else 'limit')
    for r in (F(1, 10), F(0)):
        # Re-evaluate feasibility directly, even at unattained infima.
        options = [t for t in visible if feasible(t, r)]
        cost, d, t = min((maximum-value(t), score(t)[0], t) for t in options)
        assert all(score(x)[0] > r or (score(x)[0] == r and score(x)[1] is None)
                   for x in visible if value(x) > maximum-cost)
        n = score(t)[1]
        assert brute(t) == (d, n)
        print('threshold', r, 'first loss', cost, 'discrepancy', d, 'cells', *t,
              'N', n, 'invisible', n-sum(t))


def validate():
    tests = 0
    for t in product(range(3), repeat=7):
        if any(not any(c for s,c in enumerate(t,1) if s & b) for b in (1,2,4)):
            continue
        assert score(t) == brute(t)
        tests += 1
    print('small-table checks', tests)


def hawaii():
    """Two published joint tables at the stated thresholds in #4548."""
    for c in (23, 21):
        t = (4,8,7,c,0,1,7)
        show('Hawaii', t)
        assert score(t) == brute(t)
        low, rows = summaries(t)
        d, n = minimum(low, rows[-2:])
        assert (d, n) == brute(t, 2)
        assert feasible(t, d, first=(4,)) == (n,n)
        assert feasible(t, d, True, (4,)) is None
        print('catalogue first', d, 'N', n, 'invisible', n-sum(t))
        print('conditional on B then A', F(7,8)-F(7,15), F(7,7)-F(7,11))
        good = []
        for h in range(c+1):  # Later sensitivity, fixed links, C-only deletions.
            x = (*t[:3], h, *t[4:])
            band = feasible(x, F(1,10))
            assert score(x) == brute(x)
            if band:
                good.append((h, band, score(x)[0]))
        print('C-only retained, N range and best discrepancy within .10', good)


def run(raw, register):
    validate()
    hawaii()
    group, = load(raw, register)
    assert sorted(triples(raw, register)) == sorted(group)
    for sigma in (F(1,2000), F(1,400)):
        print('sigma ms', sigma*1000)
        panels, counts = [], []
        for train in group:
            t, s = joint(*train, sigma)
            a, b, c, u = align(train, sigma, prune=False)
            assert t == u and s == a
            assert max(map(value, t)) == b and min(map(sum, t)) == c
            panels.append(t)
            counts.append(set(relaxed(train, sigma)))
            assert t <= counts[-1]
        print('Cross-check passed for all', len(panels), 'trains')
        maximum = sum(max(map(value, panel)) for panel in panels)
        for lower in (0,3):
            timed, free = pool(panels, lower), pool(counts, lower)
            assert timed <= free
            print('pair floor', lower, 'with timing')
            profile(timed, maximum, True)
            print('pair floor', lower, 'counts only')
            profile(free, maximum, False)


if __name__ == '__main__':
    run(*sys.argv[1:])
