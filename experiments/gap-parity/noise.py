"""T-4317. False marks that consume no true step. Exact synthetic checks."""
from fractions import Fraction as F
from itertools import product


I = (F(1), F(0), F(0), F(1))
ZERO = (F(0),)*4
BITS = (0, 1)
SCORES = ((0, 1), (1, 0), (-1, 1))


def add(*matrices):
    return tuple(map(sum, zip(*matrices)))


def times(x, a):
    return tuple(x*y for y in a)


def sub(a, b):
    return add(a, times(-1, b))


def mul(*matrices):
    a, b, c, d = I
    for e, f, g, h in matrices:
        a, b, c, d = a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h
    return a, b, c, d


def det(a):
    return a[0]*a[3]-a[1]*a[2]


def inv(a):
    return times(F(1)/det(a), (a[3], -a[1], -a[2], a[0]))


def diagonal(x, y):
    return x, F(0), F(0), y


def mean(q, *word):
    a, b, c, d = mul(*word)
    return (q[2]*(a+b)+q[1]*(c+d))/(q[1]+q[2])


def examples():
    # The same effective miss and marked transition kernels at three insertion rates.
    fs = times(F(1, 10), I)
    d1 = times(F(9, 200), (8, 4, 5, 3))
    d0 = sub((F(9, 20),)*4, d1)
    for g in (F(0), F(1, 10), F(1, 5)):
        false = (times(2*g/5, I), times(3*g/5, I))
        true = [times(1/(1-g), a) for a in (fs, sub(d0, false[0]), sub(d1, false[1]))]
        yield true, false

    # Both effective mark operators singular. A retained contrast can still work.
    false = (times(F(1, 20), I),)*2
    yield (ZERO, times(F(1, 18), (1, 3, 6, 8)), times(F(1, 18), (8, 6, 3, 1))), false

    for a, b in ((1, 2), (3, 7), (9, 5), (10, 10)):
        p = times(F(1, 10), (10-a, a, b, 10-b))
        f = tuple(u*F(v, 5) for u, v in zip(p, (1, 2, 0, 3)))
        keep = sub(p, f)
        gamma = diagonal(F(1, 8), F(1, 4))
        for labels in ((0, 6, 0, 6), (4, 3, 6, 2), (3, 3, 3, 3)):
            one = tuple(u*F(v, 6) for u, v in zip(keep, labels))
            yield (f, sub(keep, one), one), (times(F(1, 2), gamma),)*2


def model(true, false):
    p = add(*true)
    assert min(min(a) for a in (*true, *false)) >= 0
    assert min(p[1:3]) > 0 and p[0]+p[1] == p[2]+p[3] == 1
    gamma = add(*false)
    assert gamma[1] == gamma[2] == 0 and max(gamma) < 1
    f, u, v = [mul(sub(I, gamma), a) for a in true]
    retained = {(0, 0): u, (1, 0): v, (0, 1): false[0], (1, 1): false[1]}
    assert max(f[0]+f[1], f[2]+f[3]) < 1
    # For each terminal label and insertion flag, even = direct + f odd, odd = f even.
    laws = {}
    for (x, flag), direct in retained.items():
        even = mul(inv(sub(I, mul(f, f))), direct)
        laws[x, flag, 0], laws[x, flag, 1] = even, mul(f, even)
    assert min(min(a) for a in laws.values()) >= 0
    q = add(*laws.values())
    assert q[0]+q[1] == q[2]+q[3] == 1 and q[1]+q[2] > 0
    observed = (f, add(u, false[0]), add(v, false[1]))
    assert add(*observed) == add(gamma, mul(sub(I, gamma), p))
    return laws, observed, gamma, det(p)


def observable(laws, error, flip):
    """Use only scored labels, parity and flags. Correct two independent answer flips."""
    totals = [ZERO]*6
    for (x, flag, odd), kernel in laws.items():
        for i, j in product(BITS, repeat=2):
            prob = (error if i else 1-error)*(flip if j else 1-flip)
            s = ((-1)**(odd ^ i))/(1-2*error)
            z = ((flag ^ j)-flip)/(1-2*flip)
            for k, score in enumerate((1, x, s, x*s, z, s*z)):
                totals[k] = add(totals[k], times(prob*score, kernel))
    return totals


