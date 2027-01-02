"""Exact checks for one clean run. Inputs N,K only, no recordings."""
from fractions import Fraction as Q
from math import comb

DESIGNS = [(2863, 78, 148, 129), (1597, 45, 141, 126)]
LIMIT = Q(1, 20)


def given_history(n, k, h):
    # Independent 4/5 detection on each of k defects.
    return Q(sum(comb(h, j)*comb(n-h, k-j)*5**(k-j)
                 for j in range(min(k, h)+1)), comb(n, k)*5**k)


def by_position(n, k, h, record=None):
    """Primal trajectories and backward dual conditional on reaching each draw."""
    assert 0 < h <= n-k
    weight = [1]+[0]*k
    den = 1
    split = []
    for i in range(h):
        # States count designated defects seen without a flag in i draws.
        rest = n-i
        incoming = [(k-j)*w for j, w in enumerate(weight)]
        following = [5*(rest-k+j)*w for j, w in enumerate(weight)]
        left = sum(incoming)
        assert left > 0
        # Spend a fifth of the reached defect mass on largest counts first.
        if record is not None:
            record[i] = [{}, None]
        for j in reversed(range(k)):
            take = min(5*incoming[j], left)
            if record is not None and take:
                record[i][0][j] = Q(take, 5*incoming[j])
            following[j+1] += take
            left -= take
            if not left:
                split.append(j+1)
                break
        assert not left
        weight = following
        den *= 5*rest

    # For any nonnegative multiplier this recursion gives an upper bound.
    # Choose the value at the allocation boundary and test exact equality.
    v = [1]*(k+1)
    scale = 1
    for i in reversed(range(h)):
        lam = v[split[i]]
        if record is not None:
            record[i][1] = Q(lam, 5*scale)
        scale *= 5*(n-i)
        v = [5*(n-i-k+j)*v[j]+(k-j)*(lam+5*max(w-lam, 0))
             for j, w in enumerate(v[1:]+[0])]
    assert v[0] == sum(weight), 'Reached-position construction and upper bound differ'
    return Q(v[0], den)


def pooled(n, k, h, check=True):
    """Ratio of expectations among all reached defective reviews."""
    assert 0 < h <= n-k and k >= 2
    den = comb(n, k)
    always = comb(n-h, k)
    # Start by flagging the first hit. Consider hiding all defects on runs
    # whose first arrival is t, in reverse order. Each missed defect costs
    # four units and each foregone flag another unit.
    budget = den-always
    cert = always
    for t in reversed(range(1, h+1)):
        first = comb(n-t, k-1)
        later = (h-t)*comb(n-t-1, k-2)
        cost = 5*first+4*later
        if cost >= budget:
            p = Q(cert*cost+budget*first, den*cost)
            break
        budget -= cost
        cert += first
    else:
        raise AssertionError('No split')

    if check:
        # Lagrange multiplier first/cost for expected flags minus 4 * misses.
        # Upper bound by optimizing the penalized objective backward, with
        # arbitrary stopping flags on good packets also allowed.
        v = [cost]*(k+1)
        price, scale = first, cost
        for i in reversed(range(h)):
            v = [(n-i-k+j)*max(0, v[j])+(k-j)*max(price, w-4*price)
                 for j, w in enumerate(v[1:]+[0])]
            scale *= n-i
            price *= n-i
        assert Q(v[0], scale) == p, 'Pooled construction and upper bound differ'
    return p, t, Q(budget, cost)


def compare(n, k, old):
    print('Single panel | N', n, '| K', k, '| original clean look', old)
    for risk in (given_history, by_position):
        hi, lo = n//3, 0
        while lo+1 < hi:
            mid = (hi+lo)//2
            if risk(n, k, mid) > LIMIT:
                lo = mid
            else:
                hi = mid
        at, before = risk(n, k, hi), risk(n, k, lo)
        assert before > LIMIT >= at
        if risk == given_history:
            baseline = hi
        print(risk.__name__, '| risk at original', show(risk(n, k, old)),
              '| first h', hi, '| worst', show(at), '| preceding', show(before))
    # No nesting assumption needed. At each earlier h an explicit feasible
    # response law alone is enough to rule it out.
    best = next(h for h in range(1, n//3+1) if pooled(n, k, h, False)[0] <= LIMIT)
    at, t, mix = pooled(n, k, best)
    before = pooled(n, k, best-1)[0]
    assert before > LIMIT >= at and best > baseline
    print('pooled | risk at original', show(pooled(n, k, old)[0]),
          '| first h', best, '| worst', show(at), '| preceding', show(before))
    print('  First hit split at', t, '| probability of hiding at split', show(mix))


def small():
    """Enumerate all short placements and deterministic defect response trees."""
    from itertools import combinations
    for n, k, h in ((5, 3, 2), (6, 2, 3), (6, 3, 3)):
        words = [tuple(i for i in c if i < h) for c in combinations(range(n), k)]
        den = len(words)
        assert given_history(n, k, h) == sum(Q(1, 5**len(c)) for c in words)/den
        rec = {}
        value = by_position(n, k, h, rec)

        def evaluate(answer):
            passes = 0
            slack = [0]*h
            for arrivals in words:
                weight, seen = 1, 0
                for j, i in enumerate(arrivals):
                    seen |= 1 << i
                    miss = answer(i, j, seen)
                    slack[i] += weight*(1-5*miss)
                    weight *= miss
                passes += weight
            # Verify the backward bound separately on actual trajectories.
            assert passes+sum(b*rec[i][1] for i, b in enumerate(slack)) <= den*value
            return Q(passes, den), tuple(slack)

        p, balance = evaluate(lambda i, j, _: rec[i][0].get(j, 0))
        assert p == value and not any(balance)
        pairs = set()
        for rule in range(1 << ((1 << h)-1)):
            p, balance = evaluate(lambda i, j, seen: rule >> (seen-1) & 1)
            pairs.add((p, sum(balance)))
        # Single pooled inequality. Check pure laws and every two-law vertex.
        high = max(p for p, b in pairs if b >= 0)
        high = max(high, max((b*q-c*p)/(b-c)
                             for p, b in pairs for q, c in pairs if c < 0 < b))
        assert high == pooled(n, k, h)[0]
    print('Reached review checks | 3 short cases')


def show(x):
    return f'{float(x):.9f}'


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    small()
    for n, k, old, _ in DESIGNS:
        compare(n, k, old)
