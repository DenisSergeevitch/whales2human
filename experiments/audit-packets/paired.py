"""Two independently ordered panels. Same-packet joint misses bounded."""
from fractions import Fraction as Q
from math import comb


def one(n, k, t):
    """Pass probabilities by number of missed defects among the designated K."""
    h = n//3
    return [Q(comb(n-t, f)+(t*comb(n-h, f-1) if f else 0), comb(n, f))
            for f in reversed(range(k+1))]


def certificate(n, k, t, cap=Q(1, 25)):
    """Find a majorant and verify an attaining distribution for this input."""
    a = one(n, k, t)
    # d = combined misses over both panels, e = misses of the very same packet.
    pairs = [max((a[i]*a[d-i], i) for i in range(max(0, d-k), min(k, d)+1))
             for d in range(2*k+1)]
    v0 = pairs[0][0]
    x, j = max(((pairs[d][0]-v0)/d, d) for d in range(1, k+1))
    y, r = max(((pairs[d][0]-v0-x*d)/(d-k), d) for d in range(k+1, 2*k+1))
    assert x >= 0 and y > 0
    assert all(v <= v0+x*d+y*max(0, d-k) for d, (v, _) in enumerate(pairs))
    if cap is None:
        cap = (Q(1, 20)-v0-x*Q(2*k, 5))/(y*k)
        assert 0 < cap < Q(1, 5)
    u = k*cap/(r-k)
    w = (Q(2*k, 5)-u*r)/j
    assert min(u, w, 1-u-w) > 0, 'Candidate pair distribution is infeasible'
    mix = [(d, pairs[d][1], d-pairs[d][1], p)
           for d, p in ((0, 1-u-w), (j, w), (r, u))]
    assert sum(d*p for d, _, _, p in mix) == Q(2*k, 5)
    assert sum(max(0, d-k)*p for d, _, _, p in mix) == k*cap
    bound = v0+x*Q(2*k, 5)+y*k*cap
    assert sum(a[i]*a[l]*p for _, i, l, p in mix) == bound
    return bound, cap, mix


def report(n, k, old):
    print('Paired panels | N', n, '| K', k, '| H', n//3, '| common miss cap 0.04')
    target = Q(1, 20)
    start = certificate(n, k, old)[0]
    # The independent panel design is included, so t cannot improve.
    first = next(t for t in range(old, n//3+1) if certificate(n, k, t)[0] <= target)
    risk, _, mix = certificate(n, k, first)
    before = certificate(n, k, first-1)[0]
    assert before > target >= risk
    print('  Original t', old, '| risk', show(start), '| first t', first,
          '| risk', show(risk), '| preceding', show(before))
    print('  Attained by', terms(mix))
    peak, cap, mix = certificate(n, k, n//3, None)
    assert peak == target
    print('  At t=H maximal common miss cap', show(cap), '| risk', show(peak))
    print('  Attained by', terms(mix))


def terms(mix):
    return ' '.join(f'({i},{l})@{show(p)}' for _, i, l, p in mix)


def small():
    """Enumerate all short-order prefixes, response sets and LP vertices."""
    from itertools import combinations, permutations
    n, k = 9, 5
    orders = list(permutations(range(n), n//3))
    for t in (2, 3):
        mass = {}
        for flags in range(1 << k):
            good = 0
            for order in orders:
                seq = [flags >> i & 1 for i in order]
                good += int(not sum(seq[:t]) or sum(seq) <= 1)
            mass[flags] = Q(good, len(orders))
        # Characterize misses directly without assuming their minimum overlap.
        triples = {(2*k-i.bit_count()-j.bit_count(), k-(i | j).bit_count(), p*q)
                   for i, p in mass.items() for j, q in mass.items()}
        a, b = Q(2*k, 5), Q(k, 25)
        best = max(v for d, e, v in triples if d <= a and e <= b)

        def offer(rows, weights):
            nonlocal best
            if min(weights) < 0:
                return
            x, y, z = (sum(w*r[i] for r, w in zip(rows, weights)) for i in range(3))
            if x <= a and y <= b:
                best = max(best, z)

        for r, s in combinations(triples, 2):
            for i, target in enumerate((a, b)):
                if r[i] != s[i]:
                    p = (target-s[i])/(r[i]-s[i])
                    offer((r, s), (p, 1-p))
        for r, s, u in combinations(triples, 3):
            x, y = r[0]-u[0], s[0]-u[0]
            z, w = r[1]-u[1], s[1]-u[1]
            det = x*w-y*z
            if det:
                p = ((a-u[0])*w-(b-u[1])*y)/det
                q = ((b-u[1])*x-(a-u[0])*z)/det
                offer((r, s, u), (p, q, 1-p-q))
        assert best == certificate(n, k, t)[0]
    print('Paired checks | two looks, all 1024 response-set pairs in each')


def show(x):
    return f'{float(x):.9f}'


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    small()
    report(2863, 78, 129)
    report(1597, 45, 126)