def single(laws):
    """Reconstruct up to similarity using separate audits on two- and three-mark words."""
    q, m, signed_q, signed_m, n, _ = laws
    flanks = (q, m)

    def triple(x):
        return tuple(mean(q, l, x, r) for l, r in product(flanks, repeat=2))

    gram = tuple(mean(q, l, r) for l, r in product(flanks, repeat=2))
    if not det(gram):
        return None
    signed = tuple(mean(q, l, r) for l, r in product(flanks, (signed_q, signed_m)))
    c, t, marker = [mul(inv(gram), x) for x in (signed, triple(q), triple(n))]
    r = times(2, mul(c, inv(add(I, c))))
    gamma = mul(r, marker)
    effective = sub(I, mul(r, sub(I, t)))
    return det(sub(effective, gamma))/det(sub(I, gamma)), gamma[0]+gamma[3], det(gamma)


def pair_scores(obs, score, n):
    """Expand paired words with actual following marks. No standalone parity operator."""
    q, m, signed_q, signed_m, _, signed_false = obs
    s0, s1 = score
    a = add(times(s0, q), times(s1-s0, m))
    signed_a = add(times(s0, signed_q), times(s1-s0, signed_m))
    ab, ba = sub(a, mul(a, q)), sub(a, mul(q, a))

    def slot(y, signed_y):
        # K Y uses a joint check before a false mark, or a parity before Y.
        k = sub(add(y, signed_y), times(2, mul(signed_false, y)))
        delta = times(2, sub(mul(signed_q, y), signed_y))
        return k, delta

    plain = slot(a, signed_a)
    edge = slot(ba, sub(signed_a, mul(signed_q, a)))
    # Label 0 selects K. Label 1 selects Delta. One prefix per half of the same word.
    prefixes = {word: mul(*(plain[j] for j in word)) for word in product(BITS, repeat=n-1)}
    result = []
    for j in range(n+1):
        # Also evaluate both whole pieces directly, retaining all Delta-Delta terms.
        front_ops = [add(*plain) if i < j else plain[0] for i in range(n-1)]
        whole = mul(*front_ops, add(*plain) if j == n else plain[0])
        edged = mul(*front_ops, add(*edge) if j == n else edge[0])
        full = mean(q, ab, sub(mul(edged, whole, ba), mul(whole, ba, edged)))
        total = F(0)
        pairs = ((0, 0), (1, 0), (0, 1))
        for front in product(pairs, repeat=j):
            path = front + ((0, 0),)*(n-j)
            left, right = zip(*path)
            l, r = prefixes[left[:-1]], prefixes[right[:-1]]
            first = mul(edge[left[-1]], r, plain[right[-1]], ba)
            second = mul(plain[left[-1]], ba, r, edge[right[-1]])
            total += mean(q, ab, l, sub(first, second))
        assert total == full
        result.append(total)
    return a, result


def audit(true, false):
    data, observed, gamma, lam = model(true, false)
    obs = observable(data, F(0), F(0))
    assert obs == observable(data, F(1, 10), F(1, 5))
    q, m, _, _, marker, _ = obs
    h = mean(q, m, m)-mean(q, m)**2
    if h:
        assert single(obs) == (lam, gamma[0]+gamma[3], det(gamma))
    else:
        assert single(obs) is None
    f = observed[0]
    c = mul(inv(add(I, f)), sub(I, f))
    k = sub(add(I, c), times(2, mul(c, marker)))
    delta = times(-2, mul(c, sub(I, q)))
    assert k == mul(add(I, c), sub(I, gamma)) and det(k) > 0
    assert det(add(k, delta)) == lam*det(k)
    total = {}
    for n in (3, 5):
        values = [F(0)]*(n+1)
        weights = []
        for score in SCORES:
            a, actual = pair_scores(obs, score, n)
            cov = mean(q, a, a)-mean(q, a)**2
            weight = (q[1]+q[2])**3*cov**2*det(a)**(n-1)*det(k)**n
            assert weight >= 0 and actual == [weight*lam**j for j in range(n+1)]
            values = [x+y for x, y in zip(values, actual)]
            weights.append(weight)
        assert bool(values[0]) == bool(h)
        total[n] = values
    return observed, lam, h, total, weights


def placements(n, j):
    """All literal alternatives, coalescing paths with the same mark and audit counts."""
    k, delta = ('', 'C', 'CN'), ('C', 'CQ')
    counts = {(0, 0)}
    for i in range(n):
        terms = [(k, k), (k, delta), (delta, k), (delta, delta)] if i < j else [(k, k)]
        sizes = set()
        for pair in terms:
            for x, y in product(*pair):
                # Each slot on either half has a preceding mark and a following mark.
                for part in (x, y):
                    assert 'CC' not in part and part.count('C') <= 1
                    assert 'N' not in part or part == 'CN'
                sizes.add((len((x+y).replace('C', '')), (x+y).count('C')))
        counts = {(a+b, c+d) for a, c in counts for b, d in sizes}
    # Check all terminal slot choices literally, including a final N and empty B terms.
    for x, y in product(set(k+delta), repeat=2):
        for b, d, e in product(('', 'Q'), repeat=3):
            for middle in (x+d+'A'+y+'A', x+'A'+d+'A'+y):
                word = 'A'+b+middle+e+'A'
                for i, token in enumerate(word):
                    if token == 'C':
                        assert word[i-1] in 'AQN' and word[i+1] in 'AQN'
                    if token == 'N':
                        assert word[i-1] == 'C'
    marks = [2*n+2+m+b for m, _ in counts for b in range(4)]
    assert min(marks) == 2*n+2 and max(marks) == 4*n+5
    assert max(d for _, d in counts) == 2*n


def mixture(records, n):
    # Recover the annihilating monic polynomial from moments, then verify every root.
    r = (n+1)//2
    chosen = [records[0], records[2], records[1]][:r]
    y = [sum(t)/r for t in zip(*(record[3][n] for record in chosen))]
    a = [y[i:i+r]+[-y[i+r]] for i in range(r)]
    for i in range(r):
        assert a[i][i] > 0
        a[i] = [v/a[i][i] for v in a[i]]
        for k in range(r):
            if k != i:
                a[k] = [v-a[k][i]*b for v, b in zip(a[k], a[i])]
    polynomial = [row[-1] for row in a]+[1]
    roots = [record[1] for record in chosen]
    assert len(set(roots)) == r
    assert all(sum(c*x**i for i, c in enumerate(polynomial)) == 0 for x in roots)
    print('r', r, 'recovered support', *sorted(roots))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O.')
    tests = [audit(*x) for x in examples()]
    assert tests[0][0] == tests[1][0] == tests[2][0]
    assert [row[1] for row in tests[:3]] == [F(1, 10), 0, F(-1, 8)]
    assert tests[3][4][0] == tests[3][4][1] == 0 < tests[3][4][2]
    print('identical effective kernels, genuine lambda', *(t[1] for t in tests[:3]))
    for k, label in ((1, 'genuine lambda'), (2, 'observed covariance')):
        numbers = [sum((t[k] > 0)-(t[k] < 0) == s for t in tests) for s in (-1, 0, 1)]
        assert all(numbers)
        print(label, 'negative zero positive', *numbers)
    print('laws', len(tests), 'moment checks', len(tests)*len(SCORES)*(4+6))
    print('separate reconstructions', sum(bool(t[2]) for t in tests))
    print('independent audit flips corrected', F(1, 10), F(1, 5))
    for n in (3, 5):
        for j in range(n+1):
            placements(n, j)
        print('n', n, 'joint checks at most', 2*n, 'marks at most', 4*n+5)
        mixture(tests, n)
